"""League-anchored Poisson head."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from models.pipeline.core.artifacts import load_keras_model_artifact
from models.pipeline.core.artifacts import save_keras_model_artifact
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import SequenceBatch
from models.pipeline.training.lstm_trainer import _scale_holdout
from models.pipeline.training.lstm_trainer import _scale_static
from models.pipeline.training.lstm_trainer import chronological_split
from models.pipeline.training.poisson_trainer import build_poisson_model


def _config(**overrides: object) -> FutureEventsRunConfig:
    payload: dict[str, object] = {
        "model_name": "test",
        "task_type": "goals_poisson",
        "artifact_dir": ".",
        "feature_config": {},
        "feature_builder": "FutureEventsFeatureBuilder",
        "labeler": "FootballGoalsPoissonLabeler",
        "output_columns": ["lambda_home", "lambda_away"],
        "goal_anchor": True,
        "context_params": {}
    }
    payload.update(overrides)
    return FutureEventsRunConfig.model_validate(payload)


def _zero_deviation(model: object) -> None:
    layer = model.get_layer("deviation_raw")
    layer.set_weights([
        np.zeros_like(weight) for weight in layer.get_weights()])


def _input_names(model: object) -> list[str]:
    names: list[str] = []
    for tensor in model.inputs:
        raw = str(getattr(tensor, "name", ""))
        names.append(raw.split(":")[0])
    return names


def _feeds(rows: int, log_anchor: np.ndarray) -> list[np.ndarray]:
    home = np.zeros((rows, 2, 1), dtype=np.float32)
    away = np.ones((rows, 2, 1), dtype=np.float32)
    static = np.zeros((rows, 1), dtype=np.float32)
    return [home, away, static, log_anchor]


def test_zero_deviation_returns_the_league_anchor() -> None:
    pytest.importorskip("tensorflow")
    config = _config()
    model = build_poisson_model((2, 1), 1, config)
    assert _input_names(model) == [
        "home_sequence",
        "away_sequence",
        "static_features",
        "log_anchor"]
    _zero_deviation(model)
    log_anchor = np.log(np.array(
        [[1.4, 1.1], [2.5, 0.8]], dtype=np.float32))
    rates = np.asarray(model.predict(
        _feeds(2, log_anchor), verbose=0))
    np.testing.assert_allclose(
        rates, np.exp(log_anchor), rtol=1e-5, atol=1e-5)
    layer = model.get_layer("deviation_raw")
    kernel, bias = layer.get_weights()
    layer.set_weights([
        np.zeros_like(kernel),
        np.full_like(bias, 20.0)])
    saturated = np.asarray(model.predict(
        _feeds(2, log_anchor), verbose=0))
    expected = np.exp(log_anchor + config.max_log_deviation)
    np.testing.assert_allclose(
        saturated, expected, rtol=1e-5, atol=1e-5)


def test_anchor_model_with_league_embedding_has_five_inputs() -> None:
    pytest.importorskip("tensorflow")
    model = build_poisson_model(
        (2, 1),
        1,
        _config(league_embedding_dim=4),
        None,
        3)
    assert _input_names(model) == [
        "home_sequence",
        "away_sequence",
        "static_features",
        "league_index",
        "log_anchor"]


def test_anchor_model_loads_without_custom_objects(
        tmp_path: Path) -> None:
    pytest.importorskip("tensorflow")
    model = build_poisson_model((2, 1), 1, _config())
    _zero_deviation(model)
    save_keras_model_artifact(tmp_path, model)
    loaded = load_keras_model_artifact(tmp_path)
    log_anchor = np.log(np.array([[1.7, 0.9]], dtype=np.float32))
    feeds = _feeds(1, log_anchor)
    before = np.asarray(model.predict(feeds, verbose=0))
    after = np.asarray(loaded.predict(feeds, verbose=0))
    np.testing.assert_allclose(before, after, rtol=1e-5, atol=1e-5)
    np.testing.assert_allclose(
        after, np.exp(log_anchor), rtol=1e-5, atol=1e-5)


def test_split_and_scaling_keep_log_anchor() -> None:
    home = np.zeros((4, 2, 1), dtype=np.float32)
    away = np.ones((4, 2, 1), dtype=np.float32)
    static = np.arange(8, dtype=np.float64).reshape(4, 2)
    anchor = np.array([
        [0.1, 0.2],
        [0.3, 0.4],
        [0.5, 0.6],
        [0.7, 0.8]])
    batch = SequenceBatch(home, away, static, None, anchor)
    dates = np.array([
        "2026-01-01",
        "2026-01-02",
        "2026-01-03",
        "2026-01-04"], dtype="datetime64[ns]")
    labels = np.zeros(4)
    train, validation, _, _ = chronological_split(
        batch, labels, dates, 0.5)
    assert train.log_anchor is not None
    assert validation.log_anchor is not None
    np.testing.assert_allclose(train.log_anchor, anchor[:2])
    np.testing.assert_allclose(validation.log_anchor, anchor[2:])
    scaled_train, scaled_val, _scaler = _scale_static(
        train, validation)
    np.testing.assert_allclose(
        scaled_train.log_anchor, train.log_anchor)
    assert scaled_val.log_anchor is not None
    np.testing.assert_allclose(
        scaled_val.log_anchor, validation.log_anchor)
    assert not np.allclose(scaled_train.X_static, train.X_static)
    held, missing, _held_scaler = _scale_holdout(batch, None)
    assert missing is None
    np.testing.assert_allclose(held.log_anchor, anchor)
