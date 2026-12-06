"""Frozen-test probabilities for one saved football model."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np

from models.pipeline.core import artifacts
from models.pipeline.core.artifacts import ARTIFACT_CALIBRATOR_NAME
from models.pipeline.core.artifacts import ARTIFACT_KERAS_MODEL_NAME
from models.pipeline.core.artifacts import ARTIFACT_LEAGUE_VOCAB_NAME
from models.pipeline.core.artifacts import ARTIFACT_META_NAME
from models.pipeline.core.artifacts import ARTIFACT_SCALER_NAME
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import SequenceBatch
from models.pipeline.core.config import load_model_config
from models.pipeline.core.registry import get_feature_builder
from models.pipeline.data.match_history_repository import (
    CHAMPIONS_LEAGUE_ID)
from models.pipeline.data.match_history_repository import (
    fetch_finished_matches)
from models.pipeline.prediction.decision_rules import DrawBandRule
from models.pipeline.prediction.decision_rules import apply_rule_to_matrix
from models.pipeline.prediction.dixon_coles import apply_dixon_coles
from models.pipeline.prediction.score_matrix import btts_probability
from models.pipeline.prediction.score_matrix import derive_goal_markets
from models.pipeline.prediction.score_matrix import full_score_matrix
from models.pipeline.prediction.score_matrix import goal_markets_from_matrix
from models.pipeline.prediction.score_matrix import result_probabilities
from models.pipeline.prediction.score_matrix import score_matrix_from_lambdas
from models.pipeline.training.calibration import apply_calibration
from models.pipeline.training.model_inputs import model_inputs


FAMILY_RESULT = "result"
FAMILY_BTTS = "btts"
FAMILY_OVER_25 = "over_25"
# Kolejność kubełków goli w raporcie O/U. Ostatni to 6+.
GOAL_BUCKET_KEYS = ("0", "1", "2", "3", "4", "5", "6+")
CANDIDATE_ROLES = frozenset({"champion", "control", "challenger"})

_TASK_FAMILY = {
    "result": FAMILY_RESULT,
    "btts": FAMILY_BTTS,
    "goals_poisson": FAMILY_OVER_25}


@dataclass(frozen=True)
class EvaluationFrame:
    """Matches and outcomes shared by every probability column."""

    match_ids: np.ndarray
    league_ids: np.ndarray
    season_ids: np.ndarray
    dates: np.ndarray
    home_goals: np.ndarray
    away_goals: np.ndarray


@dataclass(frozen=True)
class CandidateOutput:
    """One model's probabilities on its own match rows."""

    label: str
    role: str
    frame: EvaluationFrame
    families: dict[str, np.ndarray]
    result_finals: np.ndarray | None
    expected_goals: np.ndarray | None
    # Wiersz: prawdopodobieństwa 0, 1, 2, 3, 4, 5 i 6+.
    goal_buckets: np.ndarray | None = None
    # Kolumny to 0:0 i 1:1, w tej kolejności.
    exact_scores: np.ndarray | None = None


def family_of_task(task_type: str) -> str:
    """Return the report family produced by a future-event task."""
    if task_type not in _TASK_FAMILY:
        raise ValueError(f"Task {task_type!r} has no evaluation family")
    return _TASK_FAMILY[task_type]


def produced_families(config: FutureEventsRunConfig) -> list[str]:
    """Return report families in compare-models order.

    A Poisson model always fills over/under. ``derived_families``
    add 1X2 and BTTS before that column. The spec must list the
    same names in this order.
    """
    if config.task_type != "goals_poisson":
        return [family_of_task(config.task_type)]
    names = [
        family
        for family in (FAMILY_RESULT, FAMILY_BTTS)
        if family in config.derived_families]
    names.append(FAMILY_OVER_25)
    return names


