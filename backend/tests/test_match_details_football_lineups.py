"""Match details expose stored football lineups."""

from __future__ import annotations

import unittest
from datetime import datetime
from unittest.mock import patch

import pandas as pd

from api.schemas.match import MatchDetails
from backend.services.match_service import get_match_details


def _match_frame(sport_id: int) -> pd.DataFrame:
    """Return a played match row for details mapping tests."""
    return pd.DataFrame([{
        "id": 128179,
        "league_id": 1,
        "season_id": 12,
        "sport_id": sport_id,
        "round": 18,
        "game_date": datetime(2026, 12, 14, 19, 0),
        "result": "1",
        "home_team_goals": 2,
        "away_team_goals": 1,
        "home_id": 9,
        "home_name": "Piast Gliwice",
        "home_shortcut": "PGL",
        "away_id": 8,
        "away_name": "Zaglebie Lubin",
        "away_shortcut": "ZLU",
        "home_team_xg": 1.4,
        "away_team_xg": 0.9,
        "home_team_bp": 54,
        "away_team_bp": 46,
        "home_team_sc": 11,
        "away_team_sc": 7,
        "home_team_sog": 4,
        "away_team_sog": 2,
        "home_team_fk": 8,
        "away_team_fk": 10,
        "home_team_ck": 5,
        "away_team_ck": 3,
        "home_team_off": 1,
        "away_team_off": 2,
        "home_team_fouls": 12,
        "away_team_fouls": 13,
        "home_team_yc": 2,
        "away_team_yc": 1,
        "home_team_rc": 0,
        "away_team_rc": 0
    }])


def _lineup_frame() -> pd.DataFrame:
    """Return one starter per team as the repository query would."""
    return pd.DataFrame([{
        "player_id": 101,
        "player_name": "Franty",
        "flash_id": "gk-home",
        "flash_name": "Franty",
        "team_id": 9,
        "team_name": "Piast Gliwice",
        "formation": "4-4-2",
        "shirt_number": 1,
        "is_starter": 1,
        "line_index": 0,
        "slot_index": 0,
        "came_on": 0,
        "minute_on": None,
        "minute_off": None,
        "replaced_player_id": None,
        "replaced_flash_id": None,
        "position": "GK",
        "minutes_played": 90
    }, {
        "player_id": None,
        "player_name": "Wozniak A.",
        "flash_id": "bench-away",
        "flash_name": "Wozniak A.",
        "team_id": 8,
        "team_name": "Zaglebie Lubin",
        "formation": "5-4-1",
        "shirt_number": 11,
        "is_starter": 0,
        "line_index": None,
        "slot_index": None,
        "came_on": 0,
        "minute_on": None,
        "minute_off": None,
        "replaced_player_id": None,
        "replaced_flash_id": None,
        "position": None,
        "minutes_played": None
    }])


class TestMatchDetailsFootballLineups(unittest.TestCase):
    """Details payload includes football_lineups for football matches."""

    def setUp(self) -> None:
        patcher = patch(
            "backend.services.prediction_service.get_hockey_score_charts",
            return_value=[])
        self.addCleanup(patcher.stop)
        patcher.start()
        half_stats_patcher = patch(
            "backend.services.match_service.match_repository"
            ".fetch_football_match_half_stats",
            return_value=pd.DataFrame())
        self.addCleanup(half_stats_patcher.stop)
        half_stats_patcher.start()

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_team_matches_before_date",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_head_to_head_for_match",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service._league_has_player_stats",
        return_value=False)
    @patch(
        "backend.services.match_service.odds_service.get_match_odds_items",
        return_value=[])
    @patch(
        "backend.services.match_service.prediction_service"
        ".get_match_prediction_analysis",
        return_value=None)
    @patch(
        "backend.services.match_service.prediction_service"
        ".get_match_final_predictions",
        return_value=[])
    @patch(
        "backend.services.match_service.match_assessment_repository"
        ".fetch_match_assessments",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_football_match_lineups")
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_football_details_include_mapped_lineups(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        mock_fetch_lineups: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_fetch_match.return_value = _match_frame(1)
        mock_fetch_lineups.return_value = _lineup_frame()

        details = get_match_details(128179)
        assert details is not None
        parsed = MatchDetails.model_validate(details)
        lineups = details["football_lineups"]
        assert lineups is not None
        self.assertEqual(lineups["home"]["formation"], "4-4-2")
        self.assertEqual(
            lineups["home"]["starters"][0]["player_name"],
            "Franty")
        self.assertIsNone(lineups["away"]["bench"][0]["player_id"])
        assert parsed.football_lineups is not None
        self.assertEqual(
            parsed.football_lineups.away.bench[0].player_name,
            "Wozniak A.")
        mock_fetch_lineups.assert_called_once_with(128179)

        mock_fetch_lineups.return_value = pd.DataFrame()
        empty_details = get_match_details(128179)
        assert empty_details is not None
        self.assertIsNone(empty_details["football_lineups"])
        omitted = dict(empty_details)
        omitted.pop("football_lineups")
        parsed_omitted = MatchDetails.model_validate(omitted)
        self.assertIsNone(parsed_omitted.football_lineups)

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_events",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_boxscore",
        return_value=(pd.DataFrame(), pd.DataFrame()))
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_lineups",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_team_matches_before_date",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_head_to_head_for_match",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service._league_has_player_stats",
        return_value=False)
    @patch(
        "backend.services.match_service.odds_service.get_match_odds_items",
        return_value=[])
    @patch(
        "backend.services.match_service.prediction_service"
        ".get_match_prediction_analysis",
        return_value=None)
    @patch(
        "backend.services.match_service.prediction_service"
        ".get_match_final_predictions",
        return_value=[])
    @patch(
        "backend.services.match_service.match_assessment_repository"
        ".fetch_match_assessments",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_football_match_lineups")
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_hockey_details_skip_football_lineups(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        mock_fetch_football_lineups: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        _mock_fetch_hockey_lineups: unittest.mock.MagicMock,
        _mock_fetch_boxscore: unittest.mock.MagicMock,
        _mock_fetch_events: unittest.mock.MagicMock,
        _mock_fetch_props: unittest.mock.MagicMock) -> None:
        mock_fetch_match.return_value = _match_frame(2)

        details = get_match_details(128179)
        assert details is not None
        self.assertIsNone(details["football_lineups"])
        mock_fetch_football_lineups.assert_not_called()


if __name__ == "__main__":
    unittest.main()
