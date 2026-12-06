"""Unit tests for champion configs used by the prediction preview."""

from __future__ import annotations

import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from typing import Literal
from unittest.mock import MagicMock
from unittest.mock import patch

from backend.services import prediction_preview_service as service
from models.pipeline.core.config import FeatureConfig
from models.pipeline.core.config import FutureEventsRunConfig
from models.pipeline.core.model_lineup import LineupEntry
from models.pipeline.core.model_lineup import LineupError
from models.pipeline.core.model_lineup import ModelLineup
from models.pipeline.core.model_roles import MODEL_STATUS_CHALLENGER
from models.pipeline.core.model_roles import MODEL_STATUS_CHAMPION
from models.pipeline.prediction.future_events_predictor import (
    FutureEventsPredictor)
from models.pipeline.prediction.future_events_predictor import (
    LoadedFutureModels)


RESULT_PATH = Path("models/configs/prediction/football_result_v2.json")
BTTS_PATH = Path("models/configs/prediction/football_btts_v2.json")
GOALS_PATH = Path(
    "models/configs/prediction/football_goals_poisson_v1.json")


def _entry(
        model_name: str,
        task_type: Literal["result", "btts", "goals_poisson"],
        config_path: Path,
        *,
        status: str = MODEL_STATUS_CHAMPION,
        families: dict[int, str] | None = None,
        derived_families: list[Literal["result", "btts"]] | None = None,
        events: dict[str, int] | None = None) -> LineupEntry:
    config = FutureEventsRunConfig(
        model_name=model_name,
        task_type=task_type,
        artifact_dir=Path("models/artifacts/unused"),
        feature_config=FeatureConfig(),
        feature_builder="builder",
        labeler="labeler",
        output_columns=["p"],
        events=events or {},
        derived_families=derived_families or [])
    return LineupEntry(
        model_name=model_name,
        model_id=1,
        config_path=config_path,
        config=config,
        family_statuses=families or {1: status})


def _lineup(*entries: LineupEntry) -> ModelLineup:
    return ModelLineup(entries=entries)


class TestChampionConfigPaths(unittest.TestCase):
    """Preview reads champion configs and ignores challengers."""

    def test_maps_one_champion_per_task_type(self) -> None:
        result = _entry("FOOTBALL_RESULT_V2", "result", RESULT_PATH)
        btts = _entry("FOOTBALL_BTTS_V2", "btts", BTTS_PATH)
        goals = _entry(
            "FOOTBALL_GOALS_POISSON_V1",
            "goals_poisson",
            GOALS_PATH,
            families={
                1: MODEL_STATUS_CHAMPION,
                3: MODEL_STATUS_CHAMPION,
                5: MODEL_STATUS_CHAMPION})
        with patch(
                "models.pipeline.core.model_lineup.resolve_lineup",
                return_value=_lineup(result, btts, goals)):
            configs = service._champion_configs()
        self.assertEqual(
            configs, (result.config, btts.config, goals.config))

    def test_leaves_missing_slot_empty_and_skips_challenger(self) -> None:
        result = _entry("FOOTBALL_RESULT_V2", "result", RESULT_PATH)
        lineup = _lineup(
            result,
            _entry(
                "FOOTBALL_RESULT_V3",
                "result",
                Path("football_result_v3.json"),
                status=MODEL_STATUS_CHALLENGER))
        with patch(
                "models.pipeline.core.model_lineup.resolve_lineup",
                return_value=lineup):
            configs = service._champion_configs()
        self.assertEqual(configs, (result.config, None, None))

    def test_rejects_two_champions_of_one_task(self) -> None:
        lineup = _lineup(
            _entry("FOOTBALL_RESULT_V2", "result", RESULT_PATH),
            _entry(
                "FOOTBALL_RESULT_V3",
                "result",
                Path("football_result_v3.json"),
                families={2: MODEL_STATUS_CHAMPION}))
        with patch(
                "models.pipeline.core.model_lineup.resolve_lineup",
                return_value=lineup):
            with self.assertRaises(LineupError):
                service._champion_configs()

    def test_rejects_unsupported_task_type(self) -> None:
        entry = LineupEntry(
            model_name="ODD",
            model_id=4,
            config_path=Path("odd.json"),
            config=SimpleNamespace(task_type="corners"),
            family_statuses={9: MODEL_STATUS_CHAMPION})
        with patch(
                "models.pipeline.core.model_lineup.resolve_lineup",
                return_value=_lineup(entry)):
            with self.assertRaises(LineupError):
                service._champion_configs()

    def test_load_predictor_passes_champion_configs(self) -> None:
        result = _entry("FOOTBALL_RESULT_V2", "result", RESULT_PATH)
        btts = _entry("FOOTBALL_BTTS_V2", "btts", BTTS_PATH)
        goals = _entry(
            "FOOTBALL_GOALS_POISSON_V1",
            "goals_poisson",
            GOALS_PATH)
        module = MagicMock()
        predictor = object()
        module.FutureEventsPredictor.return_value = predictor
        service._load_predictor.cache_clear()
        try:
            with patch(
                    "models.pipeline.core.model_lineup.resolve_lineup",
                    return_value=_lineup(result, btts, goals)), patch.object(
                    service, "_load_predictor_module", return_value=module):
                loaded = service._load_predictor()
        finally:
            service._load_predictor.cache_clear()
        module.FutureEventsPredictor.assert_called_once_with(
            result_config=result.config,
            btts_config=btts.config,
            goals_config=goals.config)
        self.assertIs(loaded, predictor)


