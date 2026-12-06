"""Adapter between the API and the optional future-events ML pipeline."""

from __future__ import annotations

from dataclasses import asdict
from dataclasses import is_dataclass
from datetime import date
from functools import lru_cache
from importlib import import_module
from types import ModuleType
from typing import Any
from typing import Mapping


# Kolejność argumentów FutureEventsPredictor: result, btts, goals.
_CHAMPION_CONFIG_SLOTS = ("result", "btts", "goals_poisson")
_DERIVED_EVENT_KEYS = {
    "result": "result_home",
    "btts": "btts_yes"}


class PredictionPreviewHistoryError(Exception):
    """Raised when a team has too little history for a prediction."""


def _load_predictor_module() -> ModuleType:
    """Load the heavy prediction module only for an enabled preview request."""
    return import_module(
        "models.pipeline.prediction.future_events_predictor")


def _matchup_input_class(module: ModuleType) -> type[Any]:
    input_class = getattr(module, "MatchupInput", None)
    if input_class is not None:
        return input_class

    config_module = import_module("models.pipeline.core.config")
    return getattr(config_module, "MatchupInput")


def _champion_configs() -> tuple[Any | None, Any | None, Any | None]:
    """Return result, BTTS and goals configs for one preview predictor.

    The goals slot belongs to the champion of a Poisson market.
    Derived families stay on that config only when this entry
    champions them. A goals model that champions only 1X2 or BTTS
    fills that slot and does not take a second goals slot.
    """
    # Import dopiero przy podglądzie, tak jak ciężki moduł predykcji.
    from models.pipeline.core.model_lineup import LineupError
    from models.pipeline.core.model_lineup import resolve_lineup

    entries = resolve_lineup().champion_entries()
    for entry in entries:
        task_type = entry.config.task_type
        if task_type not in _CHAMPION_CONFIG_SLOTS:
            raise LineupError(
                f"Unsupported task_type {task_type!r} "
                f"for champion {entry.model_name}")
    _reject_duplicate_task(entries, "result")
    _reject_duplicate_task(entries, "btts")
    family_ids = _derived_family_ids(entries)
    result_family = family_ids.get("result_home")
    btts_family = family_ids.get("btts_yes")
    goals_entry = _poisson_market_champion(
        entries, result_family, btts_family)
    result_entry = _market_entry(entries, result_family, "result")
    btts_entry = _market_entry(entries, btts_family, "btts")
    return (
        _market_slot(result_entry, goals_entry, "result"),
        _market_slot(btts_entry, goals_entry, "btts"),
        _goals_slot(goals_entry, result_entry, btts_entry))


def _reject_duplicate_task(entries: list[Any], task_type: str) -> None:
    """Reject two dedicated champions of result or BTTS."""
    from models.pipeline.core.model_lineup import LineupError

    found = [
        entry for entry in entries
        if entry.config.task_type == task_type]
    if len(found) < 2:
        return
    raise LineupError(
        f"Multiple champions for task_type {task_type!r}")


def _derived_family_ids(entries: list[Any]) -> dict[str, int]:
    """Map result and BTTS event keys to lineup family ids."""
    from models.pipeline.core.model_roles import fetch_event_family_ids

    event_ids: dict[str, int] = {}
    for entry in entries:
        if entry.config.task_type != "goals_poisson":
            continue
        for key in _DERIVED_EVENT_KEYS.values():
            raw = entry.config.events.get(key)
            if isinstance(raw, bool) or not isinstance(raw, int):
                continue
            event_ids[key] = raw
    if not event_ids:
        return {}
    mapping = fetch_event_family_ids(list(event_ids.values()))
    return {
        key: mapping[event_id]
        for key, event_id in event_ids.items()}


def _poisson_market_champion(
        entries: list[Any],
        result_family: int | None,
        btts_family: int | None) -> Any | None:
    """Return the one goals model that champions OU, GOALS or EXACT."""
    from models.pipeline.core.model_lineup import LineupError

    owners = [
        entry for entry in entries
        if entry.config.task_type == "goals_poisson"
        and _owns_poisson_market(entry, result_family, btts_family)]
    if len(owners) > 1:
        raise LineupError("Multiple champions for Poisson markets")
    if not owners:
        return None
    return owners[0]


def _owns_poisson_market(
        entry: Any,
        result_family: int | None,
        btts_family: int | None) -> bool:
    """Return whether the entry champions a market other than 1X2 or BTTS."""
    from models.pipeline.core.model_roles import MODEL_STATUS_CHAMPION

    # OU, GOALS i EXACT nie są rodzinami 1X2 ani BTTS.
    derived = {
        family_id for family_id in (result_family, btts_family)
        if family_id is not None}
    for family_id, status in entry.family_statuses.items():
        if status != MODEL_STATUS_CHAMPION:
            continue
        if family_id not in derived:
            return True
    return False


def _market_entry(
        entries: list[Any],
        family_id: int | None,
        task_type: str) -> Any | None:
    """Return the champion of one market, or the dedicated task model."""
    from models.pipeline.core.model_roles import MODEL_STATUS_CHAMPION

    if family_id is None:
        found = [
            entry for entry in entries
            if entry.config.task_type == task_type]
        if not found:
            return None
        return found[0]
    for entry in entries:
        status = entry.family_statuses.get(family_id)
        if status == MODEL_STATUS_CHAMPION:
            return entry
    return None