def load_candidate_output(
        label: str,
        role: str,
        config_path: Path,
        test_from: date,
        test_to: date,
        *,
        decision_rule: DrawBandRule | None = None,
        override_decision_rule: bool = False) -> CandidateOutput:
    """Score one saved model on matches in ``[test_from, test_to)``.

    ``test_to`` is exclusive because finished-match history uses
    ``game_date < date_to``. Features still come only from earlier
    matches, including Champions League. Those matches are not
    scored: daily prediction refuses league 42. A missing artifact
    names ``label`` and is reported before any database read.

    ``override_decision_rule`` replaces the config draw rule with
    ``decision_rule``. ``None`` then keeps argmax. Without the flag
    the config rule is used.
    """
    if role not in CANDIDATE_ROLES:
        raise ValueError(f"Unknown candidate role {role!r}")
    if test_from >= test_to:
        raise ValueError("test_from must be before test_to")
    loaded = load_model_config(config_path)
    if not isinstance(loaded, FutureEventsRunConfig):
        raise ValueError(
            f"Candidate {label} config is not a future-event model")
    config = loaded.model_copy(update={"date_to": test_to})
    rule = _resolved_rule(
        config, decision_rule, override_decision_rule, label)
    _require_saved_model(config.artifact_dir, label, config)
    payload = _training_payload(config)
    positions = _score_positions(payload, test_from, label)
    batch = _require_batch(payload, positions)
    values = _predict_rows(config, batch, positions, label)
    families, finals, expected, buckets, scores = _output_columns(
        config, values, label, rule)
    return CandidateOutput(
        label=label,
        role=role,
        frame=_slice_frame(payload, positions),
        families=families,
        result_finals=finals,
        expected_goals=expected,
        goal_buckets=buckets,
        exact_scores=scores)


def align_outputs(
        outputs: Sequence[CandidateOutput]) -> list[CandidateOutput]:
    """Keep the shared matches in the first candidate's order."""
    if isinstance(outputs, (str, bytes)) or not isinstance(outputs, Sequence):
        raise ValueError("outputs must be a sequence of candidates")
    rows = list(outputs)
    if not rows:
        raise ValueError("outputs must contain at least one candidate")
    indexes = [_match_index(item) for item in rows]
    shared = set(indexes[0])
    for index in indexes[1:]:
        shared &= set(index)
    if not shared:
        raise ValueError("candidates have no matches in common")
    # Kolejność pierwszego kandydata, żeby wiersze dało się porównać.
    order = [match_id for match_id in indexes[0] if match_id in shared]
    return [
        _slice_candidate(item, order, index)
        for item, index in zip(rows, indexes)]


def _resolved_rule(
        config: FutureEventsRunConfig,
        decision_rule: DrawBandRule | None,
        override: bool,
        label: str) -> DrawBandRule | None:
    """Return the spec rule when it overrides, otherwise the config rule."""
    if override and decision_rule is not None and not isinstance(
            decision_rule, DrawBandRule):
        raise TypeError("decision_rule must be a DrawBandRule or None")
    rule = decision_rule if override else config.decision_rule
    if rule is not None and not _owns_result(config):
        raise ValueError(
            f"Candidate {label} decision_rule requires the result family")
    return rule


def _owns_result(config: FutureEventsRunConfig) -> bool:
    """Return whether this config is the source of the 1X2 family."""
    return (
        config.task_type == "result"
        or "result" in config.derived_families)


def _output_columns(
        config: FutureEventsRunConfig,
        values: np.ndarray,
        label: str,
        rule: DrawBandRule | None) -> tuple[
            dict[str, np.ndarray],
            np.ndarray | None,
            np.ndarray | None,
            np.ndarray | None,
            np.ndarray | None]:
    """Map network output onto families, finals and Poisson diagnostics."""
    if config.task_type == "goals_poisson":
        return _poisson_families(config, values, label, rule)
    families, finals, expected = _families_from_task(
        config.task_type, values, config.max_goals, label)
    if FAMILY_RESULT in families:
        finals = apply_rule_to_matrix(families[FAMILY_RESULT], rule)
    return families, finals, expected, None, None


def _poisson_families(
        config: FutureEventsRunConfig,
        values: np.ndarray,
        label: str,
        rule: DrawBandRule | None) -> tuple[
            dict[str, np.ndarray],
            np.ndarray | None,
            np.ndarray,
            np.ndarray,
            np.ndarray]:
    """Build over/under, derived markets and exact-score columns."""
    rates = _lambda_matrix(values, label)
    rho = _read_dixon_coles_rho(config)
    count = rates.shape[0]
    over = np.empty(count, dtype=float)
    buckets = np.empty((count, len(GOAL_BUCKET_KEYS)), dtype=float)
    scores = np.empty((count, 2), dtype=float)
    result = _empty_result(config, count)
    btts = _empty_btts(config, count)
    for index in range(count):
        _write_poisson_match(
            index,
            float(rates[index, 0]),
            float(rates[index, 1]),
            config,
            rho,
            over,
            buckets,
            scores,
            result,
            btts)
    return _pack_poisson(over, result, btts, rates, rule, buckets, scores)


