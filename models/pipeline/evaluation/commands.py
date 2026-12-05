"""Offline comparison, the live shadow report and promotion."""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from datetime import date
from datetime import datetime
from datetime import timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from pydantic import ValidationError

from backend.betting_tax import BETTING_TAX_RATE
from backend.config import REPO_ROOT
from backend.database import get_db_connection
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import load_model_config
from models.pipeline.core.model_lineup import LineupEntry
from models.pipeline.core.model_lineup import build_lineup
from models.pipeline.core.model_lineup import load_model_registry
from models.pipeline.core.model_lineup import resolve_lineup
from models.pipeline.core.model_roles import MODEL_STATUS_CHALLENGER
from models.pipeline.core.model_roles import MODEL_STATUS_CHAMPION
from models.pipeline.core.model_roles import MODEL_STATUS_RETIRED
from models.pipeline.core.model_roles import FamilyRole
from models.pipeline.core.model_roles import ModelRoles
from models.pipeline.core.model_roles import effective_status
from models.pipeline.core.model_roles import fetch_model_roles
from models.pipeline.core.registry import resolve_event_map
from models.pipeline.core.registry import resolve_registered_model_id
from models.pipeline.data.evaluation_repository import fetch_finished_results
from models.pipeline.data.evaluation_repository import fetch_league_names
from models.pipeline.data.evaluation_repository import fetch_match_odds
from models.pipeline.data.evaluation_repository import fetch_published_values
from models.pipeline.data.evaluation_repository import fetch_season_years
from models.pipeline.data.evaluation_repository import fetch_shadow_values
from models.pipeline.evaluation.candidates import CANDIDATE_ROLES
from models.pipeline.evaluation.candidates import FAMILY_BTTS
from models.pipeline.evaluation.candidates import FAMILY_OVER_25
from models.pipeline.evaluation.candidates import FAMILY_RESULT
from models.pipeline.evaluation.candidates import GOAL_BUCKET_KEYS
from models.pipeline.evaluation.candidates import CandidateOutput
from models.pipeline.evaluation.candidates import align_outputs
from models.pipeline.evaluation.candidates import load_candidate_output
from models.pipeline.evaluation.candidates import produced_families
from models.pipeline.evaluation.draw_rule_tuning import DrawRuleTuningConfig
from models.pipeline.evaluation.draw_rule_tuning import tune_draw_rule
from models.pipeline.evaluation.gate import GateThresholds
from models.pipeline.evaluation.gate import offline_decision
from models.pipeline.evaluation.gate import recommend
from models.pipeline.evaluation.gate import shadow_decision
from models.pipeline.evaluation.market import consensus_fair_probabilities
from models.pipeline.evaluation.market import flat_stake_roi
from models.pipeline.evaluation.market import market_event_families
from models.pipeline.evaluation.market import market_information_test
from models.pipeline.evaluation.metrics import binary_brier
from models.pipeline.evaluation.metrics import binary_log_loss
from models.pipeline.evaluation.metrics import expected_calibration_error
from models.pipeline.evaluation.metrics import final_shares
from models.pipeline.evaluation.metrics import multiclass_brier
from models.pipeline.evaluation.metrics import multiclass_log_loss
from models.pipeline.evaluation.metrics import per_match_log_loss
from models.pipeline.evaluation.metrics import reliability_table
from models.pipeline.evaluation.segments import SEASON_FORMAT_CALENDAR_YEAR
from models.pipeline.evaluation.segments import SEASON_FORMAT_SPLIT_YEAR
from models.pipeline.evaluation.segments import SEASON_FORMAT_UNKNOWN
from models.pipeline.evaluation.segments import league_table
from models.pipeline.evaluation.segments import season_format_segments
from models.pipeline.prediction.decision_rules import DrawBandRule


_SPEC_KEYS = (
    "sport_id",
    "test_from",
    "test_to",
    "bootstrap_samples",
    "bootstrap_seed",
    "reliability_edges",
    "candidates",
    "output_path")
_FAMILY_ORDER = (FAMILY_RESULT, FAMILY_BTTS, FAMILY_OVER_25)
# Rola jest wymagana przez load_candidate_output i nie zmienia rachunku.
_DRAW_TUNING_ROLE = "challenger"
# Progi z planu: mecz wyrównany i mecz jednostronny.
_DRAW_BALANCED_GAP = 0.05
_DRAW_ONE_SIDED_GAP = 0.20
_NO_MARKET = "no complete market"
_NO_PRICE = "no priced selections"
_NO_COMPARED = "no comparable matches"
_SHADOW_SPORT_ID = 1
_FAMILY_EVENT_KEYS = {
    FAMILY_RESULT: ("result_home", "result_draw", "result_away"),
    FAMILY_BTTS: ("btts_yes", "btts_no"),
    FAMILY_OVER_25: ("over_25", "under_25")}
_FINISHED_COLUMNS = (
    "id",
    "league",
    "season",
    "game_date",
    "home_team_goals",
    "away_team_goals",
    "result")
_VALUE_COLUMNS = ("match_id", "event_id", "value")
_FOOTBALL_SPORT_ID = 1
_PROMOTABLE_STATUSES = frozenset({
    MODEL_STATUS_CHALLENGER,
    MODEL_STATUS_RETIRED})
_REPORT_ANCHORS = {
    "result_home": FAMILY_RESULT,
    "btts_yes": FAMILY_BTTS,
    "over_25": FAMILY_OVER_25}
_OU_KEY_PREFIXES = ("goals_", "exact:")
_RETIRE_SQL = (
    "UPDATE event_model_families emf "
    "INNER JOIN models m ON m.id = emf.model_id "
    "SET emf.status = 'retired', "
    "emf.status_changed_at = CURRENT_TIMESTAMP "
    "WHERE (emf.model_id, emf.event_family_id) IN ({pairs}) "
    "AND (emf.status = 'champion' "
    "OR (emf.status IS NULL AND m.active = 1))")
_CHAMPION_SQL = (
    "UPDATE event_model_families "
    "SET status = 'champion', "
    "status_changed_at = CURRENT_TIMESTAMP "
    "WHERE model_id = %s AND event_family_id IN ({ids})")
_ACTIVE_SQL = "UPDATE models SET active = %s WHERE id = %s"


@dataclass(frozen=True)
class _NamedFamily:
    """One event family selected for promotion, with its report key."""

    family_id: int
    name: str
    event_ids: tuple[int, ...]
    report_family: str


@dataclass(frozen=True)
class _Prices:
    """Fair probabilities and best odds aligned to one match order."""

    fair: np.ndarray
    best: np.ndarray
    complete: np.ndarray


def run_compare_models(args: object) -> dict[str, Any]:
    """Write the offline report described by ``--spec`` and return it.

    Each challenger in a family gets a gate decision. ``recommended``
    names the passing challenger with the lowest log loss, or null
    when nobody in that family passes.
    """
    spec = _read_spec(Path(getattr(args, "spec")))
    loaded = _load_candidates(spec)
    report = _build_report(spec, loaded)
    _write_report(report, _repo_path(spec["output_path"]))
    return report


