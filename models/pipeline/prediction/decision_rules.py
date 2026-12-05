"""Draw-band rule for choosing a 1X2 final."""

from __future__ import annotations

from typing import Literal

import numpy as np
from pydantic import BaseModel, Field


# Kolumny macierzy 1X2 i kody finału są w tej samej kolejności.
_RESULT_KEYS = ("result_home", "result_draw", "result_away")


class DrawBandRule(BaseModel):
    """Pick a draw final in balanced matches with a high draw share."""

    type: Literal["draw_band"] = "draw_band"
    p_draw_min: float = Field(gt=0.0, lt=1.0)
    max_home_away_gap: float = Field(gt=0.0, lt=1.0)


def select_result_final_key(
        values: dict[str, float],
        rule: DrawBandRule | None) -> str:
    """Return ``result_draw`` inside the band, otherwise the first maximum."""
    if rule is not None and _inside_draw_band(values, rule):
        return "result_draw"
    # Ta sama kolejność co _highest_key: pierwszy klucz przy remisie wartości.
    return max(values.items(), key=lambda item: item[1])[0]


def apply_rule_to_matrix(
        probabilities: np.ndarray,
        rule: DrawBandRule | None) -> np.ndarray:
    """Return finals 0, 1 and 2 for an ``n`` by 3 probability matrix.

    Columns are home, draw and away. Code 1 is the draw final.
    """
    matrix = _result_matrix(probabilities)
    finals = np.empty(matrix.shape[0], dtype=int)
    for index, row in enumerate(matrix):
        key = select_result_final_key(_row_values(row), rule)
        finals[index] = _RESULT_KEYS.index(key)
    return finals


def _inside_draw_band(
        values: dict[str, float],
        rule: DrawBandRule) -> bool:
    gap = abs(values["result_home"] - values["result_away"])
    return (
        values["result_draw"] >= rule.p_draw_min
        and gap < rule.max_home_away_gap)


def _result_matrix(probabilities: np.ndarray) -> np.ndarray:
    matrix = np.asarray(probabilities, dtype=float)
    if matrix.ndim != 2 or matrix.shape[1] != 3:
        raise ValueError("result probabilities must have shape (n, 3)")
    return matrix


def _row_values(row: np.ndarray) -> dict[str, float]:
    return {
        "result_home": float(row[0]),
        "result_draw": float(row[1]),
        "result_away": float(row[2])}