def _empty_result(
        config: FutureEventsRunConfig,
        count: int) -> np.ndarray | None:
    if "result" not in config.derived_families:
        return None
    return np.empty((count, 3), dtype=float)


def _empty_btts(
        config: FutureEventsRunConfig,
        count: int) -> np.ndarray | None:
    if "btts" not in config.derived_families:
        return None
    return np.empty(count, dtype=float)


def _write_poisson_match(
        index: int,
        home: float,
        away: float,
        config: FutureEventsRunConfig,
        rho: float | None,
        over: np.ndarray,
        buckets: np.ndarray,
        scores: np.ndarray,
        result: np.ndarray | None,
        btts: np.ndarray | None) -> None:
    markets, exact = _poisson_markets(home, away, config, rho)
    over[index] = float(markets["over_25"])
    buckets[index] = _bucket_row(markets)
    scores[index, 0] = float(exact[0, 0])
    scores[index, 1] = float(exact[1, 1])
    if result is None and btts is None:
        return
    derived = _derived_matrix(home, away, config, exact)
    if result is not None:
        result[index] = result_probabilities(derived)
    if btts is not None:
        btts[index] = btts_probability(derived)


def _poisson_markets(
        home: float,
        away: float,
        config: FutureEventsRunConfig,
        rho: float | None) -> tuple[dict[str, object], np.ndarray]:
    """Return total markets and the matrix that holds 0:0 and 1:1."""
    if config.score_model == "dixon_coles":
        # Jedna macierz DC zasila O/U, rozkład goli i rodziny pochodne.
        if rho is None:
            raise KeyError("dixon_coles_rho")
        matrix = apply_dixon_coles(
            full_score_matrix(home, away), home, away, rho)
        return goal_markets_from_matrix(matrix), matrix
    # V1 liczy O/U z sumy lambd. Macierz złożona zostaje dla 0:0 i 1:1.
    matrix = score_matrix_from_lambdas(home, away, config.max_goals)
    return derive_goal_markets(matrix, home, away), matrix


def _derived_matrix(
        home: float,
        away: float,
        config: FutureEventsRunConfig,
        exact: np.ndarray) -> np.ndarray:
    """Return the matrix used for 1X2 and BTTS."""
    if config.score_model == "dixon_coles":
        return exact
    # Predyktor pary bierze pełną macierz, nie złożoną siatkę O/U.
    return full_score_matrix(home, away)


def _bucket_row(markets: dict[str, object]) -> np.ndarray:
    raw = markets["total_buckets"]
    if not isinstance(raw, dict):
        raise ValueError("total_buckets must be a mapping")
    return np.array(
        [float(raw[key]) for key in GOAL_BUCKET_KEYS], dtype=float)


def _pack_poisson(
        over: np.ndarray,
        result: np.ndarray | None,
        btts: np.ndarray | None,
        rates: np.ndarray,
        rule: DrawBandRule | None,
        buckets: np.ndarray,
        scores: np.ndarray) -> tuple[
            dict[str, np.ndarray],
            np.ndarray | None,
            np.ndarray,
            np.ndarray,
            np.ndarray]:
    families: dict[str, np.ndarray] = {
        FAMILY_OVER_25: np.clip(over, 0.0, 1.0)}
    finals = None
    if result is not None:
        families[FAMILY_RESULT] = result
        finals = apply_rule_to_matrix(result, rule)
    if btts is not None:
        families[FAMILY_BTTS] = btts
    expected = rates[:, 0] + rates[:, 1]
    return families, finals, expected, buckets, scores


def _read_dixon_coles_rho(
        config: FutureEventsRunConfig) -> float | None:
    """Return artifact rho, or None for independent Poisson."""
    if config.score_model != "dixon_coles":
        return None
    meta = artifacts.load_meta(config.artifact_dir)
    if "dixon_coles_rho" not in meta:
        raise KeyError("dixon_coles_rho")
    return float(meta["dixon_coles_rho"])