def run_tune_draw_rule(args: object) -> dict[str, Any]:
    """Fit a draw-band rule on the training calibration window.

    The frozen test starts at ``date_to`` and is not loaded. The
    chosen rule is written to ``--output`` only. The training config
    stays unchanged.
    """
    config_path = Path(getattr(args, "config"))
    loaded = _future_events_config(config_path)
    _require_result_family(loaded)
    window_from, window_to = _calibration_window(loaded)
    tuning = _load_draw_tuning(getattr(args, "tuning_config", None))
    # date_to treningu jest początkiem zamrożonego testu.
    scored = load_candidate_output(
        loaded.model_name,
        _DRAW_TUNING_ROLE,
        config_path,
        window_from,
        window_to)
    report = tune_draw_rule(
        _require_result_matrix(scored),
        _result_outcomes(
            scored.frame.home_goals,
            scored.frame.away_goals),
        tuning)
    report["model_name"] = loaded.model_name
    report["window_from"] = window_from.isoformat()
    report["window_to"] = window_to.isoformat()
    _write_report(report, Path(getattr(args, "output")))
    return report


def _future_events_config(path: Path) -> FutureEventsRunConfig:
    loaded = load_model_config(path)
    if not isinstance(loaded, FutureEventsRunConfig):
        raise ValueError(
            "tune-draw-rule requires a future-event model config")
    return loaded


def _require_result_family(config: FutureEventsRunConfig) -> None:
    if config.task_type == "result" or "result" in config.derived_families:
        return
    raise ValueError(
        "tune-draw-rule requires task_type='result' "
        "or derived family 'result'")


def _calibration_window(config: FutureEventsRunConfig) -> tuple[date, date]:
    start = config.split.calibration_from if config.split else None
    end = config.date_to
    if start is None or end is None or start >= end:
        raise ValueError(
            "tune-draw-rule requires split.calibration_from "
            "before date_to")
    return start, end


def _load_draw_tuning(path: object) -> DrawRuleTuningConfig:
    if path is None:
        return DrawRuleTuningConfig()
    source = Path(str(path))
    try:
        payload = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid tuning config JSON: {exc}") from exc
    if not isinstance(payload, dict):
        raise ValueError("tuning config must be a JSON object")
    try:
        return DrawRuleTuningConfig.model_validate(payload)
    except ValidationError as exc:
        raise ValueError(f"Invalid tuning config: {exc}") from exc


def _require_result_matrix(scored: CandidateOutput) -> np.ndarray:
    values = scored.families.get(FAMILY_RESULT)
    if values is None:
        raise ValueError(
            f"Candidate {scored.label} did not produce "
            "the result family")
    return np.asarray(values, dtype=float)


def run_shadow_report(args: object) -> dict[str, Any]:
    """Write one family's shadow check and return the report.

    The window is ``[date-from, date-to)``. The champion is read
    from ``predictions`` and the challenger from
    ``model_shadow_predictions``. Thresholds are the defaults on
    ``GateThresholds``.
    """
    request = _shadow_request(args)
    event_ids = _registry_event_ids(
        request["family"],
        request["champion_model"],
        request["challenger_model"])
    champion_id = resolve_registered_model_id(request["champion_model"])
    challenger_id = resolve_registered_model_id(
        request["challenger_model"])
    finished = fetch_finished_results(
        request["date_from"],
        request["date_to"],
        _SHADOW_SPORT_ID)
    match_ids = _finished_ids(finished)
    published = fetch_published_values(
        champion_id, event_ids, match_ids)
    shadow = fetch_shadow_values(challenger_id, event_ids, match_ids)
    compared = _compared_matches(
        request["family"], finished, published, shadow, event_ids)
    decision = shadow_decision(
        request["family"],
        compared["champion_p"],
        compared["challenger_p"],
        compared["outcomes"],
        compared["missing_rate"],
        GateThresholds(),
        league_ids=compared["league_ids"])
    report = _shadow_document(
        request, champion_id, challenger_id, compared, decision)
    _write_report(report, Path(request["output"]))
    return report


def run_model_lineup(_args: object) -> dict[str, Any]:
    """Return the champion and challenger lineup.

    Each entry has the model, its config path and one row per
    event family (id, name, status). ``LineupError`` propagates
    when the registry or the roles are invalid.
    """
    lineup = resolve_lineup()
    family_ids = [
        family_id
        for entry in lineup.entries
        for family_id in entry.family_statuses]
    names = _family_names(family_ids)
    return {
        "entries": [
            _lineup_entry(entry, names) for entry in lineup.entries]}


def run_promote_model(args: object) -> dict[str, Any]:
    """Promote a challenger or restore a retired model.

    Without ``--force`` the first event family must have passed
    both reports. ``--dry-run`` returns the SQL plan and does not
    write. The lineup that the change would produce is checked
    before any write, then again from the database after commit.
    """
    request = _promotion_request(args)
    events = _resolved_config_events(request["model_name"])
    families = _load_named_families(request["families"], events)
    evidence = request["evidence"]
    if evidence is not None:
        _require_promotion_evidence(
            request["model_name"],
            families[0].report_family,
            evidence[0],
            evidence[1])
    model_id = resolve_registered_model_id(request["model_name"])
    roles = fetch_model_roles(_FOOTBALL_SPORT_ID)
    _require_promotable_roles(
        roles, model_id, request["model_name"], families)
    updates = _status_updates(roles, model_id, families)
    active = _active_map(roles, updates)
    _ensure_promoted_lineup(
        roles, updates, active, load_model_registry())
    statements, active_rows = _promotion_statements(
        roles, model_id, families, active)
    plan = _promotion_document(
        request, model_id, families, statements, active_rows)
    if request["dry_run"]:
        return plan
    _execute_promotion(statements)
    resolve_lineup()
    plan["applied"] = True
    return plan


def _read_spec(path: Path) -> dict[str, Any]:
    source = _spec_file(path)
    try:
        raw = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Spec is not valid JSON: {source}") from exc
    if not isinstance(raw, dict):
        raise ValueError("Spec must be a JSON object")
    return _checked_spec(raw)


def _spec_file(value: Path) -> Path:
    if value.is_file():
        return value
    repo = REPO_ROOT / value
    if repo.is_file():
        return repo
    raise FileNotFoundError(f"Spec file not found: {value}")


def _checked_spec(raw: dict[str, Any]) -> dict[str, Any]:
    missing = [key for key in _SPEC_KEYS if key not in raw]
    if missing:
        raise ValueError("Spec is missing " + ", ".join(missing))
    test_from = _parse_date(raw["test_from"], "test_from")
    test_to = _parse_date(raw["test_to"], "test_to")
    if test_from >= test_to:
        raise ValueError("test_from must be before test_to")
    samples = _plain_int(raw["bootstrap_samples"], "bootstrap_samples")
    if samples < 1:
        raise ValueError("bootstrap_samples must be a positive integer")
    output_path = raw["output_path"]
    if not isinstance(output_path, str) or not output_path.strip():
        raise ValueError("output_path must be a path")
    edges = raw["reliability_edges"]
    if isinstance(edges, (str, bytes)) or not isinstance(edges, list):
        raise ValueError("reliability_edges must be a list")
    return {
        "raw": raw,
        "sport_id": _plain_int(raw["sport_id"], "sport_id"),
        "test_from": test_from,
        "test_to": test_to,
        "samples": samples,
        "seed": _plain_int(raw["bootstrap_seed"], "bootstrap_seed"),
        "edges": edges,
        "candidates": _candidate_rows(raw["candidates"]),
        "output_path": output_path,
        "thresholds": _gate_thresholds(raw.get("thresholds", {}))}


