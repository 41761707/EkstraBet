"""Grid search for a draw-band final on one probability matrix."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from pydantic import BaseModel
from pydantic import ConfigDict
from pydantic import Field
from pydantic import model_validator

from models.pipeline.prediction.decision_rules import DrawBandRule
from models.pipeline.prediction.decision_rules import apply_rule_to_matrix


_P_DRAW_START = 0.25
_P_DRAW_STOP = 0.40
_P_DRAW_STEP = 0.005
_GAP_START = 0.02
_GAP_STOP = 0.20
_GAP_STEP = 0.01
_DRAW_FINAL = 1
_RESULT_CODES = (0, 1, 2)
_REASON_DROP = "accuracy_drop"
_REASON_SHARE = "draw_final_share"


def _default_p_draw_grid() -> list[float]:
    return _inclusive_grid(_P_DRAW_START, _P_DRAW_STOP, _P_DRAW_STEP)


def _default_gap_grid() -> list[float]:
    return _inclusive_grid(_GAP_START, _GAP_STOP, _GAP_STEP)


def _inclusive_grid(start: float, stop: float, step: float) -> list[float]:
    count = int(round((stop - start) / step)) + 1
    values = []
    for index in range(count):
        values.append(round(start + index * step, 10))
    return values


class DrawRuleTuningConfig(BaseModel):
    """Threshold grids and the limits that keep a pair eligible."""

    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False)

    p_draw_grid: list[float] = Field(
        default_factory=_default_p_draw_grid)
    gap_grid: list[float] = Field(default_factory=_default_gap_grid)
    max_accuracy_drop: float = Field(default=0.01, ge=0.0)
    min_draw_final_share: float = Field(default=0.01, ge=0.0, le=1.0)

    @model_validator(mode="after")
    def _validate_grids(self) -> DrawRuleTuningConfig:
        _require_open_unit_grid("p_draw_grid", self.p_draw_grid)
        _require_open_unit_grid("gap_grid", self.gap_grid)
        return self


def tune_draw_rule(
        probabilities: np.ndarray,
        labels: np.ndarray,
        config: DrawRuleTuningConfig) -> dict[str, Any]:
    """Return the eligible pair with the highest class-X precision.

    Eligibility is an accuracy drop against argmax of at most
    ``max_accuracy_drop`` and a draw-final share of at least
    ``min_draw_final_share``. A tie keeps the smaller accuracy drop,
    then the larger draw share, then the earlier grid pair. When no
    pair is eligible, ``rule`` is null and ``rejected`` is that same
    order applied to the pairs that failed.
    """
    matrix, outcomes = _checked_sample(probabilities, labels)
    baseline = _accuracy(apply_rule_to_matrix(matrix, None), outcomes)
    rows = _score_grid(matrix, outcomes, config, baseline)
    eligible = [row for row in rows if _is_eligible(row, config)]
    if eligible:
        return _found(_best(eligible), baseline, len(outcomes), config)
    return _missing(_best(rows), baseline, len(outcomes), config)


def _require_open_unit_grid(name: str, values: list[float]) -> None:
    if not values:
        raise ValueError(f"{name} must not be empty")
    for value in values:
        if not math.isfinite(value) or not 0.0 < float(value) < 1.0:
            raise ValueError(
                f"{name} values must be finite and inside (0, 1)")


def _checked_sample(
        probabilities: np.ndarray,
        labels: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    matrix = np.asarray(probabilities, dtype=float)
    if matrix.ndim != 2 or matrix.shape[1] != 3 or matrix.shape[0] == 0:
        raise ValueError(
            "probabilities must have shape (n, 3) with n > 0")
    if not np.isfinite(matrix).all():
        raise ValueError("probabilities must be finite")
    return matrix, _outcome_codes(labels, matrix.shape[0])


def _outcome_codes(labels: np.ndarray, count: int) -> np.ndarray:
    raw = np.asarray(labels)
    if raw.ndim != 1 or raw.shape[0] != count:
        raise ValueError("labels must have one code per match")
    numeric = np.asarray(raw, dtype=float)
    if not np.isfinite(numeric).all():
        raise ValueError("labels must be finite")
    rounded = np.rint(numeric)
    if not np.array_equal(numeric, rounded):
        raise ValueError("labels must be integer codes 0, 1 or 2")
    codes = rounded.astype(int)
    if not np.isin(codes, _RESULT_CODES).all():
        raise ValueError("labels must be integer codes 0, 1 or 2")
    return codes


def _score_grid(
        matrix: np.ndarray,
        outcomes: np.ndarray,
        config: DrawRuleTuningConfig,
        baseline: float) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    order = 0
    for p_draw_min in config.p_draw_grid:
        for gap in config.gap_grid:
            rows.append(_score_pair(
                matrix,
                outcomes,
                float(p_draw_min),
                float(gap),
                baseline,
                order))
            order += 1
    return rows


def _score_pair(
        matrix: np.ndarray,
        outcomes: np.ndarray,
        p_draw_min: float,
        gap: float,
        baseline: float,
        order: int) -> dict[str, Any]:
    rule = DrawBandRule(
        p_draw_min=p_draw_min,
        max_home_away_gap=gap)
    finals = apply_rule_to_matrix(matrix, rule)
    draw_rows = finals == _DRAW_FINAL
    count = int(draw_rows.sum())
    precision = None
    if count:
        precision = float(np.mean(outcomes[draw_rows] == _DRAW_FINAL))
    accuracy = _accuracy(finals, outcomes)
    return {
        "p_draw_min": p_draw_min,
        "max_home_away_gap": gap,
        "accuracy": accuracy,
        "accuracy_drop": baseline - accuracy,
        "draw_precision": precision,
        "draw_final_share": count / len(outcomes),
        "draw_finals": count,
        "order": order}


def _accuracy(finals: np.ndarray, outcomes: np.ndarray) -> float:
    return float(np.mean(finals == outcomes))


def _is_eligible(row: dict[str, Any], config: DrawRuleTuningConfig) -> bool:
    return (
        float(row["accuracy_drop"]) <= config.max_accuracy_drop
        and float(row["draw_final_share"]) >= config.min_draw_final_share)


def _best(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return min(rows, key=_rank_key)


def _rank_key(row: dict[str, Any]) -> tuple[float, float, float, int]:
    precision = row["draw_precision"]
    # Brak finału X nie ma precyzji. Taki punkt przegrywa z precyzją 0.
    if precision is None:
        precision_rank = 1.0
    else:
        precision_rank = -float(precision)
    return (
        precision_rank,
        float(row["accuracy_drop"]),
        -float(row["draw_final_share"]),
        int(row["order"]))


def _found(
        row: dict[str, Any],
        baseline: float,
        matches: int,
        config: DrawRuleTuningConfig) -> dict[str, Any]:
    return {
        "rule": _rule_payload(row),
        "argmax_accuracy": baseline,
        "matches": matches,
        "limits": _limits(config),
        "selected": _metrics(row),
        "rejected": None}


def _missing(
        row: dict[str, Any],
        baseline: float,
        matches: int,
        config: DrawRuleTuningConfig) -> dict[str, Any]:
    rejected = _metrics(row)
    rejected["reasons"] = _rejection_reasons(row, config)
    return {
        "rule": None,
        "argmax_accuracy": baseline,
        "matches": matches,
        "limits": _limits(config),
        "selected": None,
        "rejected": rejected}


def _rule_payload(row: dict[str, Any]) -> dict[str, Any]:
    rule = DrawBandRule(
        p_draw_min=float(row["p_draw_min"]),
        max_home_away_gap=float(row["max_home_away_gap"]))
    return rule.model_dump()


def _limits(config: DrawRuleTuningConfig) -> dict[str, float]:
    return {
        "max_accuracy_drop": config.max_accuracy_drop,
        "min_draw_final_share": config.min_draw_final_share}


def _metrics(row: dict[str, Any]) -> dict[str, Any]:
    precision = row["draw_precision"]
    return {
        "p_draw_min": float(row["p_draw_min"]),
        "max_home_away_gap": float(row["max_home_away_gap"]),
        "accuracy": float(row["accuracy"]),
        "accuracy_drop": float(row["accuracy_drop"]),
        "draw_precision": None if precision is None else float(precision),
        "draw_final_share": float(row["draw_final_share"]),
        "draw_finals": int(row["draw_finals"])}


def _rejection_reasons(
        row: dict[str, Any],
        config: DrawRuleTuningConfig) -> list[str]:
    reasons: list[str] = []
    if float(row["accuracy_drop"]) > config.max_accuracy_drop:
        reasons.append(_REASON_DROP)
    if float(row["draw_final_share"]) < config.min_draw_final_share:
        reasons.append(_REASON_SHARE)
    if not reasons:
        raise ValueError("rejected pair has no failed limit")
    return reasons
