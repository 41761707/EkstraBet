"""Tests for optional single-family future-event prediction."""

from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pytest
import tqdm as tqdm_module
import tqdm.std as tqdm_std
from pydantic import ValidationError

from models.pipeline.core.cli import build_parser
from models.pipeline.core.cli import _future_predictor
from models.pipeline.core.config import BttsPrediction
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.config import MatchupInput
from models.pipeline.core.config import ResultPrediction
from models.pipeline.core.config import SequenceBatch
from models.pipeline.persistence.prediction_writer import (
    map_predictions_to_rows)
from models.pipeline.prediction.decision_rules import DrawBandRule
from models.pipeline.prediction.dixon_coles import apply_dixon_coles
from models.pipeline.prediction.future_events_predictor import (
    FutureEventsPredictor,
    LoadedFutureModels,
    load_future_models)
from models.pipeline.prediction.score_matrix import btts_probability
from models.pipeline.prediction.score_matrix import derive_goal_markets
from models.pipeline.prediction.score_matrix import fold_score_matrix
from models.pipeline.prediction.score_matrix import full_score_matrix
from models.pipeline.prediction.score_matrix import goal_markets_from_matrix
from models.pipeline.prediction.score_matrix import result_probabilities
from models.pipeline.prediction.score_matrix import score_matrix_from_lambdas
from models.pipeline.prediction.score_matrix import top_exact_scores


def _matchup() -> MatchupInput:
    return MatchupInput(
        home_team_id=10,
        away_team_id=945,
        league_id=1,
        season_id=1,
        as_of_date=date(2026, 7, 24),
        match_id=None)


def _btts_config() -> FutureEventsRunConfig:
    return FutureEventsRunConfig(
        model_name="FOOTBALL_BTTS_V2",
        task_type="btts",
        model_version="2.0.0",
        artifact_dir="models/artifacts/dev/football_btts_v2",
        feature_config={},
        feature_builder="FutureEventsFeatureBuilder",
        labeler="FootballBttsLabeler",
        trainer="LstmTrainer",
        output_columns=["p_yes", "p_no"],
        window_size=8,
        events={"btts_yes": 6, "btts_no": 172})


def _batch() -> SequenceBatch:
    return SequenceBatch(
        X_home=np.zeros((1, 2, 3), dtype=float),
        X_away=np.zeros((1, 2, 3), dtype=float),
        X_static=np.zeros((1, 4), dtype=float))


def test_predict_pair_returns_only_btts_when_other_configs_missing() -> None:
    model = MagicMock()
    model.predict.return_value = np.asarray([[0.4, 0.6]], dtype=float)
    predictor = FutureEventsPredictor(
        btts_config=_btts_config(),
        models=LoadedFutureModels(btts_model=model),
        feature_provider=lambda _matchup, _config: _batch())

    payload = predictor.predict_pair(_matchup())

    assert set(payload) == {"btts"}
    assert isinstance(payload["btts"], BttsPrediction)
    assert payload["btts"].p_yes == pytest.approx(0.6)
    assert payload["btts"].p_no == pytest.approx(0.4)
    model.predict.assert_called_once()


def test_predictor_requires_at_least_one_config() -> None:
    with pytest.raises(ValueError, match="At least one"):
        FutureEventsPredictor()


def test_mapping_supports_btts_only_payload() -> None:
    rows = map_predictions_to_rows(
        100,
        {"btts": BttsPrediction(0.7, 0.3)},
        {"btts": 11},
        {"btts_yes": 6, "btts_no": 172},
        select_finals=True)

    assert len(rows) == 2
    finals = {row.event_id for row in rows if row.is_final}
    assert finals == {6}


def test_cli_accepts_btts_config_without_result_or_goals() -> None:
    parser = build_parser()
    args = parser.parse_args([
        "predict-pair",
        "--btts_config",
        "models/configs/training/football_btts_v2.json",
        "--home",
        "10",
        "--away",
        "945",
        "--as-of",
        "2026-07-24"
    ])

    assert args.btts_config is not None
    assert args.result_config is None
    assert args.goals_config is None


def test_future_predictor_rejects_empty_config_set() -> None:
    args = SimpleNamespace(
        result_config=None,
        btts_config=None,
        goals_config=None)
    with pytest.raises(ValueError, match="At least one"):
        _future_predictor(args)


