"""Tests for the draw-band final and its config guard."""

from __future__ import annotations

import numpy as np
import pytest
from pydantic import ValidationError

from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.prediction.decision_rules import DrawBandRule
from models.pipeline.prediction.decision_rules import apply_rule_to_matrix
from models.pipeline.prediction.decision_rules import select_result_final_key


_RULE = {
    "p_draw_min": 0.30,
    "max_home_away_gap": 0.15}


def _rule(
        p_draw_min: float = 0.30,
        max_home_away_gap: float = 0.15) -> DrawBandRule:
    return DrawBandRule(
        p_draw_min=p_draw_min,
        max_home_away_gap=max_home_away_gap)


def _values(home: float, draw: float, away: float) -> dict[str, float]:
    return {
        "result_home": home,
        "result_draw": draw,
        "result_away": away}


def _config(task_type: str, **extra: object) -> FutureEventsRunConfig:
    payload: dict[str, object] = {
        "model_name": "FOOTBALL_RESULT_V2",
        "task_type": task_type,
        "artifact_dir": "models/artifacts/unused",
        "feature_config": {},
        "feature_builder": "FutureEventsFeatureBuilder",
        "labeler": "unused",
        "trainer": "unused",
        "output_columns": ["p_home"],
        "events": {
            "result_home": 1,
            "result_draw": 2,
            "result_away": 3}}
    payload.update(extra)
    return FutureEventsRunConfig.model_validate(payload)


def test_draw_band_includes_the_minimum_draw_probability() -> None:
    values = _values(0.36, 0.30, 0.34)
    assert select_result_final_key(values, _rule()) == "result_draw"


def test_draw_band_excludes_a_draw_probability_below_the_minimum() -> None:
    values = _values(0.36, 0.299, 0.341)
    assert select_result_final_key(values, _rule()) == "result_home"


def test_draw_band_excludes_a_gap_equal_to_the_limit() -> None:
    values = _values(0.40, 0.35, 0.25)
    assert select_result_final_key(values, _rule()) == "result_home"


def test_draw_band_includes_a_gap_below_the_limit() -> None:
    values = _values(0.40, 0.34, 0.26)
    assert select_result_final_key(values, _rule()) == "result_draw"


def test_missing_rule_keeps_the_first_maximum() -> None:
    assert select_result_final_key(
        _values(0.40, 0.40, 0.20), None) == "result_home"
    assert select_result_final_key(
        _values(0.20, 0.40, 0.40), None) == "result_draw"
    assert select_result_final_key(
        _values(1.0, 1.0, 1.0), None) == "result_home"


def test_apply_rule_to_matrix_returns_home_draw_away_codes() -> None:
    matrix = np.array([
        [0.50, 0.30, 0.20],
        [0.20, 0.50, 0.30],
        [0.20, 0.30, 0.50],
        [0.40, 0.40, 0.20],
        [0.36, 0.30, 0.34],
        [0.40, 0.35, 0.25],
        [0.34, 0.34, 0.32]])
    assert apply_rule_to_matrix(matrix, None).tolist() == [
        0, 1, 2, 0, 0, 0, 0]
    assert apply_rule_to_matrix(matrix, _rule()).tolist() == [
        0, 1, 2, 0, 1, 0, 1]
    assert np.argmax(matrix, axis=1).tolist() == [
        0, 1, 2, 0, 0, 0, 0]


def test_apply_rule_to_matrix_returns_an_empty_integer_vector() -> None:
    finals = apply_rule_to_matrix(np.empty((0, 3)), _rule())
    assert finals.shape == (0,)
    assert finals.dtype.kind == "i"


def test_apply_rule_to_matrix_rejects_a_matrix_that_is_not_n_by_3() -> None:
    with pytest.raises(ValueError, match="shape"):
        apply_rule_to_matrix(np.array([0.4, 0.3, 0.3]), _rule())
    with pytest.raises(ValueError, match="shape"):
        apply_rule_to_matrix(np.ones((2, 4)), None)


def test_draw_band_thresholds_stay_inside_the_open_unit_interval() -> None:
    with pytest.raises(ValidationError, match="p_draw_min"):
        DrawBandRule(p_draw_min=0.0, max_home_away_gap=0.1)
    with pytest.raises(ValidationError, match="p_draw_min"):
        DrawBandRule(p_draw_min=1.0, max_home_away_gap=0.1)
    with pytest.raises(ValidationError, match="max_home_away_gap"):
        DrawBandRule(p_draw_min=0.3, max_home_away_gap=0.0)
    with pytest.raises(ValidationError, match="max_home_away_gap"):
        DrawBandRule(p_draw_min=0.3, max_home_away_gap=1.0)
    with pytest.raises(ValidationError, match="type"):
        DrawBandRule.model_validate({
            "type": "other",
            "p_draw_min": 0.3,
            "max_home_away_gap": 0.1})
    assert _rule().type == "draw_band"


def test_decision_rule_is_limited_to_the_result_family() -> None:
    result = _config("result", decision_rule=_RULE)
    assert result.decision_rule == _rule()
    goals = _config(
        "goals_poisson",
        derived_families=["result"],
        decision_rule=_RULE)
    assert goals.decision_rule is not None
    assert _config("btts").decision_rule is None
    with pytest.raises(ValidationError, match="decision_rule"):
        _config("btts", decision_rule=_RULE)
    with pytest.raises(ValidationError, match="decision_rule"):
        _config(
            "goals_poisson",
            derived_families=["btts"],
            events={"btts_yes": 6, "btts_no": 172},
            decision_rule=_RULE)