def _lambda_matrix(values: np.ndarray, label: str) -> np.ndarray:
    """Return non-negative lambdas with shape ``(n, 2)``."""
    rates = np.asarray(values, dtype=float)
    if rates.ndim == 1:
        rates = rates.reshape(1, -1)
    if rates.ndim != 2 or rates.shape[1] != 2 or rates.shape[0] == 0:
        raise ValueError(
            f"Candidate {label} must output shape (n, 2) lambdas")
    if not np.isfinite(rates).all():
        raise ValueError(f"Candidate {label} returned non-finite lambdas")
    return np.maximum(rates, 0.0)


def _families_from_task(
        task_type: str,
        values: np.ndarray,
        max_goals: int,
        label: str) -> tuple[
            dict[str, np.ndarray], np.ndarray | None, np.ndarray | None]:
    """Map a raw ``model.predict`` array onto report families."""
    family = family_of_task(task_type)
    if family == FAMILY_RESULT:
        matrix = _class_matrix(values, 3, label)
        return (
            {FAMILY_RESULT: matrix},
            np.argmax(matrix, axis=1).astype(int),
            None)
    if family == FAMILY_BTTS:
        matrix = _class_matrix(values, 2, label)
        return ({FAMILY_BTTS: matrix[:, 1]}, None, None)
    over, expected = _over_and_expected(values, max_goals, label)
    return ({FAMILY_OVER_25: over}, None, expected)


def _require_saved_model(
        artifact_dir: Path,
        label: str,
        config: FutureEventsRunConfig) -> None:
    """Reject a candidate before history is loaded."""
    # Literówka w spec nie powinna otwierać bazy ani budować cech.
    directory = Path(artifact_dir)
    model_file = directory / ARTIFACT_KERAS_MODEL_NAME
    scaler_file = directory / ARTIFACT_SCALER_NAME
    vocab_file = directory / ARTIFACT_LEAGUE_VOCAB_NAME
    calibrator_file = directory / ARTIFACT_CALIBRATOR_NAME
    needs_vocab = config.league_embedding_dim > 0
    needs_calibrator = config.calibration == "temperature_isotonic"
    vocab_ready = not needs_vocab or vocab_file.is_file()
    calibrator_ready = not needs_calibrator or calibrator_file.is_file()
    temperature_ready = _calibration_meta_ready(directory, config)
    needs_rho = config.score_model == "dixon_coles"
    meta_file = directory / ARTIFACT_META_NAME
    rho_ready = not needs_rho or meta_file.is_file()
    if (
            model_file.is_file()
            and scaler_file.is_file()
            and vocab_ready
            and calibrator_ready
            and temperature_ready
            and rho_ready):
        _reject_missing_rho(directory, needs_rho)
        return
    raise FileNotFoundError(
        f"Candidate {label} is missing an artifact in {directory}")


def _reject_missing_rho(directory: Path, needs_rho: bool) -> None:
    """Raise when a Dixon-Coles artifact has no saved rho."""
    if not needs_rho:
        return
    meta = artifacts.load_meta(directory)
    if "dixon_coles_rho" not in meta:
        raise KeyError("dixon_coles_rho")


def _calibration_meta_ready(
        directory: Path,
        config: FutureEventsRunConfig) -> bool:
    """Return whether meta.json carries the temperature this config fits."""
    if config.calibration == "none":
        return True
    meta = artifacts.load_meta(directory)
    return (
        meta.get("calibration") == config.calibration
        and meta.get("temperature") is not None)


def _training_payload(config: FutureEventsRunConfig) -> dict[str, object]:
    matches = fetch_finished_matches(config.sport_id, config.date_to)
    if matches.empty:
        raise ValueError("No finished matches available for evaluation")
    builder = get_feature_builder(config.feature_builder)
    method = getattr(builder, "build_training_batch", None)
    if method is None:
        raise TypeError(
            f"{type(builder).__name__} must implement build_training_batch")
    payload = method(matches, config)
    if not isinstance(payload, dict):
        raise TypeError("Feature builder must return a training payload")
    return payload