def _market_slot(
        entry: Any | None,
        goals_entry: Any | None,
        family: str) -> Any | None:
    """Fill 1X2 or BTTS unless the goals-slot model already owns it."""
    if entry is None or entry is goals_entry:
        return None
    if entry.config.task_type != "goals_poisson":
        return entry.config
    return _config_for_derived(entry, family)


def _goals_slot(
        goals_entry: Any | None,
        result_entry: Any | None,
        btts_entry: Any | None) -> Any | None:
    """Keep derived families only for markets this goals model champions."""
    if goals_entry is None:
        return None
    kept: list[str] = []
    if result_entry is goals_entry:
        _require_derived_family(goals_entry, "result")
        kept.append("result")
    if btts_entry is goals_entry:
        _require_derived_family(goals_entry, "btts")
        kept.append("btts")
    return _with_derived_families(goals_entry, kept)


def _config_for_derived(entry: Any, family: str) -> Any:
    """Return a goals config that derives only the market it champions."""
    _require_derived_family(entry, family)
    return _with_derived_families(entry, [family])


def _require_derived_family(entry: Any, family: str) -> None:
    """Fail when a championed market is missing from the goals config."""
    from models.pipeline.core.model_lineup import LineupError

    if family in entry.config.derived_families:
        return
    raise LineupError(
        f"{entry.model_name} champions {family} "
        "without that derived family")


def _with_derived_families(entry: Any, families: list[str]) -> Any:
    """Copy a goals config when its derived families change."""
    current = list(entry.config.derived_families)
    if current == families:
        return entry.config
    return entry.config.model_copy(update={"derived_families": families})


@lru_cache
def _load_predictor() -> Any:
    module = _load_predictor_module()
    predictor_class = getattr(module, "FutureEventsPredictor")
    result_config, btts_config, goals_config = _champion_configs()
    return predictor_class(
        result_config=result_config,
        btts_config=btts_config,
        goals_config=goals_config)


def _to_plain_value(value: Any) -> Any:
    if hasattr(value, "model_dump"):
        return {
            key: _to_plain_value(item)
            for key, item in value.model_dump().items()
        }
    if is_dataclass(value):
        return _to_plain_value(asdict(value))
    if isinstance(value, Mapping):
        return {str(key): _to_plain_value(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_plain_value(item) for item in value]
    if hasattr(value, "__dict__"):
        return {
            key: _to_plain_value(item)
            for key, item in vars(value).items()
            if not key.startswith("_")
        }
    return value


def _is_history_error(exc: Exception) -> bool:
    error_name = type(exc).__name__.lower()
    message = str(exc).lower()
    return (
        "history" in error_name
        or "sequence" in error_name
        or "history" in message
        or "historical match" in message
        or "sequence" in message
    )


def _normalize_top_scores(goals: dict[str, Any]) -> None:
    top_scores = goals.get("top_exact_scores")
    if isinstance(top_scores, Mapping):
        goals["top_exact_scores"] = [
            {"score": str(score), "probability": probability}
            for score, probability in top_scores.items()
        ]
        return
    if not isinstance(top_scores, list):
        return

    normalized = []
    for item in top_scores:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            normalized.append({
                "score": str(item[0]),
                "probability": item[1]
            })
        elif isinstance(item, (list, tuple)) and len(item) == 3:
            normalized.append({
                "score": f"{item[0]}:{item[1]}",
                "probability": item[2]
            })
        elif (
            isinstance(item, dict)
            and "score" not in item
            and {"home_goals", "away_goals", "probability"} <= item.keys()
        ):
            normalized.append({
                "score": f"{item['home_goals']}:{item['away_goals']}",
                "probability": item["probability"]
            })
        else:
            normalized.append(item)
    goals["top_exact_scores"] = normalized


def _normalize_prediction_sections(payload: dict[str, Any]) -> None:
    aliases = {
        "result": ("result_prediction",),
        "btts": ("btts_prediction",),
        "goals": ("goals_prediction", "goals_poisson")
    }
    for target, sources in aliases.items():
        if target in payload:
            continue
        for source in sources:
            if source in payload:
                payload[target] = payload.pop(source)
                break


def preview_prediction(
    home_team_id: int,
    away_team_id: int,
    league_id: int | None,
    as_of_date: date
) -> dict[str, Any]:
    """Run pair inference and return a serialization-friendly payload."""
    module = _load_predictor_module()
    matchup_input = _matchup_input_class(module)(
        home_team_id=home_team_id,
        away_team_id=away_team_id,
        league_id=league_id,
        season_id=None,
        as_of_date=as_of_date,
        match_id=None)

    try:
        prediction = _load_predictor().predict_pair(matchup_input)
    except Exception as exc:
        if _is_history_error(exc):
            raise PredictionPreviewHistoryError(
                "Insufficient match history for one or both teams") from exc
        raise

    payload = _to_plain_value(prediction)
    if not isinstance(payload, dict):
        raise TypeError("Prediction pipeline returned an invalid payload")
    _normalize_prediction_sections(payload)
    goals = payload.get("goals")
    if isinstance(goals, dict):
        _normalize_top_scores(goals)
    return payload
