"""Draw-band threshold search on a calibration window."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from pydantic import ValidationError

from models.pipeline.core.cli import build_parser
from models.pipeline.evaluation import commands as command_module
from models.pipeline.evaluation.candidates import FAMILY_OVER_25
from models.pipeline.evaluation.candidates import FAMILY_RESULT
from models.pipeline.evaluation.candidates import CandidateOutput
from models.pipeline.evaluation.candidates import EvaluationFrame
from models.pipeline.evaluation.commands import run_tune_draw_rule
from models.pipeline.evaluation.draw_rule_tuning import DrawRuleTuningConfig
from models.pipeline.evaluation.draw_rule_tuning import tune_draw_rule


_CALIBRATION_FROM = date(2026, 4, 1)
_TRAINING_DATE_TO = date(2026, 9, 1)
_FROZEN_TEST_END = date(2026, 11, 10)


def test_default_grids_match_the_stated_ranges() -> None:
    config = DrawRuleTuningConfig()
    assert config.p_draw_grid[0] == 0.25
    assert config.p_draw_grid[-1] == 0.40
    assert len(config.p_draw_grid) == 31
    assert config.gap_grid[0] == 0.02
    assert config.gap_grid[-1] == 0.20
    assert len(config.gap_grid) == 19
    assert config.max_accuracy_drop == 0.01
    assert config.min_draw_final_share == 0.01


def test_tuning_config_rejects_an_empty_or_closed_grid() -> None:
    with pytest.raises(ValidationError, match="p_draw_grid"):
        DrawRuleTuningConfig(p_draw_grid=[])
    with pytest.raises(ValidationError, match="gap_grid"):
        DrawRuleTuningConfig(gap_grid=[1.0])
    with pytest.raises(ValidationError, match="p_draw_grid"):
        DrawRuleTuningConfig(p_draw_grid=[0.0])


def test_tune_draw_rule_keeps_the_highest_precision_inside_the_limit() -> None:
    report = tune_draw_rule(
        _balanced_matrix(),
        np.array([0, 2, 1, 0]),
        _small_grid(max_accuracy_drop=0.01, min_draw_final_share=0.01))
    assert report["rule"] == {
        "type": "draw_band",
        "p_draw_min": 0.30,
        "max_home_away_gap": 0.02}
    assert report["selected"]["draw_precision"] == 1.0
    assert report["selected"]["accuracy"] == 1.0
    assert report["argmax_accuracy"] == 0.75
    assert report["rejected"] is None
    assert report["matches"] == 4


def test_default_grid_breaks_a_precision_tie_toward_the_earlier_pair() -> None:
    report = tune_draw_rule(
        _balanced_matrix(),
        np.array([0, 2, 1, 0]),
        DrawRuleTuningConfig())
    assert report["rule"]["p_draw_min"] == 0.25
    assert report["rule"]["max_home_away_gap"] == 0.02
    assert report["selected"]["draw_precision"] == 1.0


def test_tune_draw_rule_reports_the_best_rejected_pair() -> None:
    report = tune_draw_rule(
        _balanced_matrix(),
        np.array([0, 2, 0, 0]),
        _small_grid(max_accuracy_drop=0.01, min_draw_final_share=0.30))
    assert report["rule"] is None
    assert report["selected"] is None
    rejected = report["rejected"]
    assert rejected["p_draw_min"] == 0.30
    assert rejected["max_home_away_gap"] == 0.02
    assert rejected["reasons"] == ["accuracy_drop", "draw_final_share"]


def test_equal_precision_prefers_the_smaller_accuracy_drop() -> None:
    report = tune_draw_rule(
        _drop_tie_matrix(),
        np.array([0, 2, 1, 0, 0, 1, 0, 0]),
        DrawRuleTuningConfig(
            p_draw_grid=[0.30],
            gap_grid=[0.05, 0.20],
            max_accuracy_drop=0.30,
            min_draw_final_share=0.01))
    assert report["rule"]["max_home_away_gap"] == 0.05
    assert report["selected"]["draw_precision"] == pytest.approx(1.0 / 3.0)
    assert report["selected"]["accuracy_drop"] == pytest.approx(0.125)


def test_equal_precision_and_drop_prefer_the_larger_draw_share() -> None:
    report = tune_draw_rule(
        _share_tie_matrix(),
        np.array([0, 2, 1, 0, 1, 0]),
        DrawRuleTuningConfig(
            p_draw_grid=[0.30],
            gap_grid=[0.05, 0.20],
            max_accuracy_drop=0.01,
            min_draw_final_share=0.01))
    assert report["rule"]["max_home_away_gap"] == 0.20
    assert report["selected"]["draw_precision"] == 0.5
    assert report["selected"]["accuracy_drop"] == 0.0
    assert report["selected"]["draw_final_share"] == pytest.approx(4.0 / 6.0)


def test_full_tie_keeps_the_earlier_grid_pair() -> None:
    report = tune_draw_rule(
        _balanced_matrix(),
        np.array([0, 2, 1, 0]),
        DrawRuleTuningConfig(
            p_draw_grid=[0.31, 0.30],
            gap_grid=[0.02],
            max_accuracy_drop=0.01,
            min_draw_final_share=0.01))
    assert report["rule"]["p_draw_min"] == 0.31


def test_accuracy_drop_and_draw_share_limits_are_inclusive() -> None:
    probabilities = np.vstack([
        np.tile([0.70, 0.15, 0.15], (7, 1)),
        [[0.34, 0.33, 0.33]]])
    labels = np.zeros(8, dtype=int)
    kept = tune_draw_rule(
        probabilities,
        labels,
        _boundary_grid(0.125, 0.125))
    assert kept["rule"] is not None
    assert kept["selected"]["accuracy_drop"] == pytest.approx(0.125)
    assert kept["selected"]["draw_final_share"] == pytest.approx(0.125)
    dropped = tune_draw_rule(
        probabilities,
        labels,
        _boundary_grid(0.124, 0.125))
    assert dropped["rule"] is None
    assert dropped["rejected"]["reasons"] == ["accuracy_drop"]
    scarce = tune_draw_rule(
        probabilities,
        labels,
        _boundary_grid(0.125, 0.126))
    assert scarce["rejected"]["reasons"] == ["draw_final_share"]


def test_tune_draw_rule_rejects_a_bad_sample() -> None:
    config = _small_grid()
    labels = np.array([0, 1, 2])
    with pytest.raises(ValueError, match="shape"):
        tune_draw_rule(np.zeros((0, 3)), np.array([]), config)
    with pytest.raises(ValueError, match="shape"):
        tune_draw_rule(np.array([0.4, 0.3, 0.3]), labels, config)
    with pytest.raises(ValueError, match="one code"):
        tune_draw_rule(np.ones((2, 3)), labels, config)
    with pytest.raises(ValueError, match="integer codes"):
        tune_draw_rule(np.ones((3, 3)), np.array([0, 1, 3]), config)
    with pytest.raises(ValueError, match="integer codes"):
        tune_draw_rule(np.ones((3, 3)), np.array([0.0, 1.5, 2.0]), config)
    with pytest.raises(ValueError, match="finite"):
        tune_draw_rule(
            np.array([[0.4, np.nan, 0.3], [0.2, 0.2, 0.6], [0.3, 0.3, 0.4]]),
            labels,
            config)


def test_tune_draw_rule_command_reads_only_the_calibration_window(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(tmp_path / "result.json")
    original = config_path.read_text(encoding="utf-8")
    output_path = tmp_path / "nested" / "rule.json"
    seen: list[tuple[object, ...]] = []

    def _load(*args: object) -> CandidateOutput:
        seen.append(args)
        return _candidate(
            "FOOTBALL_RESULT_V3",
            _balanced_matrix(),
            [(2, 0), (0, 1), (1, 1), (1, 0)])

    def _fail(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("finished matches should not be queried here")

    monkeypatch.setattr(command_module, "load_candidate_output", _load)
    monkeypatch.setattr(
        "models.pipeline.data.match_history_repository."
        "fetch_finished_matches",
        _fail)
    monkeypatch.setattr(
        "models.pipeline.evaluation.candidates.fetch_finished_matches",
        _fail)
    report = run_tune_draw_rule(SimpleNamespace(
        config=config_path,
        output=output_path,
        tuning_config=None))
    assert seen == [(
        "FOOTBALL_RESULT_V3",
        "challenger",
        config_path,
        _CALIBRATION_FROM,
        _TRAINING_DATE_TO)]
    assert _FROZEN_TEST_END not in seen[0]
    assert report["window_from"] == "2026-04-01"
    assert report["window_to"] == "2026-09-01"
    assert report["rule"]["p_draw_min"] == 0.25
    assert report["rule"]["max_home_away_gap"] == 0.02
    assert config_path.read_text(encoding="utf-8") == original
    written = json.loads(output_path.read_text(encoding="utf-8"))
    assert written == report


def test_tune_draw_rule_command_uses_the_tuning_file(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(tmp_path / "result.json")
    tuning_path = tmp_path / "tuning.json"
    tuning_path.write_text(json.dumps({
        "p_draw_grid": [0.30, 0.40],
        "gap_grid": [0.02, 0.20]}), encoding="utf-8")
    monkeypatch.setattr(
        command_module,
        "load_candidate_output",
        lambda *_args: _candidate(
            "FOOTBALL_RESULT_V3",
            _balanced_matrix(),
            [(2, 0), (0, 1), (1, 1), (1, 0)]))
    report = run_tune_draw_rule(SimpleNamespace(
        config=config_path,
        output=tmp_path / "rule.json",
        tuning_config=tuning_path))
    assert report["rule"]["p_draw_min"] == 0.30
    assert report["rule"]["max_home_away_gap"] == 0.02
    assert report["limits"]["max_accuracy_drop"] == 0.01


def test_tune_draw_rule_command_rejects_a_config_without_result(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(
        tmp_path / "btts.json",
        model_name="FOOTBALL_BTTS_V2",
        task_type="btts")

    def _fail(*_args: object, **_kwargs: object) -> CandidateOutput:
        raise AssertionError("model should not be loaded")

    monkeypatch.setattr(command_module, "load_candidate_output", _fail)
    with pytest.raises(ValueError, match="derived family 'result'"):
        run_tune_draw_rule(SimpleNamespace(
            config=config_path,
            output=tmp_path / "rule.json",
            tuning_config=None))


def test_tune_draw_rule_command_requires_the_calibration_window(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(
        tmp_path / "result.json",
        split={"validation_from": "2025-11-01"})

    def _fail(*_args: object, **_kwargs: object) -> CandidateOutput:
        raise AssertionError("model should not be loaded")

    monkeypatch.setattr(command_module, "load_candidate_output", _fail)
    with pytest.raises(ValueError, match="calibration_from"):
        run_tune_draw_rule(SimpleNamespace(
            config=config_path,
            output=tmp_path / "rule.json",
            tuning_config=None))


def test_tune_draw_rule_command_scores_a_derived_result_family(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(
        tmp_path / "goals.json",
        model_name="FOOTBALL_GOALS_POISSON_V2",
        task_type="goals_poisson",
        output_columns=["lambda_home", "lambda_away"],
        derived_families=["result"])
    seen: list[tuple[object, ...]] = []

    def _load(*args: object) -> CandidateOutput:
        seen.append(args)
        return _candidate(
            "FOOTBALL_GOALS_POISSON_V2",
            _balanced_matrix(),
            [(2, 0), (0, 1), (1, 1), (1, 0)])

    monkeypatch.setattr(command_module, "load_candidate_output", _load)
    report = run_tune_draw_rule(SimpleNamespace(
        config=config_path,
        output=tmp_path / "rule.json",
        tuning_config=None))
    assert seen[0][4] == _TRAINING_DATE_TO
    assert report["model_name"] == "FOOTBALL_GOALS_POISSON_V2"
    assert report["rule"]["p_draw_min"] == 0.25


def test_tune_draw_rule_command_requires_result_probabilities(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(
        tmp_path / "goals.json",
        model_name="FOOTBALL_GOALS_POISSON_V2",
        task_type="goals_poisson",
        output_columns=["lambda_home", "lambda_away"],
        derived_families=["result"])
    monkeypatch.setattr(
        command_module,
        "load_candidate_output",
        lambda *_args: _over_only())
    with pytest.raises(ValueError, match="result family"):
        run_tune_draw_rule(SimpleNamespace(
            config=config_path,
            output=tmp_path / "rule.json",
            tuning_config=None))


def test_tune_draw_rule_command_rejects_a_bad_tuning_file(
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch) -> None:
    config_path = _write_training_config(tmp_path / "result.json")
    tuning_path = tmp_path / "tuning.json"
    tuning_path.write_text("{", encoding="utf-8")

    def _fail(*_args: object, **_kwargs: object) -> CandidateOutput:
        raise AssertionError("model should not be loaded")

    monkeypatch.setattr(command_module, "load_candidate_output", _fail)
    with pytest.raises(ValueError, match="Invalid tuning config JSON"):
        run_tune_draw_rule(SimpleNamespace(
            config=config_path,
            output=tmp_path / "rule.json",
            tuning_config=tuning_path))
    tuning_path.write_text(json.dumps(["p_draw_grid"]), encoding="utf-8")
    with pytest.raises(ValueError, match="JSON object"):
        run_tune_draw_rule(SimpleNamespace(
            config=config_path,
            output=tmp_path / "rule.json",
            tuning_config=tuning_path))
    tuning_path.write_text(json.dumps({
        "p_draw_grid": []}), encoding="utf-8")
    with pytest.raises(ValueError, match="p_draw_grid"):
        run_tune_draw_rule(SimpleNamespace(
            config=config_path,
            output=tmp_path / "rule.json",
            tuning_config=tuning_path))


def test_parser_tune_draw_rule_requires_config_and_output() -> None:
    args = build_parser().parse_args([
        "tune-draw-rule",
        "--config",
        "models/configs/training/football_result_v3.json",
        "--output",
        "rule.json",
        "--tuning-config",
        "tuning.json"])
    assert args.command == "tune-draw-rule"
    assert args.config == Path(
        "models/configs/training/football_result_v3.json")
    assert args.output == Path("rule.json")
    assert args.tuning_config == Path("tuning.json")
    omitted = build_parser().parse_args([
        "tune-draw-rule",
        "--config",
        "config.json",
        "--output",
        "rule.json"])
    assert omitted.tuning_config is None
    with pytest.raises(SystemExit):
        build_parser().parse_args([
            "tune-draw-rule",
            "--config",
            "config.json"])


def _small_grid(**overrides: float) -> DrawRuleTuningConfig:
    payload: dict[str, object] = {
        "p_draw_grid": [0.30, 0.40],
        "gap_grid": [0.02, 0.20],
        "max_accuracy_drop": 0.01,
        "min_draw_final_share": 0.01}
    payload.update(overrides)
    return DrawRuleTuningConfig.model_validate(payload)


def _boundary_grid(
        max_accuracy_drop: float,
        min_draw_final_share: float) -> DrawRuleTuningConfig:
    return DrawRuleTuningConfig(
        p_draw_grid=[0.30],
        gap_grid=[0.05],
        max_accuracy_drop=max_accuracy_drop,
        min_draw_final_share=min_draw_final_share)


def _balanced_matrix() -> np.ndarray:
    return np.array([
        [0.70, 0.15, 0.15],
        [0.15, 0.15, 0.70],
        [0.34, 0.33, 0.33],
        [0.40, 0.35, 0.25]])


def _drop_tie_matrix() -> np.ndarray:
    return np.array([
        [0.80, 0.10, 0.10],
        [0.10, 0.10, 0.80],
        [0.34, 0.33, 0.33],
        [0.34, 0.33, 0.33],
        [0.34, 0.33, 0.33],
        [0.40, 0.33, 0.27],
        [0.40, 0.33, 0.27],
        [0.40, 0.33, 0.27]])


def _share_tie_matrix() -> np.ndarray:
    return np.array([
        [0.80, 0.10, 0.10],
        [0.10, 0.10, 0.80],
        [0.34, 0.33, 0.33],
        [0.34, 0.33, 0.33],
        [0.40, 0.33, 0.27],
        [0.40, 0.33, 0.27]])


def _write_training_config(path: Path, **overrides: object) -> Path:
    payload: dict[str, object] = {
        "model_name": "FOOTBALL_RESULT_V3",
        "sport_id": 1,
        "task_type": "result",
        "artifact_dir": "models/artifacts/unused",
        "feature_builder": "FutureEventsFeatureBuilder",
        "labeler": "FootballResultLabeler",
        "trainer": "LstmTrainer",
        "output_columns": ["p_home", "p_draw", "p_away"],
        "feature_config": {},
        "events": {
            "result_home": 1,
            "result_draw": 2,
            "result_away": 3},
        "date_to": "2026-09-01",
        "split": {
            "validation_from": "2025-11-01",
            "calibration_from": "2026-04-01"}}
    payload.update(overrides)
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _candidate(
        label: str,
        probabilities: np.ndarray,
        goals: list[tuple[int, int]]) -> CandidateOutput:
    count = len(goals)
    return CandidateOutput(
        label=label,
        role="challenger",
        frame=EvaluationFrame(
            match_ids=np.arange(count),
            league_ids=np.ones(count, dtype=int),
            season_ids=np.ones(count, dtype=int),
            dates=np.arange(count),
            home_goals=np.asarray([item[0] for item in goals]),
            away_goals=np.asarray([item[1] for item in goals])),
        families={FAMILY_RESULT: probabilities},
        result_finals=np.argmax(probabilities, axis=1).astype(int),
        expected_goals=None)


def _over_only() -> CandidateOutput:
    return CandidateOutput(
        label="FOOTBALL_GOALS_POISSON_V2",
        role="challenger",
        frame=EvaluationFrame(
            match_ids=np.array([1]),
            league_ids=np.array([1]),
            season_ids=np.array([1]),
            dates=np.array([0]),
            home_goals=np.array([1]),
            away_goals=np.array([1])),
        families={FAMILY_OVER_25: np.array([0.5])},
        result_finals=None,
        expected_goals=np.array([2.0]))