GOALS_V2_PATH = Path(
    "models/configs/prediction/football_goals_poisson_v2.json")
_DERIVED_EVENTS = {
    "result_home": 1,
    "result_draw": 2,
    "result_away": 3,
    "btts_yes": 6,
    "btts_no": 172}
_FAMILY_BY_EVENT = {1: 2, 6: 4}


def _configs_for(lineup: ModelLineup) -> tuple[Any, Any, Any]:
    with patch(
            "models.pipeline.core.model_lineup.resolve_lineup",
            return_value=lineup), patch(
            "models.pipeline.core.model_roles.fetch_event_family_ids",
            return_value=_FAMILY_BY_EVENT):
        return service._champion_configs()


class TestDerivedGoalsChampion(unittest.TestCase):
    """Poisson markets and derived 1X2 stay on the models that own them."""

    def test_poisson_owner_keeps_derived_families_it_champions(self) -> None:
        goals = _entry(
            "FOOTBALL_GOALS_POISSON_V2",
            "goals_poisson",
            GOALS_V2_PATH,
            families={
                2: MODEL_STATUS_CHAMPION,
                4: MODEL_STATUS_CHAMPION,
                3: MODEL_STATUS_CHAMPION},
            derived_families=["result", "btts"],
            events=_DERIVED_EVENTS)
        result, btts, goals_config = _configs_for(_lineup(goals))
        self.assertIsNone(result)
        self.assertIsNone(btts)
        self.assertIs(goals_config, goals.config)
        self.assertEqual(goals_config.derived_families, ["result", "btts"])

    def test_ou_champion_drops_families_owned_by_another_model(self) -> None:
        result_entry = _entry(
            "FOOTBALL_RESULT_V2",
            "result",
            RESULT_PATH,
            families={2: MODEL_STATUS_CHAMPION})
        btts_entry = _entry(
            "FOOTBALL_BTTS_V2",
            "btts",
            BTTS_PATH,
            families={4: MODEL_STATUS_CHAMPION})
        goals = _entry(
            "FOOTBALL_GOALS_POISSON_V2",
            "goals_poisson",
            GOALS_V2_PATH,
            families={
                1: MODEL_STATUS_CHAMPION,
                3: MODEL_STATUS_CHAMPION,
                5: MODEL_STATUS_CHAMPION},
            derived_families=["result", "btts"],
            events=_DERIVED_EVENTS)
        result, btts, goals_config = _configs_for(
            _lineup(result_entry, btts_entry, goals))
        self.assertIs(result, result_entry.config)
        self.assertIs(btts, btts_entry.config)
        self.assertEqual(goals_config.derived_families, [])
        FutureEventsPredictor(
            result_config=result,
            btts_config=btts,
            goals_config=goals_config,
            models=LoadedFutureModels())

    def test_result_only_goals_model_does_not_take_the_goals_slot(
            self) -> None:
        result_model = _entry(
            "FOOTBALL_GOALS_POISSON_V2",
            "goals_poisson",
            GOALS_V2_PATH,
            families={2: MODEL_STATUS_CHAMPION},
            derived_families=["result", "btts"],
            events=_DERIVED_EVENTS)
        goals = _entry(
            "FOOTBALL_GOALS_POISSON_V1",
            "goals_poisson",
            GOALS_PATH,
            families={
                1: MODEL_STATUS_CHAMPION,
                3: MODEL_STATUS_CHAMPION,
                5: MODEL_STATUS_CHAMPION})
        result, btts, goals_config = _configs_for(
            _lineup(result_model, goals))
        self.assertIs(goals_config, goals.config)
        self.assertEqual(result.derived_families, ["result"])
        self.assertEqual(result.model_name, "FOOTBALL_GOALS_POISSON_V2")
        self.assertIsNone(btts)
        FutureEventsPredictor(
            result_config=result,
            btts_config=btts,
            goals_config=goals_config,
            models=LoadedFutureModels())

    def test_rejects_two_poisson_market_champions(self) -> None:
        lineup = _lineup(
            _entry(
                "FOOTBALL_GOALS_POISSON_V2",
                "goals_poisson",
                GOALS_V2_PATH,
                families={3: MODEL_STATUS_CHAMPION},
                derived_families=["result", "btts"],
                events=_DERIVED_EVENTS),
            _entry(
                "FOOTBALL_GOALS_POISSON_V1",
                "goals_poisson",
                GOALS_PATH,
                families={1: MODEL_STATUS_CHAMPION}))
        with self.assertRaises(LineupError):
            _configs_for(lineup)


if __name__ == "__main__":
    unittest.main()
