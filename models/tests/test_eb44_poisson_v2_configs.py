"""Loading checks for the Poisson V2 configs, registry and gate spec."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import load_model_config


REPO_ROOT = Path(__file__).resolve().parents[2]
_OFFLINE_FROM = date(2025, 11, 1)
_OFFLINE_CALIBRATION = date(2026, 4, 1)
_OFFLINE_TO = date(2026, 9, 1)
_REFIT_CALIBRATION = date(2026, 9, 1)
_REFIT_DATE = date(2026, 11, 27)
_REFIT_EPOCHS = 1

_OFFLINE = "models/configs/training/football_goals_poisson_v2.json"
_REFIT = "models/configs/training/football_goals_poisson_v2_refit.json"
_PREDICTION = "models/configs/prediction/football_goals_poisson_v2.json"
_CONFIGS = [_OFFLINE, _REFIT, _PREDICTION]
_DERIVED_EVENTS = {
    "result_home": 1,
    "result_draw": 2,
    "result_away": 3,
    "btts_yes": 6,
    "btts_no": 172}


def _load(relative: str) -> FutureEventsRunConfig:
    """Load one repo config and require a future-events model."""
    loaded = load_model_config(REPO_ROOT / relative)
    if not isinstance(loaded, FutureEventsRunConfig):
        raise AssertionError(
            f"{relative} is not a future-events config")
    return loaded


def test_poisson_v2_configs_load() -> None:
    for relative in _CONFIGS:
        config = _load(relative)
        assert config.model_name == "FOOTBALL_GOALS_POISSON_V2"
        assert config.output_columns == ["lambda_home", "lambda_away"]
        assert config.artifact_dir


def test_poisson_v2_uses_v3_inputs_and_derived_markets() -> None:
    source = _load("models/configs/training/football_result_v3.json")
    goals_v1 = _load(
        "models/configs/training/football_goals_poisson_v1.json")
    expected_events = dict(goals_v1.events)
    expected_events.update(_DERIVED_EVENTS)
    for relative in _CONFIGS:
        config = _load(relative)
        assert config.model_version == "2.0.0"
        assert config.task_type == "goals_poisson"
        assert config.trainer == "PoissonTrainer"
        assert config.labeler == "FootballGoalsPoissonLabeler"
        assert config.sequence_feature_columns == (
            source.sequence_feature_columns)
        assert config.static_feature_columns == (
            source.static_feature_columns)
        assert config.events == expected_events
        assert config.goal_anchor is True
        assert config.max_log_deviation == 1.5
        assert config.score_model == "dixon_coles"
        assert config.derived_families == ["result", "btts"]
        assert config.decision_rule is None
        assert config.normalize_sequences is True
        assert config.league_embedding_dim == 4
        assert config.recency_half_life_days == 730
        assert config.calibration == "none"
        assert config.context_params is not None
        assert config.context_params.league_shrink_matches == 60.0


def test_offline_poisson_v2_uses_the_control_window() -> None:
    config = _load(_OFFLINE)
    assert config.date_to == _OFFLINE_TO
    assert config.split is not None
    assert config.split.validation_from == _OFFLINE_FROM
    assert config.split.calibration_from == _OFFLINE_CALIBRATION
    assert config.fixed_epochs is None
    assert config.artifact_dir.parts[-2:] == (
        "eb44", "football_goals_poisson_v2")


def test_refit_and_prediction_share_the_release_artifact() -> None:
    trained = _load(_REFIT)
    predicted = _load(_PREDICTION)
    assert trained.model_name == predicted.model_name
    assert trained.artifact_dir == predicted.artifact_dir
    assert trained.artifact_dir.parts[-2:] == (
        "release", "football_goals_poisson_v2")
    assert predicted.training_config is None
    for config in (trained, predicted):
        assert config.split is not None
        assert config.split.validation_from is None
        assert config.split.calibration_from == _REFIT_CALIBRATION
        assert config.date_to == _REFIT_DATE
        assert config.fixed_epochs == _REFIT_EPOCHS


def test_registry_points_poisson_v2_at_the_prediction_config() -> None:
    path = (
        REPO_ROOT
        / "models"
        / "configs"
        / "prediction"
        / "football_model_registry.json")
    raw = json.loads(path.read_text(encoding="utf-8"))
    assert raw["models"]["FOOTBALL_GOALS_POISSON_V2"] == _PREDICTION
    assert "FOOTBALL_GOALS_POISSON_V1" in raw["models"]


def test_gate_spec_writes_the_tuned_draw_rules() -> None:
    path = (
        REPO_ROOT
        / "models"
        / "configs"
        / "evaluation"
        / "eb44_offline_gate.json")
    raw = json.loads(path.read_text(encoding="utf-8"))
    by_label = {row["label"]: row for row in raw["candidates"]}
    row = by_label["goals_v2"]
    assert row["role"] == "challenger"
    assert row["families"] == ["result", "btts", "over_25"]
    assert row["config"] == _OFFLINE
    assert row["decision_rule"] == {
        "type": "draw_band",
        "p_draw_min": 0.285,
        "max_home_away_gap": 0.02}
    assert by_label["result_v3"]["decision_rule"] == {
        "type": "draw_band",
        "p_draw_min": 0.315,
        "max_home_away_gap": 0.05}