def _candidate_rows(raw: object) -> list[dict[str, Any]]:
    if not isinstance(raw, list) or not raw:
        raise ValueError("candidates must be a non-empty list")
    rows = [_candidate_row(item, index) for index, item in enumerate(raw)]
    labels = [row["label"] for row in rows]
    if len(labels) != len(set(labels)):
        raise ValueError("Candidate labels must be unique")
    _require_one_champion(rows)
    return rows


def _candidate_row(raw: object, index: int) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError(f"Candidate {index} must be an object")
    label = raw.get("label")
    if not isinstance(label, str) or not label.strip():
        raise ValueError(f"Candidate {index} needs a label")
    role = raw.get("role")
    if role not in CANDIDATE_ROLES:
        raise ValueError(f"Candidate {label} has unknown role {role!r}")
    families = _declared_families(label, raw.get("families"))
    config = raw.get("config")
    if not isinstance(config, str) or not config.strip():
        raise ValueError(f"Candidate {label} needs a config path")
    row = {
        "label": label,
        "role": role,
        "families": families,
        "config": config}
    if "decision_rule" in raw:
        row["decision_rule"] = raw["decision_rule"]
    return row


def _declared_families(label: str, raw: object) -> list[str]:
    if not isinstance(raw, list) or not raw:
        raise ValueError(f"Candidate {label} has no family in the spec")
    names: list[str] = []
    for name in raw:
        if name not in _FAMILY_ORDER:
            raise ValueError(
                f"Candidate {label} has unknown family {name!r}")
        if name in names:
            raise ValueError(f"Candidate {label} repeats family {name}")
        names.append(name)
    return names


def _require_one_champion(rows: list[dict[str, Any]]) -> None:
    champions: dict[str, list[str]] = {}
    for row in rows:
        for family in row["families"]:
            champions.setdefault(family, [])
            if row["role"] == "champion":
                champions[family].append(row["label"])
    for family, labels in champions.items():
        if len(labels) == 1:
            continue
        found = ", ".join(labels) if labels else "none"
        raise ValueError(
            f"Family {family} must have exactly one champion, "
            f"found {found}")


def _load_candidates(spec: dict[str, Any]) -> list[CandidateOutput]:
    loaded: list[CandidateOutput] = []
    for row in spec["candidates"]:
        config = _checked_config(spec, row)
        loaded.append(load_candidate_output(
            row["label"],
            row["role"],
            config.config_path or _repo_path(row["config"]),
            spec["test_from"],
            spec["test_to"],
            **_decision_rule_kwargs(row)))
    return loaded


def _decision_rule_kwargs(row: dict[str, Any]) -> dict[str, Any]:
    """Pass a spec draw rule only when the candidate sets the field."""
    if "decision_rule" not in row:
        return {}
    return {
        "decision_rule": _spec_decision_rule(
            row["label"], row["decision_rule"]),
        "override_decision_rule": True}


def _spec_decision_rule(
        label: str,
        raw: object) -> DrawBandRule | None:
    if raw is None:
        return None
    try:
        return DrawBandRule.model_validate(raw)
    except ValidationError as exc:
        raise ValueError(
            f"Candidate {label} has an invalid decision_rule: {exc}"
        ) from exc


def _checked_config(
        spec: dict[str, Any],
        row: dict[str, Any]) -> FutureEventsRunConfig:
    loaded = load_model_config(_repo_path(row["config"]))
    if not isinstance(loaded, FutureEventsRunConfig):
        raise ValueError(
            f"Candidate {row['label']} config is not a future-event model")
    if loaded.sport_id != spec["sport_id"]:
        raise ValueError(
            f"Candidate {row['label']} sport_id {loaded.sport_id} "
            f"does not match spec sport_id {spec['sport_id']}")
    produced = produced_families(loaded)
    if row["families"] != produced:
        raise ValueError(
            f"Candidate {row['label']} declares families "
            f"{row['families']} but the config produces {produced}")
    return loaded


def _gate_thresholds(raw: object) -> GateThresholds:
    if not isinstance(raw, dict):
        raise ValueError("thresholds must be an object")
    try:
        return GateThresholds.model_validate(raw)
    except ValidationError as exc:
        raise ValueError(f"Invalid thresholds: {exc}") from exc


def _build_report(
        spec: dict[str, Any],
        loaded: list[CandidateOutput]) -> dict[str, Any]:
    events = _event_ids_by_family()
    families: dict[str, Any] = {}
    decisions: list[dict[str, Any]] = []
    for family in _FAMILY_ORDER:
        group = [item for item in loaded if family in item.families]
        if not group:
            continue
        section, family_decisions = _family_section(
            family, group, events[family], spec)
        families[family] = section
        decisions.extend(family_decisions)
    picked = recommend(decisions)
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "spec": spec["raw"],
        "families": families,
        "decisions": decisions,
        "recommended": {
            family: picked.get(family) for family in families}}


def _event_ids_by_family() -> dict[str, tuple[int, ...]]:
    result, btts, totals = market_event_families()
    return {
        FAMILY_RESULT: result,
        FAMILY_BTTS: btts,
        FAMILY_OVER_25: totals}