def _score_positions(
        payload: dict[str, object],
        test_from: date,
        label: str) -> np.ndarray:
    """Return test-window rows that daily prediction would publish."""
    positions = _test_positions(payload.get("dates"), test_from, label)
    return _drop_champions_league(payload, positions, label)


def _drop_champions_league(
        payload: dict[str, object],
        positions: np.ndarray,
        label: str) -> np.ndarray:
    """Drop league 42 from the scored rows, not from the history."""
    # Historia zostaje: predykcja lig ligowych też widzi mecze LM.
    leagues = _payload_column(payload, "league_ids", positions)
    kept = positions[np.asarray(leagues) != CHAMPIONS_LEAGUE_ID]
    if kept.size == 0:
        raise ValueError(
            f"Candidate {label} has no scored matches after "
            "excluding Champions League")
    return kept


def _test_positions(
        dates: object,
        test_from: date,
        label: str) -> np.ndarray:
    if dates is None:
        raise ValueError("Training payload is missing dates")
    stamps = np.asarray(dates, dtype="datetime64[ns]")
    if stamps.ndim != 1:
        raise ValueError("Training dates must be one-dimensional")
    positions = np.flatnonzero(stamps >= np.datetime64(test_from))
    if positions.size == 0:
        raise ValueError(
            f"Candidate {label} has no matches on or after {test_from}")
    return positions


def _require_batch(
        payload: dict[str, object],
        positions: np.ndarray) -> SequenceBatch:
    batch = payload.get("batch")
    if not isinstance(batch, SequenceBatch):
        raise TypeError("Feature builder did not return SequenceBatch")
    if batch.X_home.shape[0] <= int(positions.max()):
        raise ValueError("Training batch is shorter than the date mask")
    return batch


def _candidate_league_vocab(
        config: FutureEventsRunConfig) -> list[int] | None:
    """Load the saved vocabulary when the candidate embeds leagues."""
    if config.league_embedding_dim <= 0:
        return None
    return artifacts.load_league_vocab(config.artifact_dir)


def _predict_rows(
        config: FutureEventsRunConfig,
        batch: SequenceBatch,
        positions: np.ndarray,
        label: str) -> np.ndarray:
    try:
        scaler = artifacts.load_scaler_artifact(
            config.artifact_dir, required=True)
        model = artifacts.load_keras_model_artifact(config.artifact_dir)
        league_vocab = _candidate_league_vocab(config)
    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Candidate {label} is missing an artifact: {exc}") from exc
    if scaler is None:
        raise FileNotFoundError(
            f"Candidate {label} is missing a scaler artifact")
    league_ids = None
    if batch.league_ids is not None:
        league_ids = batch.league_ids[positions]
    # Składanie pola po polu gubi kotwicę, a sieć V2 ma ją jako wejście.
    log_anchor = None
    if batch.log_anchor is not None:
        log_anchor = batch.log_anchor[positions]
    window = SequenceBatch(
        X_home=batch.X_home[positions],
        X_away=batch.X_away[positions],
        X_static=scaler.transform(batch.X_static[positions]),
        league_ids=league_ids,
        log_anchor=log_anchor)
    values = np.asarray(model.predict(
        model_inputs(window, config, league_vocab),
        verbose=0), dtype=float)
    return _apply_saved_calibration(config, values)


def _apply_saved_calibration(
        config: FutureEventsRunConfig,
        values: np.ndarray) -> np.ndarray:
    """Use the same temperature and isotonic map as pair prediction.

    Goals stay raw lambdas. ``calibration == none`` returns the network
    output unchanged.
    """
    if config.task_type == "goals_poisson" or config.calibration == "none":
        return values
    meta = artifacts.load_meta(config.artifact_dir)
    calibrator = None
    if config.calibration == "temperature_isotonic":
        calibrator = artifacts.load_calibrator(
            config.artifact_dir, required=True)
    return apply_calibration(values, meta, calibrator)


def _slice_frame(
        payload: dict[str, object],
        positions: np.ndarray) -> EvaluationFrame:
    return EvaluationFrame(
        match_ids=_payload_column(payload, "match_ids", positions),
        league_ids=_payload_column(payload, "league_ids", positions),
        season_ids=_payload_column(payload, "season_ids", positions),
        dates=_payload_column(payload, "dates", positions),
        home_goals=_payload_column(payload, "home_goals", positions),
        away_goals=_payload_column(payload, "away_goals", positions))