def test_run_predict_batch_skips_insufficient_history_and_continues(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    good = MatchupInput(
        home_team_id=10,
        away_team_id=20,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=101)
    bad = MatchupInput(
        home_team_id=30,
        away_team_id=40,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=102)
    predictor = MagicMock()
    predictor.predict_pair.side_effect = [
        ValueError("Insufficient match history for team id(s): 30"),
        {"btts": BttsPrediction(0.55, 0.45)}
    ]
    monkeypatch.setattr(
        cli_module,
        "_load_batch_matchups",
        lambda _args: [bad.model_dump(), good.model_dump()])
    monkeypatch.setattr(
        cli_module, "_future_predictor", lambda _args: predictor)
    monkeypatch.setattr(
        cli_module,
        "_build_predict_history_context",
        lambda _predictor, _matchups: None)

    payload = cli_module.run_predict_batch(SimpleNamespace(
        write_db=False,
        select_finals=False))

    assert payload["processed"] == 2
    assert payload["predicted"] == 1
    assert payload["skipped"] == 1
    assert payload["results"][0]["skipped"] is True
    assert "30" in payload["results"][0]["error"]
    assert payload["results"][1]["skipped"] is False
    assert payload["results"][1]["predictions"]["btts"]["p_yes"] == pytest.approx(
        0.55)


@pytest.mark.parametrize("is_tty", [False, True])
def test_predict_batch_main_keeps_json_stdout_contract(
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
        is_tty: bool) -> None:
    from models.pipeline.core import cli as cli_module

    good = MatchupInput(
        home_team_id=10,
        away_team_id=20,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=101)
    bad = MatchupInput(
        home_team_id=30,
        away_team_id=40,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=102)
    predictor = MagicMock()
    predictor.predict_pair.side_effect = [
        ValueError("Insufficient match history for team id(s): 30"),
        {"btts": BttsPrediction(0.55, 0.45)}]
    monkeypatch.setattr(
        cli_module.sys.stderr, "isatty", lambda: is_tty)
    monkeypatch.setattr(
        cli_module,
        "_load_batch_matchups",
        lambda _args: [bad.model_dump(), good.model_dump()])
    monkeypatch.setattr(
        cli_module, "_future_predictor", lambda _args: predictor)
    monkeypatch.setattr(
        cli_module,
        "_build_predict_history_context",
        lambda _predictor, _matchups: None)

    code = cli_module.main([
        "predict-batch",
        "--btts-config",
        "models/configs/training/football_btts_v2.json"])
    captured = capsys.readouterr()
    payload = json.loads(captured.out)

    assert code == 0
    assert payload["ok"] is True
    result = payload["result"]
    assert result["processed"] == 2
    assert result["predicted"] == 1
    assert result["skipped"] == 1
    assert result["results"][0]["skipped"] is True
    assert result["results"][1]["skipped"] is False
    assert result["results"][1]["predictions"]["btts"]["p_yes"] == pytest.approx(
        0.55)


def test_predict_batch_skip_logs_use_tqdm_write(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    written: list[str] = []

    def spy(s, file=None, end="\n", nolock=False):
        del file, end, nolock
        written.append(str(s))

    monkeypatch.setattr(tqdm_std.tqdm, "write", staticmethod(spy))
    monkeypatch.setattr(
        cli_module.sys.stderr, "isatty", lambda: True)
    matchup = MatchupInput(
        home_team_id=30,
        away_team_id=40,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=102)
    predictor = MagicMock()
    predictor.predict_pair.side_effect = [
        ValueError("Insufficient match history for team id(s): 30")]
    monkeypatch.setattr(
        cli_module,
        "_load_batch_matchups",
        lambda _args: [matchup.model_dump()])
    monkeypatch.setattr(
        cli_module, "_future_predictor", lambda _args: predictor)
    monkeypatch.setattr(
        cli_module,
        "_build_predict_history_context",
        lambda _predictor, _matchups: None)
    cli_module._configure_logging(False)

    cli_module.run_predict_batch(SimpleNamespace(
        write_db=False,
        select_finals=False))

    assert any("Skipping match_id=102" in message for message in written)


def test_predict_batch_progress_bar_disabled_without_tty(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    recorded: dict[str, object] = {}

    def fake_tqdm(iterable, **kwargs):
        recorded.update(kwargs)
        return iterable

    monkeypatch.setattr(tqdm_module, "tqdm", fake_tqdm)
    monkeypatch.setattr(
        cli_module.sys.stderr, "isatty", lambda: False)
    matchups = [MatchupInput(
        home_team_id=10,
        away_team_id=20,
        league_id=19,
        as_of_date=date(2026, 7, 24))]
    assert list(cli_module._predict_batch_progress(matchups)) == matchups
    assert recorded["disable"] is True
    assert recorded["file"] is cli_module.sys.stderr


def test_predict_batch_progress_bar_enabled_on_tty(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    recorded: dict[str, object] = {}

    def fake_tqdm(iterable, **kwargs):
        recorded.update(kwargs)
        return iterable

    monkeypatch.setattr(tqdm_module, "tqdm", fake_tqdm)
    monkeypatch.setattr(
        cli_module.sys.stderr, "isatty", lambda: True)
    matchups = [MatchupInput(
        home_team_id=10,
        away_team_id=20,
        league_id=19,
        as_of_date=date(2026, 7, 24))]
    list(cli_module._predict_batch_progress(matchups))
    assert recorded["disable"] is False
    assert recorded["file"] is cli_module.sys.stderr


def test_run_predict_batch_logs_history_stages(
        monkeypatch: pytest.MonkeyPatch,
        caplog: pytest.LogCaptureFixture) -> None:
    from models.pipeline.core import cli as cli_module

    matchup = MatchupInput(
        home_team_id=10,
        away_team_id=20,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=101)
    predictor = MagicMock()
    predictor.result_config = None
    predictor.btts_config = _btts_config()
    predictor.goals_config = None
    predictor.predict_pair.return_value = {
        "btts": BttsPrediction(0.55, 0.45)}
    fake_context = MagicMock()
    fake_context.finished_matches = [1, 2, 3]
    fake_context.ratings_by_key = {"a": None}
    monkeypatch.setattr(
        cli_module,
        "_load_batch_matchups",
        lambda _args: [matchup.model_dump()])
    monkeypatch.setattr(
        cli_module, "_future_predictor", lambda _args: predictor)
    monkeypatch.setattr(
        cli_module,
        "build_shared_history_context",
        lambda *_args, **_kwargs: fake_context)

    with caplog.at_level(logging.INFO):
        payload = cli_module.run_predict_batch(SimpleNamespace(
            write_db=False,
            select_finals=False))

    messages = [record.getMessage() for record in caplog.records]
    assert "Building shared history..." in messages
    assert "History ready (3 finished, 1 rating timelines)" in messages
    assert payload["predicted"] == 1
    assert predictor.predict_pair.call_args.kwargs["context"] is fake_context


def test_run_predict_batch_shares_context_and_feature_cache(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    first = MatchupInput(
        home_team_id=10,
        away_team_id=20,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=101)
    second = MatchupInput(
        home_team_id=30,
        away_team_id=40,
        league_id=19,
        as_of_date=date(2026, 7, 24),
        match_id=102)
    context = object()
    predictor = MagicMock()
    predictor.predict_pair.return_value = {
        "btts": BttsPrediction(0.55, 0.45)}
    monkeypatch.setattr(
        cli_module,
        "_load_batch_matchups",
        lambda _args: [first.model_dump(), second.model_dump()])
    monkeypatch.setattr(
        cli_module, "_future_predictor", lambda _args: predictor)
    monkeypatch.setattr(
        cli_module,
        "_build_predict_history_context",
        lambda _predictor, _matchups: context)

    cli_module.run_predict_batch(SimpleNamespace(
        write_db=False,
        select_finals=False))

    calls = predictor.predict_pair.call_args_list
    assert len(calls) == 2
    assert calls[0].kwargs["context"] is context
    assert calls[1].kwargs["context"] is context
    assert calls[0].kwargs["feature_cache"] is calls[1].kwargs["feature_cache"]


def test_run_predict_pair_builds_shared_history(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    context = object()
    predictor = MagicMock()
    predictor.predict_pair.return_value = {
        "btts": BttsPrediction(0.6, 0.4)}
    monkeypatch.setattr(
        cli_module, "_future_predictor", lambda _args: predictor)
    monkeypatch.setattr(
        cli_module,
        "_build_predict_history_context",
        lambda _predictor, _matchups: context)

    payload = cli_module.run_predict_pair(SimpleNamespace(
        home=10,
        away=20,
        league_id=1,
        season_id=1,
        as_of=date(2026, 7, 24),
        match_id=None,
        write_db=False,
        select_finals=False))

    assert payload["written"] == 0
    assert predictor.predict_pair.call_args.kwargs["context"] is context


_DERIVED_EVENTS = {
    "result_home": 1,
    "result_draw": 2,
    "result_away": 3,
    "btts_yes": 6,
    "btts_no": 172}


def _result_config() -> FutureEventsRunConfig:
    return FutureEventsRunConfig(
        model_name="FOOTBALL_RESULT_V2",
        task_type="result",
        model_version="2.0.0",
        artifact_dir="models/artifacts/dev/football_result_v2",
        feature_config={},
        feature_builder="FutureEventsFeatureBuilder",
        labeler="FootballResultLabeler",
        trainer="LstmTrainer",
        output_columns=["p_home", "p_draw", "p_away"],
        window_size=8,
        events={
            "result_home": 1,
            "result_draw": 2,
            "result_away": 3})


def _goals_run_config(
        *,
        artifact_dir: str | Path = (
            "models/artifacts/dev/football_goals_poisson_v1"),
        score_model: str = "independent",
        derived_families: list[str] | None = None,
        events: dict[str, int] | None = None,
        decision_rule: dict[str, object] | None = None
        ) -> FutureEventsRunConfig:
    payload: dict[str, object] = {
        "model_name": "FOOTBALL_GOALS_POISSON_V1",
        "task_type": "goals_poisson",
        "model_version": "1.0.0",
        "artifact_dir": artifact_dir,
        "feature_config": {},
        "feature_builder": "FutureEventsFeatureBuilder",
        "labeler": "FootballGoalsPoissonLabeler",
        "trainer": "PoissonTrainer",
        "output_columns": ["lambda_home", "lambda_away"],
        "window_size": 8,
        "events": {} if events is None else events}
    if score_model != "independent":
        payload["model_name"] = "FOOTBALL_GOALS_POISSON_V2"
        payload["score_model"] = score_model
        payload["date_to"] = "2026-09-01"
        payload["fixed_epochs"] = 1
        payload["split"] = {"calibration_from": "2026-01-01"}
    if derived_families:
        payload["derived_families"] = derived_families
    if decision_rule is not None:
        payload["decision_rule"] = decision_rule
    return FutureEventsRunConfig.model_validate(payload)


def _goals_predictor(
        config: FutureEventsRunConfig,
        rates: np.ndarray,
        meta: dict[str, float] | None = None
        ) -> tuple[FutureEventsPredictor, MagicMock]:
    model = MagicMock()
    model.predict.return_value = rates
    predictor = FutureEventsPredictor(
        goals_config=config,
        models=LoadedFutureModels(goals_model=model, goals_meta=meta),
        feature_provider=lambda _matchup, _config: _batch())
    return predictor, model


def _stored_matchup() -> MatchupInput:
    return MatchupInput(
        home_team_id=10,
        away_team_id=945,
        league_id=1,
        season_id=1,
        as_of_date=date(2026, 7, 24),
        match_id=55)


def test_independent_goals_match_folded_poisson() -> None:
    predictor, model = _goals_predictor(
        _goals_run_config(),
        np.asarray([[1.4, 0.9]], dtype=float))

    payload = predictor.predict_pair(_matchup())

    goals = payload["goals_poisson"]
    expected = score_matrix_from_lambdas(1.4, 0.9, max_goals=5)
    markets = derive_goal_markets(expected, 1.4, 0.9)
    assert set(payload) == {"goals_poisson"}
    np.testing.assert_allclose(goals.score_matrix, expected)
    assert goals.over_25 == pytest.approx(markets["over_25"])
    assert goals.under_25 == pytest.approx(markets["under_25"])
    assert goals.dixon_coles_rho is None
    assert goals.top_exact_scores == top_exact_scores(expected, 5, 5)
    model.predict.assert_called_once()


def test_derived_families_use_unfolded_independent_matrix() -> None:
    predictor, _model = _goals_predictor(
        _goals_run_config(
            derived_families=["result", "btts"],
            events=_DERIVED_EVENTS),
        np.asarray([[0.8, 0.8]], dtype=float))

    payload = predictor.predict_pair(_matchup())

    full = full_score_matrix(0.8, 0.8)
    home, draw, away = result_probabilities(full)
    yes = btts_probability(full)
    result = payload["result"]
    btts = payload["btts"]
    assert isinstance(result, ResultPrediction)
    assert isinstance(btts, BttsPrediction)
    assert result.p_home == pytest.approx(home)
    assert result.p_draw == pytest.approx(draw)
    assert result.p_away == pytest.approx(away)
    assert draw == pytest.approx(0.3533, abs=1e-4)
    assert btts.p_yes == pytest.approx(yes)
    assert btts.p_no == pytest.approx(1.0 - yes)
    folded = score_matrix_from_lambdas(0.8, 0.8)
    np.testing.assert_allclose(
        payload["goals_poisson"].score_matrix, folded)


def test_dixon_coles_prediction_uses_meta_rho() -> None:
    rho = -0.1
    predictor, model = _goals_predictor(
        _goals_run_config(
            score_model="dixon_coles",
            derived_families=["result", "btts"],
            events=_DERIVED_EVENTS),
        np.asarray([[1.4, 0.9]], dtype=float),
        {"dixon_coles_rho": rho})

    payload = predictor.predict_pair(_matchup())

    full = apply_dixon_coles(
        full_score_matrix(1.4, 0.9), 1.4, 0.9, rho)
    folded = fold_score_matrix(full, 5)
    markets = goal_markets_from_matrix(full)
    goals = payload["goals_poisson"]
    np.testing.assert_allclose(goals.score_matrix, folded)
    assert goals.dixon_coles_rho == pytest.approx(rho)
    assert goals.over_25 == pytest.approx(float(markets["over_25"]))
    assert payload["result"].p_home == pytest.approx(
        result_probabilities(full)[0])
    assert payload["btts"].p_yes == pytest.approx(btts_probability(full))
    assert not np.allclose(
        goals.score_matrix,
        score_matrix_from_lambdas(1.4, 0.9))
    model.predict.assert_called_once()


def test_dixon_coles_prediction_requires_rho() -> None:
    predictor, _model = _goals_predictor(
        _goals_run_config(
            score_model="dixon_coles",
            derived_families=["result"],
            events={
                "result_home": 1,
                "result_draw": 2,
                "result_away": 3}),
        np.asarray([[1.4, 0.9]], dtype=float))

    with pytest.raises(KeyError, match="dixon_coles_rho"):
        predictor.predict_pair(_matchup())


def test_dixon_coles_load_requires_rho_file(tmp_path: Path) -> None:
    config = _goals_run_config(
        artifact_dir=tmp_path,
        score_model="dixon_coles",
        derived_families=["result", "btts"],
        events=_DERIVED_EVENTS)

    with pytest.raises(FileNotFoundError, match="meta.json"):
        load_future_models(None, None, config)
    (tmp_path / "meta.json").write_text("{}", encoding="utf-8")
    with pytest.raises(KeyError, match="dixon_coles_rho"):
        load_future_models(None, None, config)


def test_result_and_btts_slots_can_be_separate_poisson_models() -> None:
    result_model = MagicMock()
    result_model.predict.return_value = np.asarray([[0.8, 0.8]])
    btts_model = MagicMock()
    btts_model.predict.return_value = np.asarray([[1.2, 0.4]])
    goals_model = MagicMock()
    goals_model.predict.return_value = np.asarray([[1.4, 0.9]])
    predictor = FutureEventsPredictor(
        result_config=_goals_run_config(
            derived_families=["result"],
            events={
                "result_home": 1,
                "result_draw": 2,
                "result_away": 3}),
        btts_config=_goals_run_config(
            derived_families=["btts"],
            events={"btts_yes": 6, "btts_no": 172}),
        goals_config=_goals_run_config(),
        models=LoadedFutureModels(
            result_model=result_model,
            btts_model=btts_model,
            goals_model=goals_model),
        feature_provider=lambda _matchup, _config: _batch())

    payload = predictor.predict_pair(_matchup())

    full_result = full_score_matrix(0.8, 0.8)
    full_btts = full_score_matrix(1.2, 0.4)
    home, draw, away = result_probabilities(full_result)
    assert payload["result"].p_home == pytest.approx(home)
    assert payload["result"].p_draw == pytest.approx(draw)
    assert payload["result"].p_away == pytest.approx(away)
    assert payload["btts"].p_yes == pytest.approx(
        btts_probability(full_btts))
    expected = score_matrix_from_lambdas(1.4, 0.9, max_goals=5)
    np.testing.assert_allclose(
        payload["goals_poisson"].score_matrix, expected)
    assert result_model.predict.call_count == 1
    assert goals_model.predict.call_count == 1


def test_result_family_cannot_be_configured_twice() -> None:
    goals = _goals_run_config(
        derived_families=["result"],
        events={
            "result_home": 1,
            "result_draw": 2,
            "result_away": 3})
    with pytest.raises(ValueError, match="result family configured twice"):
        FutureEventsPredictor(
            result_config=_result_config(),
            goals_config=goals,
            models=LoadedFutureModels(),
            feature_provider=lambda _matchup, _config: _batch())


def test_btts_family_cannot_be_configured_twice() -> None:
    goals = _goals_run_config(
        derived_families=["btts"],
        events={"btts_yes": 6, "btts_no": 172})
    with pytest.raises(ValueError, match="btts family configured twice"):
        FutureEventsPredictor(
            btts_config=_btts_config(),
            goals_config=goals,
            models=LoadedFutureModels(),
            feature_provider=lambda _matchup, _config: _batch())


def test_result_model_can_sit_beside_derived_btts() -> None:
    result_model = MagicMock()
    result_model.predict.return_value = np.asarray(
        [[0.5, 0.2, 0.3]], dtype=float)
    goals_model = MagicMock()
    goals_model.predict.return_value = np.asarray(
        [[0.8, 0.8]], dtype=float)
    predictor = FutureEventsPredictor(
        result_config=_result_config(),
        goals_config=_goals_run_config(
            derived_families=["btts"],
            events={"btts_yes": 6, "btts_no": 172}),
        models=LoadedFutureModels(
            result_model=result_model,
            goals_model=goals_model),
        feature_provider=lambda _matchup, _config: _batch())

    payload = predictor.predict_pair(_matchup())

    assert set(payload) == {"result", "btts", "goals_poisson"}
    assert payload["result"].p_home == pytest.approx(0.5)
    assert payload["result"].p_draw == pytest.approx(0.2)
    assert payload["btts"].p_yes == pytest.approx(
        btts_probability(full_score_matrix(0.8, 0.8)))


def test_derived_families_require_poisson_and_event_keys() -> None:
    with pytest.raises(ValidationError, match="goals_poisson"):
        FutureEventsRunConfig(
            model_name="FOOTBALL_RESULT_V2",
            task_type="result",
            model_version="2.0.0",
            artifact_dir="models/artifacts/dev/football_result_v2",
            feature_config={},
            feature_builder="FutureEventsFeatureBuilder",
            labeler="FootballResultLabeler",
            trainer="LstmTrainer",
            output_columns=["p_home", "p_draw", "p_away"],
            window_size=8,
            events={
                "result_home": 1,
                "result_draw": 2,
                "result_away": 3},
            derived_families=["result"])
    with pytest.raises(ValidationError, match="result_draw"):
        _goals_run_config(
            derived_families=["result"],
            events={"result_home": 1})
    with pytest.raises(ValidationError, match="btts_no"):
        _goals_run_config(
            derived_families=["btts"],
            events={"btts_yes": 6})


def test_persist_assigns_goals_model_to_derived_families(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    config = _goals_run_config(
        score_model="dixon_coles",
        derived_families=["result", "btts"],
        events=_DERIVED_EVENTS)
    predictor = FutureEventsPredictor(
        goals_config=config,
        models=LoadedFutureModels(goals_model=MagicMock()),
        feature_provider=lambda _matchup, _config: _batch())
    seen: dict[str, object] = {}

    def _map(
            match_id: int,
            prediction: dict[str, object],
            model_ids: dict[str, int],
            event_ids: dict[str, int],
            select_finals: bool = False,
            result_rule: object = None) -> list[object]:
        del match_id, prediction, select_finals
        seen["model_ids"] = dict(model_ids)
        seen["event_ids"] = dict(event_ids)
        seen["result_rule"] = result_rule
        return ["row"]

    monkeypatch.setattr(cli_module, "resolve_model_id", lambda _name: 44)
    monkeypatch.setattr(
        cli_module, "resolve_event_map", lambda events: dict(events))
    monkeypatch.setattr(cli_module, "map_predictions_to_rows", _map)
    monkeypatch.setattr(
        cli_module, "write_predictions", lambda rows: len(rows))

    written = cli_module._persist_future_prediction(
        predictor,
        _stored_matchup(),
        {"goals_poisson": object()},
        True)

    assert written == 1
    assert seen["model_ids"] == {
        "goals_poisson": 44,
        "result": 44,
        "btts": 44}
    assert seen["event_ids"]["result_home"] == 1
    assert seen["event_ids"]["btts_yes"] == 6
    assert seen["result_rule"] is None


def test_persist_keeps_dedicated_family_model_ids(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    predictor = FutureEventsPredictor(
        result_config=_result_config(),
        goals_config=_goals_run_config(events={"over_25": 8}),
        models=LoadedFutureModels(
            result_model=MagicMock(),
            goals_model=MagicMock()),
        feature_provider=lambda _matchup, _config: _batch())
    seen: dict[str, object] = {}

    def _resolve(name: str) -> int:
        if name == "FOOTBALL_RESULT_V2":
            return 8
        return 12

    def _map(
            match_id: int,
            prediction: dict[str, object],
            model_ids: dict[str, int],
            event_ids: dict[str, int],
            select_finals: bool = False,
            result_rule: object = None) -> list[object]:
        del match_id, prediction, event_ids, select_finals
        seen["model_ids"] = dict(model_ids)
        seen["result_rule"] = result_rule
        return ["row"]

    monkeypatch.setattr(cli_module, "resolve_model_id", _resolve)
    monkeypatch.setattr(
        cli_module, "resolve_event_map", lambda events: dict(events))
    monkeypatch.setattr(cli_module, "map_predictions_to_rows", _map)
    monkeypatch.setattr(
        cli_module, "write_predictions", lambda rows: len(rows))

    cli_module._persist_future_prediction(
        predictor,
        _stored_matchup(),
        {"result": object(), "goals_poisson": object()},
        False)

    assert seen["model_ids"] == {"result": 8, "goals_poisson": 12}
    assert seen["result_rule"] is None


def test_persist_passes_the_rule_of_the_config_that_owns_result(
        monkeypatch: pytest.MonkeyPatch) -> None:
    from models.pipeline.core import cli as cli_module

    rule = {"p_draw_min": 0.31, "max_home_away_gap": 0.08}
    seen: dict[str, object] = {}

    def _map(
            match_id: int,
            prediction: dict[str, object],
            model_ids: dict[str, int],
            event_ids: dict[str, int],
            select_finals: bool = False,
            result_rule: object = None) -> list[object]:
        del match_id, prediction, model_ids, event_ids, select_finals
        seen["result_rule"] = result_rule
        return ["row"]

    monkeypatch.setattr(cli_module, "resolve_model_id", lambda _name: 8)
    monkeypatch.setattr(
        cli_module, "resolve_event_map", lambda events: dict(events))
    monkeypatch.setattr(cli_module, "map_predictions_to_rows", _map)
    monkeypatch.setattr(
        cli_module, "write_predictions", lambda rows: len(rows))

    dedicated = _result_config().model_dump(mode="json")
    dedicated["decision_rule"] = rule
    dedicated_predictor = FutureEventsPredictor(
        result_config=FutureEventsRunConfig.model_validate(dedicated),
        models=LoadedFutureModels(result_model=MagicMock()),
        feature_provider=lambda _matchup, _config: _batch())
    cli_module._persist_future_prediction(
        dedicated_predictor,
        _stored_matchup(),
        {"result": object()},
        True)
    assert seen["result_rule"] == DrawBandRule.model_validate(rule)

    derived = _goals_run_config(
        derived_families=["result"],
        events={
            "result_home": 1,
            "result_draw": 2,
            "result_away": 3},
        decision_rule=rule)
    derived_predictor = FutureEventsPredictor(
        goals_config=derived,
        models=LoadedFutureModels(goals_model=MagicMock()),
        feature_provider=lambda _matchup, _config: _batch())
    cli_module._persist_future_prediction(
        derived_predictor,
        _stored_matchup(),
        {"goals_poisson": object()},
        True)
    assert seen["result_rule"] == DrawBandRule.model_validate(rule)
