"""League-anchored Poisson head."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from models.pipeline.core.artifacts import load_keras_model_artifact
from models.pipeline.core.artifacts import save_keras_model_artifact
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import SequenceBatch
from models.pipeline.prediction.dixon_coles import fit_rho
from models.pipeline.training import lstm_trainer
from models.pipeline.training import poisson_trainer
from models.pipeline.training.lstm_trainer import _scale_holdout
from models.pipeline.training.lstm_trainer import _scale_static
from models.pipeline.training.lstm_trainer import chronological_split
from models.pipeline.training.poisson_trainer import PoissonTrainer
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


_RATES = np.array([1.2, 0.8])


class _History:
    def __init__(self) -> None:
        self.history = {"val_loss": [0.4]}


class _Keras:
    class callbacks:
        class EarlyStopping:
            def __init__(self, **kwargs: object) -> None:
                del kwargs


class _FixedRates:
    def __init__(self, row: np.ndarray) -> None:
        self.row = np.asarray(row, dtype=float)
        self.history = _History()

    def fit(
            self,
            inputs: object,
            labels: object,
            **kwargs: object) -> _History:
        del inputs, labels, kwargs
        return self.history

    def predict(
            self,
            inputs: list[np.ndarray],
            verbose: int = 0) -> np.ndarray:
        del verbose
        count = len(inputs[0])
        return np.repeat(self.row.reshape(1, -1), count, axis=0)

    def save(self, path: object) -> None:
        Path(path).write_text("ok", encoding="utf-8")


def _read_json(path: Path) -> dict[str, object]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(payload, dict)
    return payload


def _windows() -> tuple[SequenceBatch, np.ndarray, np.ndarray]:
    count = 8
    batch = SequenceBatch(
        X_home=np.zeros((count, 2, 1), dtype=np.float32),
        X_away=np.ones((count, 2, 1), dtype=np.float32),
        X_static=np.arange(count, dtype=np.float32).reshape(count, 1))
    dates = np.array([
        "2026-01-01", "2026-01-02", "2026-01-03", "2026-01-04",
        "2026-02-01", "2026-02-02",
        "2026-03-01", "2026-03-02"
    ], dtype="datetime64[ns]")
    labels = np.zeros((count, 2), dtype=np.float32)
    labels[6] = (1.0, 0.0)
    labels[7] = (0.0, 1.0)
    return batch, labels, dates


def _dixon_config(
        artifact_dir: Path,
        **overrides: object) -> FutureEventsRunConfig:
    payload: dict[str, object] = {
        "model_name": "test",
        "task_type": "goals_poisson",
        "artifact_dir": str(artifact_dir),
        "feature_config": {},
        "feature_builder": "FutureEventsFeatureBuilder",
        "labeler": "FootballGoalsPoissonLabeler",
        "output_columns": ["lambda_home", "lambda_away"],
        "score_model": "dixon_coles",
        "date_to": "2026-04-01",
        "epochs": 1,
        "split": {
            "validation_from": "2026-02-01",
            "calibration_from": "2026-03-01"
        }
    }
    payload.update(overrides)
    return FutureEventsRunConfig.model_validate(payload)


def _patch_trainer(
        monkeypatch: pytest.MonkeyPatch,
        payload: tuple[SequenceBatch, np.ndarray, np.ndarray],
        model: _FixedRates) -> None:
    monkeypatch.setattr(lstm_trainer, "_keras", lambda: _Keras)
    monkeypatch.setattr(
        poisson_trainer,
        "_prepare_training_data",
        lambda config: payload)
    monkeypatch.setattr(
        poisson_trainer,
        "build_poisson_model",
        lambda *args, **kwargs: model)


def _calibration_rho() -> float:
    return fit_rho(
        np.full(2, _RATES[0]),
        np.full(2, _RATES[1]),
        np.array([1.0, 0.0]),
        np.array([0.0, 1.0]))


def test_dixon_coles_requires_poisson_and_a_calibration_window() -> None:
    with pytest.raises(ValidationError, match="goals_poisson"):
        FutureEventsRunConfig.model_validate({
            "model_name": "test",
            "task_type": "result",
            "artifact_dir": ".",
            "feature_config": {},
            "feature_builder": "FutureEventsFeatureBuilder",
            "labeler": "football_result",
            "output_columns": ["p_home", "p_draw", "p_away"],
            "score_model": "dixon_coles",
            "date_to": "2026-04-01",
            "split": {
                "validation_from": "2026-02-01",
                "calibration_from": "2026-03-01"
            }
        })
    with pytest.raises(ValidationError, match="calibration_from"):
        FutureEventsRunConfig.model_validate({
            "model_name": "test",
            "task_type": "goals_poisson",
            "artifact_dir": ".",
            "feature_config": {},
            "feature_builder": "FutureEventsFeatureBuilder",
            "labeler": "FootballGoalsPoissonLabeler",
            "output_columns": ["lambda_home", "lambda_away"],
            "score_model": "dixon_coles"
        })
    with pytest.raises(ValidationError, match="calibration_from"):
        FutureEventsRunConfig.model_validate({
            "model_name": "test",
            "task_type": "goals_poisson",
            "artifact_dir": ".",
            "feature_config": {},
            "feature_builder": "FutureEventsFeatureBuilder",
            "labeler": "FootballGoalsPoissonLabeler",
            "output_columns": ["lambda_home", "lambda_away"],
            "score_model": "dixon_coles",
            "date_to": "2026-04-01",
            "split": {"validation_from": "2026-02-01"}
        })
    accepted = _dixon_config(Path("."), goal_anchor=True, context_params={})
    assert accepted.score_model == "dixon_coles"
    assert accepted.goal_anchor is True
    assert _config().score_model == "independent"


def test_trainer_writes_grid_rho_from_the_calibration_window(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_trainer(monkeypatch, _windows(), _FixedRates(_RATES))
    report = PoissonTrainer().train(_dixon_config(tmp_path))
    expected = _calibration_rho()
    validation_rho = fit_rho(
        np.full(2, _RATES[0]),
        np.full(2, _RATES[1]),
        np.zeros(2),
        np.zeros(2))
    assert expected != pytest.approx(validation_rho)
    grid = np.arange(-0.25, 0.1001, 0.005)
    meta = _read_json(tmp_path / "meta.json")
    assert isinstance(meta["dixon_coles_rho"], float)
    assert meta["dixon_coles_rho"] == pytest.approx(expected)
    assert np.any(np.isclose(grid, expected))
    metrics = _read_json(tmp_path / "metrics.json")
    assert report.n_train == 4
    assert report.n_test == 2
    assert report.metrics["calibration_predicted_goals_mean"] == (
        pytest.approx(2.0))
    assert metrics["calibration_predicted_goals_mean"] == pytest.approx(2.0)
    assert metrics["calibration_actual_goals_mean"] == pytest.approx(1.0)
    assert metrics["validation_predicted_goals_mean"] == pytest.approx(2.0)
    assert metrics["validation_actual_goals_mean"] == pytest.approx(0.0)
    assert "poisson_nll" in metrics


def test_dixon_coles_refit_skips_validation_goal_means(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_trainer(monkeypatch, _windows(), _FixedRates(_RATES))
    report = PoissonTrainer().train(_dixon_config(
        tmp_path,
        fixed_epochs=2,
        split={"calibration_from": "2026-03-01"}))
    assert report.n_train == 6
    assert report.n_test == 0
    meta = _read_json(tmp_path / "meta.json")
    assert meta["dixon_coles_rho"] == pytest.approx(_calibration_rho())
    metrics = _read_json(tmp_path / "metrics.json")
    assert metrics["calibration_predicted_goals_mean"] == pytest.approx(2.0)
    assert metrics["calibration_actual_goals_mean"] == pytest.approx(1.0)
    assert "validation_predicted_goals_mean" not in metrics
    assert "validation_actual_goals_mean" not in metrics


def test_independent_poisson_omits_dixon_coles_rho(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_trainer(monkeypatch, _windows(), _FixedRates(_RATES))
    PoissonTrainer().train(_dixon_config(
        tmp_path,
        score_model="independent"))
    meta = _read_json(tmp_path / "meta.json")
    metrics = _read_json(tmp_path / "metrics.json")
    assert "dixon_coles_rho" not in meta
    assert "calibration_predicted_goals_mean" not in metrics
    assert "validation_predicted_goals_mean" not in metrics
    assert "poisson_nll" in metrics


def test_dixon_coles_rejects_rates_that_are_not_a_pair(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    _patch_trainer(
        monkeypatch, _windows(), _FixedRates(np.array([1.0, 1.0, 1.0])))
    with pytest.raises(ValueError, match="two lambdas"):
        PoissonTrainer().train(_dixon_config(
            tmp_path,
            fixed_epochs=1,
            split={"calibration_from": "2026-03-01"}))


def test_dixon_coles_fit_rejects_a_missing_calibration_window() -> None:
    with pytest.raises(ValueError, match="calibration window"):
        poisson_trainer._fit_dixon_coles_rho(
            _FixedRates(_RATES),
            _dixon_config(Path(".")),
            None,
            None,
            object(),
            None)