def _payload_column(
        payload: dict[str, object],
        name: str,
        positions: np.ndarray) -> np.ndarray:
    if name not in payload:
        raise ValueError(f"Training payload is missing {name}")
    values = np.asarray(payload[name])
    if len(values) <= int(positions.max()):
        raise ValueError(f"Training payload {name} is shorter than the batch")
    return values[positions]


def _class_matrix(
        values: np.ndarray,
        classes: int,
        label: str) -> np.ndarray:
    """Return row-normalized class probabilities."""
    # Ten sam clip co przy zapisie predykcji, żeby raport liczył ten sam wektor.
    matrix = np.asarray(values, dtype=float)
    if matrix.ndim == 1:
        matrix = matrix.reshape(1, -1)
    if matrix.ndim != 2 or matrix.shape != (matrix.shape[0], classes):
        raise ValueError(
            f"Candidate {label} must output shape (n, {classes})")
    if matrix.shape[0] == 0:
        raise ValueError(f"Candidate {label} returned no matches")
    if not np.isfinite(matrix).all():
        raise ValueError(
            f"Candidate {label} returned non-finite probabilities")
    clipped = np.clip(matrix, 0.0, None)
    totals = clipped.sum(axis=1, keepdims=True)
    if np.any(totals <= 0.0):
        raise ValueError(
            f"Candidate {label} returned no positive probability mass")
    return clipped / totals


def _over_and_expected(
        values: np.ndarray,
        max_goals: int,
        label: str) -> tuple[np.ndarray, np.ndarray]:
    rates = _lambda_matrix(values, label)
    over = np.empty(rates.shape[0], dtype=float)
    for index in range(rates.shape[0]):
        home = float(rates[index, 0])
        away = float(rates[index, 1])
        matrix = score_matrix_from_lambdas(home, away, max_goals)
        markets = derive_goal_markets(matrix, home, away)
        over[index] = float(markets["over_25"])
    expected = rates[:, 0] + rates[:, 1]
    return np.clip(over, 0.0, 1.0), expected


def _match_index(output: CandidateOutput) -> dict[int, int]:
    _check_widths(output)
    index: dict[int, int] = {}
    for position, match_id in enumerate(output.frame.match_ids.tolist()):
        number = int(match_id)
        if number in index:
            raise ValueError(
                f"Candidate {output.label} repeats match {number}")
        index[number] = position
    return index


def _check_widths(output: CandidateOutput) -> None:
    count = len(output.frame.match_ids)
    columns: list[np.ndarray] = list(output.families.values())
    if output.result_finals is not None:
        columns.append(output.result_finals)
    if output.expected_goals is not None:
        columns.append(output.expected_goals)
    if output.goal_buckets is not None:
        columns.append(output.goal_buckets)
    if output.exact_scores is not None:
        columns.append(output.exact_scores)
    columns.extend([
        output.frame.league_ids,
        output.frame.season_ids,
        output.frame.dates,
        output.frame.home_goals,
        output.frame.away_goals])
    for values in columns:
        if len(values) != count:
            raise ValueError(
                f"Candidate {output.label} fields must share one length")


def _slice_candidate(
        output: CandidateOutput,
        order: list[int],
        index: dict[int, int]) -> CandidateOutput:
    positions = np.asarray(
        [index[match_id] for match_id in order], dtype=int)
    frame = output.frame
    return CandidateOutput(
        label=output.label,
        role=output.role,
        frame=EvaluationFrame(
            match_ids=frame.match_ids[positions],
            league_ids=frame.league_ids[positions],
            season_ids=frame.season_ids[positions],
            dates=frame.dates[positions],
            home_goals=frame.home_goals[positions],
            away_goals=frame.away_goals[positions]),
        families={
            name: values[positions]
            for name, values in output.families.items()},
        result_finals=_slice_optional(output.result_finals, positions),
        expected_goals=_slice_optional(output.expected_goals, positions),
        goal_buckets=_slice_optional(output.goal_buckets, positions),
        exact_scores=_slice_optional(output.exact_scores, positions))


def _slice_optional(
        values: np.ndarray | None,
        positions: np.ndarray) -> np.ndarray | None:
    if values is None:
        return None
    return values[positions]