def _family_section(
        family: str,
        group: list[CandidateOutput],
        event_ids: tuple[int, ...],
        spec: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    before = {item.label: len(item.frame.match_ids) for item in group}
    aligned = align_outputs(group)
    dropped = {
        item.label: before[item.label] - len(item.frame.match_ids)
        for item in aligned}
    frame = aligned[0].frame
    years = fetch_season_years(frame.season_ids)
    names = (
        {} if family == FAMILY_RESULT
        else fetch_league_names(frame.league_ids))
    odds = fetch_match_odds(frame.match_ids, event_ids)
    prices = _price_board(
        consensus_fair_probabilities(odds),
        frame.match_ids,
        event_ids)
    section = {
        "n": int(len(frame.match_ids)),
        "dropped": dropped,
        "candidates": [
            _candidate_metrics(family, item, years, names, prices, spec)
            for item in aligned]}
    # Ten sam słownik sezonów co metryki, żeby bramka cięła tak samo.
    return section, _challenger_decisions(family, aligned, years, spec)


def _challenger_decisions(
        family: str,
        aligned: list[CandidateOutput],
        years: dict[int, str],
        spec: dict[str, Any]) -> list[dict[str, Any]]:
    champions = [item for item in aligned if item.role == "champion"]
    if len(champions) != 1:
        found = ", ".join(item.label for item in champions) or "none"
        raise ValueError(
            f"Family {family} must have exactly one champion, "
            f"found {found}")
    controls = [item for item in aligned if item.role == "control"]
    return [
        offline_decision(
            family,
            item,
            champions[0],
            controls,
            spec["thresholds"],
            spec["samples"],
            spec["seed"],
            years_by_season=years)
        for item in aligned
        if item.role == "challenger"]


def _candidate_metrics(
        family: str,
        item: CandidateOutput,
        years: dict[int, str],
        names: dict[int, str],
        prices: _Prices,
        spec: dict[str, Any]) -> dict[str, Any]:
    if family == FAMILY_RESULT:
        return _result_metrics(item, years, prices, spec)
    return _binary_metrics(family, item, years, names, prices, spec)


def _result_metrics(
        item: CandidateOutput,
        years: dict[int, str],
        prices: _Prices,
        spec: dict[str, Any]) -> dict[str, Any]:
    frame = item.frame
    probabilities = item.families[FAMILY_RESULT]
    outcomes = _result_outcomes(frame.home_goals, frame.away_goals)
    finals = item.result_finals
    if finals is None:
        finals = np.argmax(probabilities, axis=1).astype(int)
    losses = per_match_log_loss(probabilities, outcomes)
    shares = final_shares(finals, 3)
    return {
        "label": item.label,
        "role": item.role,
        "n": int(len(outcomes)),
        "log_loss": multiclass_log_loss(probabilities, outcomes),
        "brier": multiclass_brier(probabilities, outcomes),
        "ece": expected_calibration_error(probabilities, outcomes),
        "mean_p": {
            "h": float(np.mean(probabilities[:, 0])),
            "d": float(np.mean(probabilities[:, 1])),
            "a": float(np.mean(probabilities[:, 2]))},
        "final_shares": {
            "h": shares[0],
            "d": shares[1],
            "a": shares[2]},
        "reliability": _result_bins(probabilities, outcomes, spec["edges"]),
        "segments": _segments(frame.season_ids, losses, years),
        "market": _market_score(
            probabilities, prices.fair, prices.complete, outcomes, spec),
        "roi": _priced_roi(finals == outcomes, finals, prices),
        "draw_class": _draw_class(probabilities, outcomes, finals)}


def _result_bins(
        probabilities: np.ndarray,
        outcomes: np.ndarray,
        edges: list[float]) -> dict[str, list[dict[str, Any]]]:
    return {
        "h": reliability_table(
            probabilities[:, 0], (outcomes == 0).astype(int), edges),
        "d": reliability_table(
            probabilities[:, 1], (outcomes == 1).astype(int), edges),
        "a": reliability_table(
            probabilities[:, 2], (outcomes == 2).astype(int), edges)}


def _draw_class(
        probabilities: np.ndarray,
        outcomes: np.ndarray,
        finals: np.ndarray) -> dict[str, Any]:
    """Precision and recall of draw finals, plus p_draw by match balance."""
    predicted = np.asarray(finals) == 1
    actual = np.asarray(outcomes) == 1
    hits = int(np.sum(predicted & actual))
    predicted_count = int(np.sum(predicted))
    actual_count = int(np.sum(actual))
    gap = np.abs(probabilities[:, 0] - probabilities[:, 2])
    mean_draw = float(np.mean(probabilities[:, 1]))
    draw_rate = float(np.mean(actual.astype(float)))
    return {
        "precision": _share(hits, predicted_count),
        "recall": _share(hits, actual_count),
        "final_share": _share(predicted_count, len(outcomes)),
        "p_draw_deviation": mean_draw - draw_rate,
        "p_draw_segments": {
            "balanced": _draw_segment(
                probabilities, actual, gap < _DRAW_BALANCED_GAP),
            "one_sided": _draw_segment(
                probabilities, actual, gap > _DRAW_ONE_SIDED_GAP)}}


def _draw_segment(
        probabilities: np.ndarray,
        actual: np.ndarray,
        chosen: np.ndarray) -> dict[str, Any]:
    """Mean predicted draw share against the observed draw rate."""
    count = int(np.sum(chosen))
    if count == 0:
        return {
            "n": 0,
            "mean_p_draw": None,
            "actual_draw_rate": None,
            "deviation": None}
    mean_draw = float(np.mean(probabilities[chosen, 1]))
    draw_rate = float(np.mean(actual[chosen].astype(float)))
    return {
        "n": count,
        "mean_p_draw": mean_draw,
        "actual_draw_rate": draw_rate,
        "deviation": mean_draw - draw_rate}


def _share(count: int, total: int) -> float | None:
    if total == 0:
        return None
    return count / total


def _poisson_goal_report(
        item: CandidateOutput) -> dict[str, Any] | None:
    """Return total-goal and low-score rows for a Poisson candidate."""
    buckets = item.goal_buckets
    scores = item.exact_scores
    if buckets is None and scores is None:
        return None
    if buckets is None or scores is None:
        raise ValueError(
            f"Candidate {item.label} is missing a goal distribution")
    _require_goal_columns(item.label, buckets, scores)
    home = item.frame.home_goals
    away = item.frame.away_goals
    return {
        "goal_distribution": _goal_rows(buckets, home, away),
        "exact_scores": _exact_score_rows(scores, home, away)}


def _require_goal_columns(
        label: str,
        buckets: np.ndarray,
        scores: np.ndarray) -> None:
    width = len(GOAL_BUCKET_KEYS)
    if buckets.ndim != 2 or buckets.shape[1] != width:
        raise ValueError(
            f"Candidate {label} goal buckets must have shape (n, {width})")
    if scores.ndim != 2 or scores.shape[1] != 2:
        raise ValueError(
            f"Candidate {label} exact scores must have shape (n, 2)")


def _goal_rows(
        buckets: np.ndarray,
        home_goals: np.ndarray,
        away_goals: np.ndarray) -> list[dict[str, Any]]:
    totals = np.asarray(home_goals) + np.asarray(away_goals)
    rows: list[dict[str, Any]] = []
    last = len(GOAL_BUCKET_KEYS) - 1
    for index, key in enumerate(GOAL_BUCKET_KEYS):
        if index == last:
            actual = totals >= last
        else:
            actual = totals == index
        rows.append({
            "goals": key,
            "model": float(np.mean(buckets[:, index])),
            "actual": float(np.mean(actual))})
    return rows


def _exact_score_rows(
        scores: np.ndarray,
        home_goals: np.ndarray,
        away_goals: np.ndarray) -> dict[str, dict[str, float]]:
    home = np.asarray(home_goals)
    away = np.asarray(away_goals)
    zero = (home == 0) & (away == 0)
    one = (home == 1) & (away == 1)
    return {
        "0:0": {
            "model": float(np.mean(scores[:, 0])),
            "actual": float(np.mean(zero))},
        "1:1": {
            "model": float(np.mean(scores[:, 1])),
            "actual": float(np.mean(one))}}


def _binary_metrics(
        family: str,
        item: CandidateOutput,
        years: dict[int, str],
        names: dict[int, str],
        prices: _Prices,
        spec: dict[str, Any]) -> dict[str, Any]:
    frame = item.frame
    probabilities = np.asarray(item.families[family], dtype=float)
    outcomes = _binary_outcomes(
        family, frame.home_goals, frame.away_goals)
    # Remis 0.5 zostaje przy klasie 0, tak jak argmax dwóch kolumn.
    yes = (probabilities > 0.5).astype(int)
    losses = per_match_log_loss(probabilities, outcomes)
    shares = final_shares(yes, 2)
    metrics = {
        "label": item.label,
        "role": item.role,
        "n": int(len(outcomes)),
        "log_loss": binary_log_loss(probabilities, outcomes),
        "brier": binary_brier(probabilities, outcomes),
        "ece": expected_calibration_error(probabilities, outcomes),
        "mean_p": float(np.mean(probabilities)),
        "final_shares": _binary_shares(family, shares),
        "reliability": reliability_table(
            probabilities, outcomes, spec["edges"]),
        "segments": _segments(frame.season_ids, losses, years),
        "leagues": league_table(
            frame.league_ids,
            probabilities,
            outcomes,
            yes,
            names),
        "market": _market_score(
            probabilities,
            prices.fair[:, 0],
            prices.complete,
            outcomes,
            spec),
        "roi": _priced_roi(
            yes == outcomes, _binary_selection(yes), prices)}
    if family == FAMILY_OVER_25:
        distribution = _poisson_goal_report(item)
        if distribution is not None:
            metrics.update(distribution)
    return metrics


def _binary_shares(
        family: str,
        shares: list[float]) -> dict[str, float]:
    if family == FAMILY_BTTS:
        return {"no": shares[0], "yes": shares[1]}
    return {"under": shares[0], "over": shares[1]}


def _binary_selection(yes: np.ndarray) -> np.ndarray:
    """Map a yes/no final onto columns ordered positive, then negative."""
    return np.where(yes == 1, 0, 1)


def _segments(
        season_ids: np.ndarray,
        losses: np.ndarray,
        years: dict[int, str]) -> list[dict[str, Any]]:
    labels = season_format_segments(season_ids, years)
    rows: list[dict[str, Any]] = []
    for name in (
            SEASON_FORMAT_SPLIT_YEAR,
            SEASON_FORMAT_CALENDAR_YEAR,
            SEASON_FORMAT_UNKNOWN):
        chosen = labels == name
        count = int(np.sum(chosen))
        if count == 0:
            continue
        rows.append({
            "segment": name,
            "n": count,
            "log_loss": float(np.mean(losses[chosen]))})
    return rows


def _market_score(
        model: np.ndarray,
        market: np.ndarray,
        complete: np.ndarray,
        outcomes: np.ndarray,
        spec: dict[str, Any]) -> dict[str, Any]:
    """Score the model against the consensus, or skip a thin board."""
    # Niepełny rynek jest diagnostyką. Nie zatrzymuje raportu metryk.
    if not bool(np.any(complete)):
        return {"skipped": _NO_MARKET}
    try:
        return market_information_test(
            model[complete],
            market[complete],
            outcomes[complete],
            spec["samples"],
            spec["seed"])
    except ValueError as exc:
        return {"skipped": str(exc)}


def _priced_roi(
        hit: np.ndarray,
        selection: np.ndarray,
        prices: _Prices) -> dict[str, Any]:
    """Flat-stake the model's final at the best available odds."""
    chosen = prices.best[np.arange(len(hit)), selection]
    usable = prices.complete & np.isfinite(chosen)
    if not bool(np.any(usable)):
        return {"skipped": _NO_PRICE}
    return flat_stake_roi(
        np.asarray(hit, dtype=float)[usable],
        chosen[usable],
        BETTING_TAX_RATE)


def _price_board(
        consensus: pd.DataFrame,
        match_ids: np.ndarray,
        event_ids: tuple[int, ...]) -> _Prices:
    width = len(event_ids)
    count = len(match_ids)
    fair = np.full((count, width), np.nan)
    best = np.full((count, width), np.nan)
    lookup = _price_lookup(consensus)
    for index, match_id in enumerate(np.asarray(match_ids).tolist()):
        for class_index, event_id in enumerate(event_ids):
            found = lookup.get((int(match_id), int(event_id)))
            if found is None:
                continue
            fair[index, class_index] = found[0]
            best[index, class_index] = found[1]
    complete = np.isfinite(fair).all(axis=1) & np.isfinite(best).all(axis=1)
    return _Prices(fair=fair, best=best, complete=complete)


def _price_lookup(
        consensus: pd.DataFrame) -> dict[tuple[int, int], tuple[float, float]]:
    lookup: dict[tuple[int, int], tuple[float, float]] = {}
    if consensus.empty:
        return lookup
    for row in consensus.itertuples(index=False):
        lookup[(int(row.match_id), int(row.event_id))] = (
            float(row.fair_p), float(row.best_odds))
    return lookup


def _result_outcomes(
        home_goals: np.ndarray,
        away_goals: np.ndarray) -> np.ndarray:
    home = np.asarray(home_goals)
    away = np.asarray(away_goals)
    outcomes = np.full(len(home), 2, dtype=int)
    outcomes[home > away] = 0
    outcomes[home == away] = 1
    return outcomes


def _binary_outcomes(
        family: str,
        home_goals: np.ndarray,
        away_goals: np.ndarray) -> np.ndarray:
    home = np.asarray(home_goals).astype(int)
    away = np.asarray(away_goals).astype(int)
    if family == FAMILY_BTTS:
        return ((home > 0) & (away > 0)).astype(int)
    return (home + away > 2).astype(int)


def _write_report(report: dict[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8")


def _repo_path(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return (REPO_ROOT / path).resolve()


def _parse_date(value: object, name: str) -> date:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be an ISO date")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an ISO date") from exc


def _plain_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    return value


def _shadow_request(args: object) -> dict[str, Any]:
    family = getattr(args, "family")
    if family not in _FAMILY_ORDER:
        raise ValueError(f"Unknown evaluation family {family!r}")
    date_from = _coerce_date(getattr(args, "date_from"), "date-from")
    date_to = _coerce_date(getattr(args, "date_to"), "date-to")
    if date_from >= date_to:
        raise ValueError("date-from must be before date-to")
    output = getattr(args, "output")
    if not isinstance(output, (str, Path)) or not str(output).strip():
        raise ValueError("output must be a path")
    return {
        "family": family,
        "champion_model": _model_name(
            getattr(args, "champion_model"), "champion-model"),
        "challenger_model": _model_name(
            getattr(args, "challenger_model"), "challenger-model"),
        "date_from": date_from,
        "date_to": date_to,
        "output": str(output)}


def _model_name(value: object, flag: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{flag} must be a model name")
    return value


def _coerce_date(value: object, name: str) -> date:
    if type(value) is date:
        return value
    if isinstance(value, str):
        return _parse_date(value, name)
    raise ValueError(f"{name} must be an ISO date")


def _registry_event_ids(
        family: str,
        champion_model: str,
        challenger_model: str) -> tuple[int, ...]:
    """Read one family's event ids from the two named configs.

    Ids come only from those configs. A key that is missing, not an
    integer, or that disagrees between the two models is an error.
    """
    keys = _FAMILY_EVENT_KEYS[family]
    registry = load_model_registry()
    found: dict[str, int] = {}
    for model_name in (champion_model, challenger_model):
        events = _registry_events(registry, model_name)
        _collect_family_ids(keys, events, model_name, found)
    return tuple(found[key] for key in keys)


def _registry_events(
        registry: dict[str, Path],
        model_name: str) -> dict[str, int | str]:
    if model_name not in registry:
        raise ValueError(
            f"Model {model_name} is not in the model registry")
    return load_model_config(registry[model_name]).events


def _collect_family_ids(
        keys: tuple[str, ...],
        events: dict[str, int | str],
        model_name: str,
        found: dict[str, int]) -> None:
    for key in keys:
        if key not in events:
            raise ValueError(
                f"Model {model_name} config has no event {key}")
        event_id = _configured_event_id(key, events[key], model_name)
        previous = found.get(key)
        if previous is not None and previous != event_id:
            raise ValueError(
                f"Event {key} has ids {previous} and {event_id}")
        found[key] = event_id


def _configured_event_id(
        key: str,
        reference: object,
        model_name: str) -> int:
    if isinstance(reference, bool) or not isinstance(reference, int):
        raise ValueError(
            f"Event {key} in {model_name} must be an integer id")
    return reference


def _finished_ids(finished: pd.DataFrame) -> list[int]:
    _require_frame(finished, _FINISHED_COLUMNS, "finished results")
    return [int(value) for value in finished["id"].tolist()]


def _compared_matches(
        family: str,
        finished: pd.DataFrame,
        published: pd.DataFrame,
        shadow: pd.DataFrame,
        event_ids: tuple[int, ...]) -> dict[str, Any]:
    match_ids = _finished_ids(finished)
    champion = _ready_rows(published, match_ids, event_ids)
    challenger = _ready_rows(shadow, match_ids, event_ids)
    covered = [
        match_id for match_id in match_ids if match_id in champion]
    compared = [
        match_id for match_id in covered if match_id in challenger]
    return {
        "n_finished": len(match_ids),
        "n_champion": len(covered),
        "n_compared": len(compared),
        "missing_rate": _missing_rate(covered, compared),
        "champion_p": _stack_ready(family, champion, compared),
        "challenger_p": _stack_ready(family, challenger, compared),
        "outcomes": _compared_outcomes(family, finished, compared),
        "league_ids": _compared_column(finished, compared, "league")}


def _missing_rate(covered: list[int], compared: list[int]) -> float:
    # Brak wiersza mistrza nie jest luką cienia: nie ma czego porównać.
    if not covered:
        return 1.0
    return (len(covered) - len(compared)) / len(covered)


def _ready_rows(
        values: pd.DataFrame,
        match_ids: list[int],
        event_ids: tuple[int, ...]) -> dict[int, np.ndarray]:
    lookup = _value_lookup(values)
    ready: dict[int, np.ndarray] = {}
    for match_id in match_ids:
        distribution = _match_distribution(lookup, match_id, event_ids)
        if distribution is None:
            continue
        ready[match_id] = distribution
    return ready


def _value_lookup(frame: pd.DataFrame) -> dict[tuple[int, int], float]:
    _require_frame(frame, _VALUE_COLUMNS, "predictions")
    lookup: dict[tuple[int, int], float] = {}
    rows = zip(
        frame["match_id"].tolist(),
        frame["event_id"].tolist(),
        frame["value"].tolist())
    for match_id, event_id, value in rows:
        key = (int(match_id), int(event_id))
        if key in lookup:
            raise ValueError(
                f"Duplicate prediction for match {key[0]} "
                f"event {key[1]}")
        number = _stored_percent(key, value)
        lookup[key] = number
    return lookup


def _stored_percent(key: tuple[int, int], value: object) -> float:
    if isinstance(value, bool) or not isinstance(
            value, (int, float, np.floating)):
        raise ValueError(
            f"Prediction value for match {key[0]} event {key[1]} "
            "must be between 0 and 100")
    number = float(value)
    if not math.isfinite(number) or number < 0.0 or number > 100.0:
        raise ValueError(
            f"Prediction value for match {key[0]} event {key[1]} "
            "must be between 0 and 100")
    return number


def _match_distribution(
        lookup: dict[tuple[int, int], float],
        match_id: int,
        event_ids: tuple[int, ...]) -> np.ndarray | None:
    values: list[float] = []
    for event_id in event_ids:
        found = lookup.get((match_id, event_id))
        if found is None:
            return None
        values.append(found)
    total = float(sum(values))
    if total <= 0.0:
        raise ValueError(
            f"Prediction values for match {match_id} "
            "must sum to more than 0")
    # Suma, nie /100: wiersz procentowy i ułamkowy dają ten sam rozkład.
    return np.asarray(values, dtype=float) / total


def _stack_ready(
        family: str,
        ready: dict[int, np.ndarray],
        match_ids: list[int]) -> np.ndarray:
    if not match_ids:
        if family == FAMILY_RESULT:
            return np.zeros((0, 3), dtype=float)
        return np.zeros((0,), dtype=float)
    stacked = np.vstack([ready[match_id] for match_id in match_ids])
    if family == FAMILY_RESULT:
        return stacked
    return stacked[:, 0]


def _compared_outcomes(
        family: str,
        finished: pd.DataFrame,
        match_ids: list[int]) -> np.ndarray:
    if not match_ids:
        return np.zeros((0,), dtype=int)
    home = _compared_column(finished, match_ids, "home_team_goals")
    away = _compared_column(finished, match_ids, "away_team_goals")
    if family == FAMILY_RESULT:
        return _result_outcomes(home, away)
    return _binary_outcomes(family, home, away)


def _compared_column(
        finished: pd.DataFrame,
        match_ids: list[int],
        column: str) -> np.ndarray:
    if not match_ids:
        return np.zeros((0,), dtype=int)
    lookup = {
        int(match_id): value
        for match_id, value in zip(
            finished["id"].tolist(),
            finished[column].tolist())}
    return np.asarray(
        [int(lookup[match_id]) for match_id in match_ids],
        dtype=int)


def _shadow_document(
        request: dict[str, Any],
        champion_id: int,
        challenger_id: int,
        compared: dict[str, Any],
        decision: dict[str, Any]) -> dict[str, Any]:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "champion_model": request["champion_model"],
        "challenger_model": request["challenger_model"],
        "champion_model_id": champion_id,
        "challenger_model_id": challenger_id,
        "date_from": request["date_from"].isoformat(),
        "date_to": request["date_to"].isoformat(),
        "sport_id": _SHADOW_SPORT_ID,
        "n_finished": compared["n_finished"],
        "n_champion": compared["n_champion"],
        "n_compared": compared["n_compared"],
        "missing_rate": compared["missing_rate"],
        "metrics": _shadow_metrics(request["family"], compared),
        "family": decision["family"],
        "log_loss": decision["log_loss"],
        "passed": decision["passed"],
        "checks": decision["checks"]}


def _shadow_metrics(
        family: str,
        compared: dict[str, Any]) -> dict[str, Any]:
    outcomes = compared["outcomes"]
    if len(outcomes) == 0:
        skipped = {"skipped": _NO_COMPARED}
        return {"champion": skipped, "challenger": skipped}
    return {
        "champion": _family_scores(
            family, compared["champion_p"], outcomes),
        "challenger": _family_scores(
            family, compared["challenger_p"], outcomes)}


def _family_scores(
        family: str,
        probabilities: np.ndarray,
        outcomes: np.ndarray) -> dict[str, Any]:
    if family == FAMILY_RESULT:
        return _result_scores(probabilities, outcomes)
    return _binary_scores(family, probabilities, outcomes)


def _result_scores(
        probabilities: np.ndarray,
        outcomes: np.ndarray) -> dict[str, Any]:
    shares = final_shares(
        np.argmax(probabilities, axis=1).astype(int), 3)
    return {
        "n": int(len(outcomes)),
        "log_loss": multiclass_log_loss(probabilities, outcomes),
        "brier": multiclass_brier(probabilities, outcomes),
        "ece": expected_calibration_error(probabilities, outcomes),
        "mean_p": {
            "h": float(np.mean(probabilities[:, 0])),
            "d": float(np.mean(probabilities[:, 1])),
            "a": float(np.mean(probabilities[:, 2]))},
        "final_shares": {
            "h": shares[0],
            "d": shares[1],
            "a": shares[2]}}


def _binary_scores(
        family: str,
        probabilities: np.ndarray,
        outcomes: np.ndarray) -> dict[str, Any]:
    vector = np.asarray(probabilities, dtype=float)
    yes = (vector > 0.5).astype(int)
    shares = final_shares(yes, 2)
    return {
        "n": int(len(outcomes)),
        "log_loss": binary_log_loss(vector, outcomes),
        "brier": binary_brier(vector, outcomes),
        "ece": expected_calibration_error(vector, outcomes),
        "mean_p": float(np.mean(vector)),
        "final_shares": _binary_shares(family, shares)}


def _require_frame(
        frame: object,
        columns: tuple[str, ...],
        label: str) -> None:
    if not isinstance(frame, pd.DataFrame):
        raise ValueError(f"{label} must be a DataFrame")
    missing = [name for name in columns if name not in frame.columns]
    if missing:
        raise ValueError(
            f"{label} are missing " + ", ".join(missing))


def _promotion_request(args: object) -> dict[str, Any]:
    model_name = _model_name(getattr(args, "model_name"), "model-name")
    force = bool(getattr(args, "force", False))
    evidence = None if force else _evidence_paths(args)
    return {
        "model_name": model_name,
        "families": _requested_families(
            getattr(args, "event_family", None)),
        "dry_run": bool(getattr(args, "dry_run", False)),
        "evidence": evidence}


def _requested_families(raw: object) -> list[str]:
    if isinstance(raw, str) or not isinstance(raw, list) or not raw:
        raise ValueError("At least one event family is required")
    names: list[str] = []
    for name in raw:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Event family name must be non-empty")
        if name in names:
            raise ValueError(f"Event family {name} is repeated")
        names.append(name)
    return names


def _evidence_paths(args: object) -> tuple[Path, Path]:
    return (
        _report_path(getattr(args, "offline_report", None), "offline"),
        _report_path(getattr(args, "shadow_report", None), "shadow"))


def _report_path(value: object, control: str) -> Path:
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError(f"Missing promotion evidence: {control}")
    return Path(value)


def _resolved_config_events(model_name: str) -> dict[str, int]:
    registry = load_model_registry()
    if model_name not in registry:
        raise ValueError(
            f"Model {model_name} is not in the model registry")
    loaded = load_model_config(registry[model_name])
    if not isinstance(loaded, FutureEventsRunConfig):
        raise ValueError(
            f"Model {model_name} is not a future-events model")
    return resolve_event_map(loaded.events)


def _load_named_families(
        names: list[str],
        events: dict[str, int]) -> list[_NamedFamily]:
    found = _fetch_named_families(names)
    loaded: list[_NamedFamily] = []
    for name in names:
        row = found.get(name)
        if row is None:
            raise ValueError(f"Unknown event family: {name}")
        event_ids = {int(event_id) for event_id in row["event_ids"]}
        loaded.append(_NamedFamily(
            family_id=int(row["id"]),
            name=name,
            event_ids=tuple(sorted(event_ids)),
            report_family=_report_family(name, events, event_ids)))
    return loaded


def _report_family(
        name: str,
        events: dict[str, int],
        event_ids: set[int]) -> str:
    # Kubełki goli i dokładny wynik nie mają własnego raportu.
    anchored: list[str] = []
    follows_ou = False
    for key, event_id in events.items():
        if event_id not in event_ids:
            continue
        anchor = _REPORT_ANCHORS.get(key)
        if anchor is not None:
            if anchor not in anchored:
                anchored.append(anchor)
            continue
        if key.startswith(_OU_KEY_PREFIXES):
            follows_ou = True
    if len(anchored) == 1:
        return anchored[0]
    if len(anchored) > 1:
        listed = ", ".join(anchored)
        raise ValueError(f"Event family {name} maps to {listed}")
    if follows_ou:
        return FAMILY_OVER_25
    raise ValueError(
        f"Event family {name} is not covered by the model config")


def _require_promotion_evidence(
        model_name: str,
        family: str,
        offline_path: Path,
        shadow_path: Path) -> None:
    offline = _promotion_report(offline_path, "offline")
    if not _offline_passed(offline, model_name, family):
        raise ValueError(
            "Missing promotion evidence: offline "
            f"for {model_name} on {family}")
    shadow = _promotion_report(shadow_path, "shadow")
    if not _shadow_passed(shadow, model_name, family):
        raise ValueError(
            "Missing promotion evidence: shadow "
            f"for {model_name} on {family}")


def _promotion_report(path: Path, control: str) -> dict[str, Any]:
    """Read one report, naming the control when the file is unusable."""
    try:
        return _read_json_object(path)
    except (FileNotFoundError, ValueError) as exc:
        raise ValueError(
            f"Missing promotion evidence: {control} ({exc})") from exc


def _read_json_object(path: Path) -> dict[str, Any]:
    source = _report_file(path)
    try:
        raw = json.loads(source.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Report is not valid JSON: {source}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"Report must be a JSON object: {source}")
    return raw


def _report_file(value: Path) -> Path:
    if value.is_file():
        return value
    repo = REPO_ROOT / value
    if repo.is_file():
        return repo
    raise FileNotFoundError(f"Report file not found: {value}")


def _offline_passed(
        report: dict[str, Any],
        model_name: str,
        family: str) -> bool:
    decisions = report.get("decisions")
    spec = report.get("spec")
    if not isinstance(decisions, list) or not isinstance(spec, dict):
        return False
    labels = _labels_for_model(spec, model_name)
    if not labels:
        return False
    for decision in decisions:
        if not isinstance(decision, dict):
            continue
        if decision.get("family") != family:
            continue
        if decision.get("label") not in labels:
            continue
        if decision.get("passed") is True:
            return True
    return False


def _labels_for_model(spec: dict[str, Any], model_name: str) -> set[str]:
    candidates = spec.get("candidates")
    if not isinstance(candidates, list):
        return set()
    labels: set[str] = set()
    for row in candidates:
        if not isinstance(row, dict):
            continue
        label = row.get("label")
        config = row.get("config")
        if not isinstance(label, str) or not isinstance(config, str):
            continue
        if _config_model_name(config) == model_name:
            labels.add(label)
    return labels


def _config_model_name(relative: str) -> str:
    try:
        loaded = load_model_config(_repo_path(relative))
    except FileNotFoundError as exc:
        raise ValueError(
            "Missing promotion evidence: offline "
            f"({exc})") from exc
    return loaded.model_name


def _shadow_passed(
        report: dict[str, Any],
        model_name: str,
        family: str) -> bool:
    return (
        report.get("challenger_model") == model_name
        and report.get("family") == family
        and report.get("passed") is True)


def _require_promotable_roles(
        roles: ModelRoles,
        model_id: int,
        model_name: str,
        families: list[_NamedFamily]) -> None:
    for family in families:
        match = _role_for(roles, model_id, family.family_id)
        if match is None:
            raise ValueError(
                f"Model {model_name} has no role for "
                f"event family {family.name}")
        if match.raw_status not in _PROMOTABLE_STATUSES:
            raise ValueError(
                f"Model {model_name} status for {family.name} "
                f"is {match.raw_status!r}; expected challenger "
                "or retired")


def _role_for(
        roles: ModelRoles,
        model_id: int,
        family_id: int) -> FamilyRole | None:
    for role in roles.roles:
        if role.model_id != model_id:
            continue
        if role.event_family_id != family_id:
            continue
        return role
    return None


def _status_updates(
        roles: ModelRoles,
        model_id: int,
        families: list[_NamedFamily]) -> dict[tuple[int, int], str]:
    updates: dict[tuple[int, int], str] = {}
    for family in families:
        for role in roles.champions_of(family.family_id):
            if role.model_id == model_id:
                continue
            updates[(role.model_id, family.family_id)] = (
                MODEL_STATUS_RETIRED)
    for family in families:
        updates[(model_id, family.family_id)] = MODEL_STATUS_CHAMPION
    return updates


def _ensure_promoted_lineup(
        roles: ModelRoles,
        updates: dict[tuple[int, int], str],
        active: dict[int, int],
        registry: dict[str, Path]) -> None:
    # Po UPDATE models odczyt liczy NULL nowym active. Wiersz spoza
    # planu, który przez to zmienia status, blokuje zapis.
    _reject_status_drift(roles, updates, active)
    build_lineup(_roles_after(roles, updates, active), registry)


def _reject_status_drift(
        roles: ModelRoles,
        updates: dict[tuple[int, int], str],
        active: dict[int, int]) -> None:
    drifted: list[str] = []
    ordered = sorted(
        roles.roles,
        key=lambda role: (role.model_name, role.event_family_id))
    for role in ordered:
        key = (role.model_id, role.event_family_id)
        if key in updates:
            continue
        previous = roles.active_by_model.get(role.model_id, 0)
        updated = active.get(role.model_id, previous)
        before = effective_status(role.raw_status, previous)
        after = effective_status(role.raw_status, updated)
        if before == after:
            continue
        drifted.append(
            f"{role.model_name} event family {role.event_family_id}")
    if not drifted:
        return
    listed = ", ".join(drifted)
    raise ValueError(
        "Promotion would change a family outside the plan: "
        f"{listed}")


def _roles_after(
        roles: ModelRoles,
        updates: dict[tuple[int, int], str],
        active: dict[int, int]) -> ModelRoles:
    copied: list[FamilyRole] = []
    for role in roles.roles:
        key = (role.model_id, role.event_family_id)
        raw = updates.get(key, role.raw_status)
        flag = active.get(
            role.model_id,
            roles.active_by_model.get(role.model_id, 0))
        copied.append(FamilyRole(
            model_id=role.model_id,
            model_name=role.model_name,
            event_family_id=role.event_family_id,
            status=effective_status(raw, flag),
            raw_status=raw))
    return ModelRoles(
        roles=tuple(copied),
        active_by_model=dict(active))


def _promotion_statements(
        roles: ModelRoles,
        model_id: int,
        families: list[_NamedFamily],
        active: dict[int, int]
        ) -> tuple[list[dict[str, Any]], list[dict[str, int]]]:
    statements: list[dict[str, Any]] = []
    retire = _retire_pairs(roles, model_id, families)
    if retire:
        statements.append(_retire_statement(retire))
    family_ids = [family.family_id for family in families]
    statements.append(_champion_statement(model_id, family_ids))
    active_rows: list[dict[str, int]] = []
    changed = sorted(_rewritten_model_ids(roles, model_id, families))
    for changed_id in changed:
        flag = active[changed_id]
        statements.append({
            "sql": _ACTIVE_SQL,
            "params": [flag, changed_id]})
        active_rows.append({
            "model_id": changed_id,
            "active": flag})
    return statements, active_rows


def _rewritten_model_ids(
        roles: ModelRoles,
        model_id: int,
        families: list[_NamedFamily]) -> set[int]:
    owners = {model_id}
    for family in families:
        for role in roles.champions_of(family.family_id):
            if role.model_id != model_id:
                owners.add(role.model_id)
    return owners


def _active_map(
        roles: ModelRoles,
        updates: dict[tuple[int, int], str]) -> dict[int, int]:
    merged = dict(roles.active_by_model)
    for model_id in {pair[0] for pair in updates}:
        merged[model_id] = _next_active(roles, model_id, updates)
    return merged


def _retire_pairs(
        roles: ModelRoles,
        model_id: int,
        families: list[_NamedFamily]) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    for family in families:
        owners = sorted({
            role.model_id
            for role in roles.champions_of(family.family_id)
            if role.model_id != model_id})
        for owner in owners:
            pairs.append((owner, family.family_id))
    return pairs


def _next_active(
        roles: ModelRoles,
        model_id: int,
        updates: dict[tuple[int, int], str]) -> int:
    # NULL jest mistrzem tylko przy dotychczasowym active.
    # Nowe active wynika z tego rozstrzygnięcia, nie z samego siebie.
    current = roles.active_by_model.get(model_id, 0)
    for role in roles.roles:
        if role.model_id != model_id:
            continue
        raw = updates.get(
            (model_id, role.event_family_id), role.raw_status)
        if effective_status(raw, current) == MODEL_STATUS_CHAMPION:
            return 1
    return 0


def _retire_statement(pairs: list[tuple[int, int]]) -> dict[str, Any]:
    slots = ", ".join(["(%s, %s)"] * len(pairs))
    params: list[int] = []
    for model_id, family_id in pairs:
        params.extend((model_id, family_id))
    return {
        "sql": _RETIRE_SQL.format(pairs=slots),
        "params": params}


def _champion_statement(
        model_id: int,
        family_ids: list[int]) -> dict[str, Any]:
    slots = ", ".join(["%s"] * len(family_ids))
    return {
        "sql": _CHAMPION_SQL.format(ids=slots),
        "params": [model_id, *family_ids]}


def _promotion_document(
        request: dict[str, Any],
        model_id: int,
        families: list[_NamedFamily],
        statements: list[dict[str, Any]],
        active_rows: list[dict[str, int]]) -> dict[str, Any]:
    return {
        "dry_run": request["dry_run"],
        "applied": False,
        "model_name": request["model_name"],
        "model_id": model_id,
        "evidence_family": families[0].report_family,
        "event_families": [
            {
                "name": family.name,
                "id": family.family_id,
                "report_family": family.report_family}
            for family in families],
        "statements": statements,
        "active": active_rows}


def _execute_promotion(statements: list[dict[str, Any]]) -> None:
    with get_db_connection() as connection:
        cursor = connection.cursor()
        try:
            for statement in statements:
                cursor.execute(
                    statement["sql"], tuple(statement["params"]))
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()


def _lineup_entry(
        entry: LineupEntry,
        names: dict[int, str]) -> dict[str, Any]:
    families = []
    for family_id in sorted(entry.family_statuses):
        families.append({
            "event_family_id": family_id,
            "name": names.get(family_id),
            "status": entry.family_statuses[family_id]})
    return {
        "model": entry.model_name,
        "model_id": entry.model_id,
        "config": str(entry.config_path),
        "families": families}


def _family_names(family_ids: list[int]) -> dict[int, str]:
    unique = list(dict.fromkeys(family_ids))
    if not unique:
        return {}
    placeholders = ", ".join(["%s"] * len(unique))
    query = (
        "SELECT id, name FROM event_families WHERE id IN ("
        + placeholders
        + ")")
    with get_db_connection() as conn:
        frame = pd.read_sql(query, conn, params=tuple(unique))
    return {
        int(row["id"]): str(row["name"])
        for _, row in frame.iterrows()}


def _fetch_named_families(names: list[str]) -> dict[str, dict[str, Any]]:
    placeholders = ", ".join(["%s"] * len(names))
    query = (
        "SELECT ef.id, ef.name, efm.event_id "
        "FROM event_families ef "
        "LEFT JOIN event_family_mappings efm "
        "ON efm.event_family_id = ef.id "
        "WHERE ef.sport_id = %s AND ef.name IN ("
        + placeholders
        + ")")
    params = (_FOOTBALL_SPORT_ID, *names)
    with get_db_connection() as conn:
        frame = pd.read_sql(query, conn, params=params)
    grouped: dict[str, dict[str, Any]] = {}
    for _, row in frame.iterrows():
        name = str(row["name"])
        bucket = grouped.setdefault(
            name, {"id": int(row["id"]), "event_ids": set()})
        if _missing_cell(row["event_id"]):
            continue
        bucket["event_ids"].add(int(row["event_id"]))
    return grouped


def _missing_cell(value: object) -> bool:
    if value is None:
        return True
    return bool(pd.isna(value))
