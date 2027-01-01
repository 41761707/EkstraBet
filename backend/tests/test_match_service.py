"""Unit tests for match service helpers."""

from __future__ import annotations

import unittest
from datetime import date, datetime
from unittest.mock import patch

import pandas as pd

from backend.services.match_service import (
    get_daily_matches,
    get_league_matches,
    get_match_details,
    search_matches)
from backend.sports.football.match_period import FootballMatchPeriod


class TestMatchService(unittest.TestCase):
    """Tests for match service mapping and edge cases."""

    def setUp(self) -> None:
        patcher = patch(
            "backend.services.prediction_service.get_hockey_score_charts",
            return_value=[])
        self.addCleanup(patcher.stop)
        self.hockey_score_charts = patcher.start()
        half_stats_patcher = patch(
            "backend.services.match_service.match_repository"
            ".fetch_football_match_half_stats",
            return_value=pd.DataFrame())
        self.addCleanup(half_stats_patcher.stop)
        self.fetch_half_stats = half_stats_patcher.start()
        football_lineups_patcher = patch(
            "backend.services.match_service.match_repository"
            ".fetch_football_match_lineups",
            return_value=pd.DataFrame())
        self.addCleanup(football_lineups_patcher.stop)
        self.fetch_football_lineups = football_lineups_patcher.start()

    def _sample_match_frame(self) -> pd.DataFrame:
        return pd.DataFrame([{
            "id": 100,
            "league_id": 1,
            "season_id": 12,
            "sport_id": 1,
            "round": 5,
            "game_date": datetime(2025, 3, 15, 18, 0),
            "result": "1",
            "home_team_goals": 2,
            "away_team_goals": 1,
            "home_id": 10,
            "home_name": "Legia",
            "home_shortcut": "LEG",
            "away_id": 20,
            "away_name": "Lech",
            "away_shortcut": "LPO",
            "home_team_xg": 1.8,
            "away_team_xg": 1.1,
            "home_team_bp": 55,
            "away_team_bp": 45,
            "home_team_sc": 12,
            "away_team_sc": 8,
            "home_team_sog": 5,
            "away_team_sog": 3,
            "home_team_fk": 6,
            "away_team_fk": 8,
            "home_team_ck": 6,
            "away_team_ck": 4,
            "home_team_off": 2,
            "away_team_off": 1,
            "home_team_fouls": 11,
            "away_team_fouls": 14,
            "home_team_yc": 2,
            "away_team_yc": 3,
            "home_team_rc": 0,
            "away_team_rc": 1,
        }])

    @patch(
        "backend.services.match_service.league_repository.league_exists",
        return_value=False)
    def test_get_league_matches_returns_none_for_missing_league(
        self,
        _mock_exists: unittest.mock.MagicMock) -> None:
        self.assertIsNone(get_league_matches(999999, 1))

    @patch(
        "backend.services.match_service.league_repository.league_exists",
        return_value=True)
    @patch(
        "backend.services.match_service.match_repository.fetch_league_matches",
        return_value=pd.DataFrame())
    def test_get_league_matches_returns_empty_list(
        self,
        _mock_fetch: unittest.mock.MagicMock,
        _mock_exists: unittest.mock.MagicMock) -> None:
        matches = get_league_matches(1, 12)
        self.assertEqual(matches, [])

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.league_repository.league_exists",
        return_value=True)
    @patch(
        "backend.services.match_service.match_repository.fetch_league_matches")
    def test_get_league_matches_maps_summary_fields(
        self,
        mock_fetch: unittest.mock.MagicMock,
        _mock_exists: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_fetch.return_value = self._sample_match_frame()
        matches = get_league_matches(
            1,
            12,
            round_num=5,
            date_from=date(2025, 3, 1),
            date_to=date(2025, 3, 31))
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["id"], 100)
        self.assertTrue(matches[0]["is_played"])
        self.assertEqual(matches[0]["home_team"]["name"], "Legia")
        self.assertEqual(matches[0]["round_label"], "5")

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={973: "Quarter-final"})
    @patch(
        "backend.services.match_service.league_repository.league_exists",
        return_value=True)
    @patch(
        "backend.services.match_service.match_repository.fetch_league_matches")
    def test_get_league_matches_resolves_special_round_label(
        self,
        mock_fetch: unittest.mock.MagicMock,
        _mock_exists: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        frame = self._sample_match_frame()
        frame.loc[0, "round"] = 973
        mock_fetch.return_value = frame
        matches = get_league_matches(1, 12)
        self.assertEqual(matches[0]["round"], 973)
        self.assertEqual(matches[0]["round_label"], "Quarter-final")

    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id",
        return_value=pd.DataFrame())
    def test_get_match_details_returns_none_for_missing_match(
        self,
        _mock_fetch: unittest.mock.MagicMock) -> None:
        self.assertIsNone(get_match_details(999999))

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
    @patch("backend.services.match_service.odds_service.get_match_odds_items")
    @patch(
        "backend.services.match_service.prediction_service"
        ".get_match_prediction_analysis",
        return_value=None)
    @patch(
        "backend.services.match_service.prediction_service"
        ".get_match_final_predictions")
    @patch(
        "backend.services.match_service.match_assessment_repository"
        ".fetch_match_assessments",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_includes_predictions_odds_and_stats(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_fetch_match.return_value = self._sample_match_frame()
        mock_fetch_predictions.return_value = [{
            "prediction_id": 10,
            "event_id": 1,
            "event_name": "1",
            "event_family": {"id": 2, "name": "REZULTAT"},
            "model_id": 3,
            "model_name": "Model A",
            "value": 0.55,
            "outcome": 1,
        }]
        mock_fetch_odds.return_value = [{
            "id": 1,
            "match_id": 100,
            "bookmaker_id": 4,
            "bookmaker_name": "STS",
            "event_id": 1,
            "event_name": "1",
            "event_family": {"id": 2, "name": "REZULTAT"},
            "odds": 1.95,
        }]
        with patch(
            "backend.services.match_service.match_repository"
            ".fetch_hockey_match_lineups") as mock_fetch_hockey_lineups:
            with patch(
                "backend.services.match_service.match_repository"
                ".fetch_basketball_match_lineups") as mock_fetch_basketball_lineups:
                details = get_match_details(100)
                mock_fetch_hockey_lineups.assert_not_called()
                mock_fetch_basketball_lineups.assert_not_called()
        assert details is not None
        self.assertEqual(details["id"], 100)
        self.assertEqual(len(details["final_predictions"]), 1)
        self.assertEqual(details["hockey_score_charts"], [])
        self.hockey_score_charts.assert_not_called()
        self.assertIsNone(details["prediction_analysis"])
        self.assertEqual(len(details["odds"]), 1)
        self.assertIsNotNone(details["stats"])
        self.assertEqual(details["stats"]["home_xg"], 1.8)
        self.assertEqual(details["stats_by_period"]["full"], details["stats"])
        self.assertIsNone(details["stats_by_period"]["first_half"])
        self.assertEqual(details["head_to_head"]["played"], 0)
        self.assertEqual(details["model_assessments"], [])
        self.assertIsNone(details["hockey_lineups"])
        self.assertIsNone(details["hockey_events"])
        self.assertIsNone(details["hockey_prediction_stage"])
        self.assertIsNone(details["hockey_schedule_context"])
        self.assertIsNone(details["hockey_player_predictions"])
        self.assertIsNone(details["basketball_lineups"])

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_team_arenas",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_club_rosters")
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
        "backend.services.match_service.map_hockey_match_stats",
        return_value=None)
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_boxscore",
        return_value=(pd.DataFrame(), pd.DataFrame()))
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_basketball_match_lineups")
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_lineups")
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_includes_hockey_lineups(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        mock_fetch_lineups: unittest.mock.MagicMock,
        mock_fetch_basketball_lineups: unittest.mock.MagicMock,
        _mock_fetch_boxscore: unittest.mock.MagicMock,
        _mock_map_hockey_stats: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        mock_fetch_roster: unittest.mock.MagicMock,
        _mock_fetch_props: unittest.mock.MagicMock,
        _mock_fetch_arenas: unittest.mock.MagicMock) -> None:
        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        # składy hokejowe nie zależą od is_played — upcoming też woła fetch
        frame.loc[0, "result"] = "0"
        frame.loc[0, "home_team_goals"] = None
        frame.loc[0, "away_team_goals"] = None
        mock_fetch_match.return_value = frame
        mock_fetch_lineups.return_value = pd.DataFrame([{
            "player_id": 101,
            "player_name": "Fantilli",
            "team_id": 10,
            "team_name": "Legia",
            "position": "C",
            "number": 19,
            "line": 1
        }])

        details = get_match_details(100)
        assert details is not None
        self.assertFalse(details["is_played"])
        mock_fetch_lineups.assert_called_once_with(100)
        hockey_lineups = details["hockey_lineups"]
        assert hockey_lineups is not None
        home_line_1 = hockey_lineups["home"]["lines"][0]["players"]
        self.assertEqual(len(home_line_1), 1)
        self.assertEqual(home_line_1[0]["player_name"], "Fantilli")
        self.assertEqual(home_line_1[0]["position"], "C")
        self.assertEqual(home_line_1[0]["number"], 19)
        self.assertEqual(len(hockey_lineups["home"]["lines"]), 4)
        self.assertEqual(len(hockey_lineups["away"]["lines"]), 4)
        self.assertEqual(hockey_lineups["away"]["lines"][0]["players"], [])
        self.assertIsNone(details["basketball_lineups"])
        mock_fetch_basketball_lineups.assert_not_called()
        mock_fetch_roster.assert_not_called()
        self.assertIsNone(details["hockey_events"])
        self.assertIsNone(details["hockey_prediction_stage"])
        self.assertIsNone(details["hockey_player_predictions"])
        self.assertEqual(details["hockey_score_charts"], [])
        self.hockey_score_charts.assert_called_once_with(100)
        self.assertEqual(
            details["hockey_schedule_context"]["home"]["rest_days"],
            0)
        self.assertFalse(
            details["hockey_schedule_context"]["home"]["is_b2b"])
        self.assertEqual(
            details["hockey_schedule_context"]["home"]["games_last_7_days"],
            1)
        self.assertNotIn("lineup_status", hockey_lineups["home"])
        self.assertNotIn("start_probability", home_line_1[0])

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions")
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
        "backend.services.match_service.map_hockey_match_stats",
        return_value=None)
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_boxscore",
        return_value=(pd.DataFrame(), pd.DataFrame()))
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_lineups",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_events")
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_includes_hockey_events(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        mock_fetch_events: unittest.mock.MagicMock,
        _mock_fetch_lineups: unittest.mock.MagicMock,
        _mock_fetch_boxscore: unittest.mock.MagicMock,
        _mock_map_hockey_stats: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        mock_fetch_props: unittest.mock.MagicMock) -> None:
        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        mock_fetch_match.return_value = frame
        mock_fetch_props.return_value = self._player_prop_frame()
        mock_fetch_events.return_value = pd.DataFrame([{
            "id": 11,
            "team_id": 10,
            "team_name": "Legia",
            "player_id": 101,
            "player_name": "Kucherov N.",
            "event_id": 181,
            "event_name": "Strzelec bramki",
            "period": 1,
            "event_time": "05:12",
            "description": "Point B.",
            "pp_flag": 0,
            "en_flag": 0
        }, {
            "id": 12,
            "team_id": 20,
            "team_name": "Lech",
            "player_id": 202,
            "player_name": "Scheifele M.",
            "event_id": 183,
            "event_name": "Kara mniejsza",
            "period": 1,
            "event_time": "08:40",
            "description": "Zahaczanie",
            "pp_flag": 0,
            "en_flag": 0
        }])

        details = get_match_details(100)
        assert details is not None
        mock_fetch_events.assert_called_once_with(100)
        events = details["hockey_events"]
        assert events is not None
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["side"], "home")
        self.assertEqual(events[0]["event_name"], "Strzelec bramki")
        self.assertEqual(events[1]["side"], "away")
        self.assertEqual(events[1]["player_name"], "Scheifele M.")
        self.assertIsNone(details["hockey_prediction_stage"])
        self.assertIsNone(details["hockey_schedule_context"])
        props = details["hockey_player_predictions"]
        self.assertEqual(len(props["home"]), 1)
        self.assertEqual(props["home"][0]["lines"][0]["event_id"], 190)
        mock_fetch_props.assert_called_once()

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions",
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
        ".fetch_hockey_season_save_rate",
        return_value=0.907)
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_game_rating_players")
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_events",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_boxscore")
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_match_lineups",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_includes_hockey_game_rating(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_fetch_lineups: unittest.mock.MagicMock,
        mock_fetch_boxscore: unittest.mock.MagicMock,
        _mock_fetch_events: unittest.mock.MagicMock,
        mock_fetch_players: unittest.mock.MagicMock,
        mock_fetch_save_rate: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        _mock_fetch_props: unittest.mock.MagicMock) -> None:
        from api.schemas.match import MatchDetails

        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        mock_fetch_match.return_value = frame
        mock_fetch_boxscore.return_value = (
            pd.DataFrame(),
            pd.DataFrame([{
                "player_id": 1,
                "player_name": "Konecny T.",
                "team_id": 10,
                "team_name": "Legia"
            }]))
        mock_fetch_players.return_value = pd.DataFrame([{
            "player_id": 1,
            "player_name": "Konecny T.",
            "team_id": 10,
            "team_name": "Legia",
            "goals": 1,
            "assists": 2,
            "plus_minus": 3,
            "sog": 4,
            "blocked": 0,
            "faceoff": 0,
            "faceoff_won": 0,
            "shots_against": None,
            "shots_saved": None,
            "roster_position": "C",
            "player_position": "C"
        }])

        details = get_match_details(100)
        assert details is not None
        rating = details["hockey_game_rating"]
        assert rating is not None
        self.assertEqual(
            [team["team_id"] for team in rating["teams"]],
            [10, 20])
        self.assertEqual(rating["teams"][0]["team_name"], "Legia")
        self.assertEqual(rating["teams"][1]["team_name"], "Lech")
        self.assertEqual(rating["teams"][1]["players"], [])
        player = rating["teams"][0]["players"][0]
        self.assertEqual(player["total"], 3.3)
        self.assertEqual(
            player["offense"] + player["defense"],
            player["total"])
        mock_fetch_players.assert_called_once_with(100)
        mock_fetch_save_rate.assert_called_once_with(100)
        parsed = MatchDetails.model_validate(details)
        assert parsed.hockey_game_rating is not None
        self.assertEqual(
            parsed.hockey_game_rating.teams[0].players[0].total,
            3.3)
        without_key = dict(details)
        without_key.pop("hockey_game_rating")
        omitted = MatchDetails.model_validate(without_key)
        self.assertIsNone(omitted.hockey_game_rating)

        mock_fetch_boxscore.return_value = (
            pd.DataFrame(),
            pd.DataFrame())
        empty_details = get_match_details(100)
        assert empty_details is not None
        self.assertIsNone(empty_details["hockey_game_rating"])
        mock_fetch_players.assert_called_once()
        mock_fetch_save_rate.assert_called_once()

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
        ".get_match_final_predictions")
    @patch(
        "backend.services.match_service.match_assessment_repository"
        ".fetch_match_assessments",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_marks_unplayed_match(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        frame = self._sample_match_frame()
        frame.loc[0, "result"] = "0"
        frame.loc[0, "home_team_goals"] = None
        frame.loc[0, "away_team_goals"] = None
        mock_fetch_match.return_value = frame
        mock_fetch_predictions.return_value = []
        details = get_match_details(100)
        assert details is not None
        self.assertFalse(details["is_played"])
        self.assertEqual(details["model_assessments"], [])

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
        ".fetch_match_assessments")
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_maps_model_assessments(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_fetch_match.return_value = self._sample_match_frame()
        mock_fetch_assessments.return_value = pd.DataFrame([{
            "model_id": 6,
            "model_name": "FOOTBALL_PLAYED_BETTER_V1",
            "model_version": "1.0.0",
            "assessment_type": "PLAYED_BETTER",
            "home_played_better_probability": 0.55,
            "draw_probability": 0.25,
            "away_played_better_probability": 0.20,
            "final_assessment": "HOME_PLAYED_BETTER",
            "confidence": 0.30,
            "dominance_score": 0.8,
            "feature_snapshot": '{"xg_diff": 1.2, "possession_diff": 10}',
            "updated_at": datetime(2025, 3, 16, 12, 0),
        }])
        details = get_match_details(100)
        assert details is not None
        self.assertEqual(len(details["model_assessments"]), 1)
        assessment = details["model_assessments"][0]
        self.assertEqual(assessment["model_id"], 6)
        self.assertEqual(assessment["assessment_type"], "PLAYED_BETTER")
        self.assertEqual(assessment["final_assessment"], "HOME_PLAYED_BETTER")
        self.assertEqual(assessment["feature_snapshot"]["xg_diff"], 1.2)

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
        side_effect=RuntimeError("db down"))
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_returns_empty_assessments_on_error(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_fetch_match.return_value = self._sample_match_frame()
        details = get_match_details(100)
        assert details is not None
        self.assertEqual(details["model_assessments"], [])
        self.assertIsNotNone(details["stats"])

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_basketball_match_lineups")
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
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_skips_basketball_lineups_for_hockey(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_fetch_hockey_lineups: unittest.mock.MagicMock,
        _mock_fetch_boxscore: unittest.mock.MagicMock,
        _mock_fetch_events: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        mock_fetch_lineups: unittest.mock.MagicMock,
        _mock_fetch_props: unittest.mock.MagicMock) -> None:
        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        mock_fetch_match.return_value = frame
        details = get_match_details(100)
        assert details is not None
        self.assertIsNone(details["basketball_lineups"])
        mock_fetch_lineups.assert_not_called()

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_basketball_match_lineups")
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
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_maps_basketball_lineups(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        _mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        mock_fetch_lineups: unittest.mock.MagicMock) -> None:
        frame = self._sample_match_frame()
        frame["sport_id"] = 3
        mock_fetch_match.return_value = frame
        mock_fetch_lineups.return_value = pd.DataFrame([{
            "player_id": 501,
            "player_name": "Fears J.",
            "team_id": 10,
            "team_name": "Legia",
            "number": 0,
            "starter": 1
        }, {
            "player_id": 502,
            "player_name": "Poole J.",
            "team_id": 10,
            "team_name": "Legia",
            "number": 13,
            "starter": 0
        }, {
            "player_id": 601,
            "player_name": "Avdija D.",
            "team_id": 20,
            "team_name": "Lech",
            "number": 8,
            "starter": 1
        }])
        details = get_match_details(100)
        assert details is not None
        lineups = details["basketball_lineups"]
        assert lineups is not None
        home_players = lineups["home"]["players"]
        self.assertTrue(home_players[0]["starter"])
        self.assertEqual(home_players[0]["number"], 0)
        self.assertEqual(home_players[0]["player_name"], "Fears J.")
        self.assertFalse(home_players[1]["starter"])
        self.assertEqual(
            lineups["away"]["players"][0]["player_name"],
            "Avdija D.")
        self.assertIsNone(details.get("hockey_lineups"))
        mock_fetch_lineups.assert_called_once_with(100)

    def _half_stats_row(
            self,
            period: int,
            **overrides: object) -> dict[str, object]:
        row: dict[str, object] = {
            "match_id": 100,
            "period": period,
            "home_team_goals": 1,
            "away_team_goals": 0,
            "home_team_xg": 0.8,
            "away_team_xg": 0.3,
            "home_team_bp": 55,
            "away_team_bp": 45,
            "home_team_sc": 7,
            "away_team_sc": 3,
            "home_team_sog": 3,
            "away_team_sog": 1,
            "home_team_fk": 4,
            "away_team_fk": 5,
            "home_team_ck": 2,
            "away_team_ck": 1,
            "home_team_off": 1,
            "away_team_off": 0,
            "home_team_fouls": 6,
            "away_team_fouls": 7,
            "home_team_yc": 1,
            "away_team_yc": 0,
            "home_team_rc": 0,
            "away_team_rc": 0}
        row.update(overrides)
        return row

    def _patch_match_details_deps(self) -> None:
        patches = [
            patch(
                "backend.services.match_service.league_repository"
                ".fetch_special_round_names",
                return_value={}),
            patch(
                "backend.services.match_service.match_repository"
                ".fetch_team_matches_before_date",
                return_value=pd.DataFrame()),
            patch(
                "backend.services.match_service.match_repository"
                ".fetch_head_to_head_for_match",
                return_value=pd.DataFrame()),
            patch(
                "backend.services.match_service._league_has_player_stats",
                return_value=False),
            patch(
                "backend.services.match_service.odds_service"
                ".get_match_odds_items",
                return_value=[]),
            patch(
                "backend.services.match_service.prediction_service"
                ".get_match_prediction_analysis",
                return_value=None),
            patch(
                "backend.services.match_service.prediction_service"
                ".get_match_final_predictions",
                return_value=[]),
            patch(
                "backend.services.match_service.match_assessment_repository"
                ".fetch_match_assessments",
                return_value=pd.DataFrame())]
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_maps_full_football_period_stats(
            self,
            mock_fetch_match: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        mock_fetch_match.return_value = self._sample_match_frame()
        self.fetch_half_stats.return_value = pd.DataFrame([
            self._half_stats_row(1, home_team_goals=1, away_team_goals=0),
            self._half_stats_row(2, home_team_goals=1, away_team_goals=1),
            self._half_stats_row(3, home_team_goals=0, away_team_goals=0)])

        details = get_match_details(100)

        assert details is not None
        stats_by_period = details["stats_by_period"]
        assert stats_by_period is not None
        self.assertEqual(details["stats"]["home_goals"], 2)
        self.assertEqual(stats_by_period["full"], details["stats"])
        self.assertEqual(stats_by_period["first_half"]["home_goals"], 1)
        self.assertEqual(stats_by_period["second_half"]["away_goals"], 1)
        self.assertEqual(stats_by_period["extra_time"]["home_goals"], 0)
        self.assertEqual(details["analysis_period"], "full")
        self.fetch_half_stats.assert_called_once_with(100)

    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_keeps_partial_period_nulls(
            self,
            mock_fetch_match: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        mock_fetch_match.return_value = self._sample_match_frame()
        self.fetch_half_stats.return_value = pd.DataFrame([
            self._half_stats_row(
                1,
                home_team_xg=None,
                away_team_rc=None,
                home_team_ck=0),
            self._half_stats_row(
                2,
                home_team_goals=None,
                away_team_goals=None,
                home_team_xg=None,
                away_team_xg=None,
                home_team_bp=None,
                away_team_bp=None,
                home_team_sc=None,
                away_team_sc=None,
                home_team_sog=None,
                away_team_sog=None,
                home_team_fk=None,
                away_team_fk=None,
                home_team_ck=None,
                away_team_ck=None,
                home_team_off=None,
                away_team_off=None,
                home_team_fouls=None,
                away_team_fouls=None,
                home_team_yc=None,
                away_team_yc=None,
                home_team_rc=None,
                away_team_rc=None)])

        details = get_match_details(100)

        assert details is not None
        stats_by_period = details["stats_by_period"]
        assert stats_by_period is not None
        first_half = stats_by_period["first_half"]
        assert first_half is not None
        self.assertIsNone(first_half["home_xg"])
        self.assertIsNone(first_half["away_red_cards"])
        self.assertEqual(first_half["home_corners"], 0)
        self.assertIsNone(stats_by_period["second_half"])
        self.assertIsNone(stats_by_period["extra_time"])
        self.assertEqual(stats_by_period["full"], details["stats"])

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
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_omits_period_stats_for_hockey(
            self,
            mock_fetch_match: unittest.mock.MagicMock,
            _mock_fetch_props: unittest.mock.MagicMock,
            _mock_fetch_lineups: unittest.mock.MagicMock,
            _mock_fetch_boxscore: unittest.mock.MagicMock,
            _mock_fetch_events: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        mock_fetch_match.return_value = frame

        details = get_match_details(100)

        assert details is not None
        self.assertIsNone(details["stats"])
        self.assertIsNone(details["stats_by_period"])
        self.fetch_half_stats.assert_not_called()

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_basketball_match_lineups",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_omits_period_stats_for_basketball(
            self,
            mock_fetch_match: unittest.mock.MagicMock,
            _mock_fetch_lineups: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        frame = self._sample_match_frame()
        frame["sport_id"] = 3
        mock_fetch_match.return_value = frame

        details = get_match_details(100)

        assert details is not None
        self.assertIsNotNone(details["stats"])
        self.assertEqual(details["stats"]["home_xg"], 1.8)
        self.assertIsNone(details["stats_by_period"])
        self.fetch_half_stats.assert_not_called()

    def _unplayed_hockey_frame(self) -> pd.DataFrame:
        """Return one upcoming NHL match."""
        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        frame.loc[0, "result"] = "0"
        frame.loc[0, "home_team_goals"] = None
        frame.loc[0, "away_team_goals"] = None
        return frame

    def _current_roster_frame(self) -> pd.DataFrame:
        """Return a starter, a backup and one dressed skater."""
        return pd.DataFrame([{
            "player_id": 101,
            "player_name": "Fantilli",
            "team_id": 10,
            "team_name": "Legia",
            "position": "C",
            "number": 19,
            "line": 1,
            "is_injured": 0
        }, {
            "player_id": 301,
            "player_name": "Merzlikins",
            "team_id": 10,
            "team_name": "Legia",
            "position": "G",
            "number": 90,
            "line": 1,
            "is_injured": 0
        }, {
            "player_id": 302,
            "player_name": "Backup",
            "team_id": 10,
            "team_name": "Legia",
            "position": "G",
            "number": 40,
            "line": 2,
            "is_injured": 0
        }, {
            "player_id": 401,
            "player_name": "Ersson",
            "team_id": 20,
            "team_name": "Lech",
            "position": "G",
            "number": 33,
            "line": 1,
            "is_injured": 0
        }])

    def _player_prop_frame(self) -> pd.DataFrame:
        """Return two prop lines for the home skater."""
        return pd.DataFrame([{
            "player_id": 101,
            "player_name": "Fantilli",
            "team_id": 10,
            "event_id": 190,
            "line": 2.5,
            "expected_value": 2.4,
            "probability": 46.0
        }, {
            "player_id": 101,
            "player_name": "Fantilli",
            "team_id": 10,
            "event_id": 196,
            "line": 0.5,
            "expected_value": 0.3,
            "probability": 26.0
        }])

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_team_arenas",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions")
    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_hockey_club_rosters")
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
        ".fetch_team_matches_before_date")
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
        "backend.services.match_service.map_hockey_match_stats",
        return_value=None)
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_maps_unplayed_hockey_projection(
        self,
        mock_fetch_match: unittest.mock.MagicMock,
        _mock_map_hockey_stats: unittest.mock.MagicMock,
        _mock_fetch_assessments: unittest.mock.MagicMock,
        _mock_fetch_predictions: unittest.mock.MagicMock,
        _mock_fetch_analysis: unittest.mock.MagicMock,
        _mock_fetch_odds: unittest.mock.MagicMock,
        _mock_has_player_stats: unittest.mock.MagicMock,
        _mock_fetch_h2h: unittest.mock.MagicMock,
        mock_fetch_history: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock,
        _mock_fetch_lineups: unittest.mock.MagicMock,
        mock_fetch_roster: unittest.mock.MagicMock,
        mock_fetch_props: unittest.mock.MagicMock,
        _mock_fetch_arenas: unittest.mock.MagicMock) -> None:
        from api.schemas.match import MatchDetails

        mock_fetch_match.return_value = self._unplayed_hockey_frame()
        home_history = self._sample_match_frame()
        home_history.loc[0, "id"] = 99
        home_history.loc[0, "away_id"] = 30
        home_history.loc[0, "game_date"] = datetime(2025, 3, 14, 19, 0)
        mock_fetch_history.side_effect = [home_history, pd.DataFrame()]
        mock_fetch_roster.return_value = self._current_roster_frame()
        mock_fetch_props.return_value = self._player_prop_frame()

        details = get_match_details(100)
        assert details is not None
        MatchDetails.model_validate(details)
        mock_fetch_roster.assert_called_once_with(10, 20)
        self.assertIsNone(details["hockey_prediction_stage"])
        home = details["hockey_lineups"]["home"]
        away = details["hockey_lineups"]["away"]
        self.assertNotIn("lineup_status", home)
        self.assertNotIn("source", away)
        home_names = [
            player["player_name"]
            for line in home["lines"]
            for player in line["players"]]
        self.assertEqual(home_names, ["Fantilli", "Merzlikins", "Backup"])
        self.assertEqual(
            away["lines"][0]["players"][0]["player_name"],
            "Ersson")
        self.assertNotIn(
            "start_probability",
            home["lines"][0]["players"][0])
        self.assertTrue(
            details["hockey_schedule_context"]["home"]["is_b2b"])
        self.assertEqual(
            details["hockey_schedule_context"]["home"]["rest_days"],
            1)
        self.assertEqual(
            details["hockey_schedule_context"]["home"]["games_last_7_days"],
            2)
        self.assertFalse(
            details["hockey_schedule_context"]["away"]["is_b2b"])
        props = details["hockey_player_predictions"]
        self.assertEqual(len(props["home"]), 1)
        self.assertEqual(props["home"][0]["lines"][0]["event_id"], 190)
        self.assertEqual(props["home"][0]["lines"][1]["probability"], 26.0)
        self.assertEqual(props["away"], [])

    def _history_frame(
            self,
            *,
            home_goals: int,
            away_goals: int,
            result: str) -> pd.DataFrame:
        return pd.DataFrame([{
            "id": 90,
            "league_id": 1,
            "season_id": 12,
            "sport_id": 1,
            "round": 4,
            "game_date": datetime(2025, 3, 1, 18, 0),
            "result": result,
            "home_team_goals": home_goals,
            "away_team_goals": away_goals,
            "home_id": 10,
            "home_name": "Legia",
            "home_shortcut": "LEG",
            "away_id": 30,
            "away_name": "Cracovia",
            "away_shortcut": "CRA",
            "home_team_sc": 8,
            "away_team_sc": 5,
            "home_team_sog": 3,
            "away_team_sog": 2,
            "home_team_ck": 4,
            "away_team_ck": 1,
            "home_team_off": 1,
            "away_team_off": 0,
            "home_team_yc": 1,
            "away_team_yc": 2,
            "home_team_rc": 0,
            "away_team_rc": 0,
            "home_team_fouls": 9,
            "away_team_fouls": 10}])

    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_maps_period_histories(
            self,
            mock_fetch_match: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        mock_fetch_match.return_value = self._sample_match_frame()
        history = self._history_frame(
            home_goals=0,
            away_goals=1,
            result="1")
        with patch(
                "backend.services.match_service.match_repository"
                ".fetch_team_matches_before_date",
                return_value=history) as mock_history:
            details = get_match_details(
                100,
                match_period=FootballMatchPeriod.SECOND_HALF)
        assert details is not None
        self.assertEqual(details["analysis_period"], "second_half")
        self.assertEqual(details["stats"]["home_goals"], 2)
        self.assertEqual(details["result"], "1")
        home_point = details["home_team_history"][0]
        self.assertEqual(home_point["home_goals"], 0)
        self.assertEqual(home_point["away_goals"], 1)
        self.assertEqual(home_point["result"], "L")
        self.assertEqual(
            mock_history.call_args_list[0].kwargs["match_period"],
            FootballMatchPeriod.SECOND_HALF)

    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_uses_period_head_to_head(
            self,
            mock_fetch_match: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        mock_fetch_match.return_value = self._sample_match_frame()
        h2h = self._history_frame(
            home_goals=0,
            away_goals=1,
            result="1")
        h2h.loc[0, "away_id"] = 20
        h2h.loc[0, "away_name"] = "Lech"
        with patch(
                "backend.services.match_service.match_repository"
                ".fetch_head_to_head_for_match",
                return_value=h2h) as mock_fetch_h2h:
            details = get_match_details(
                100,
                match_period=FootballMatchPeriod.FIRST_HALF)

        assert details is not None
        self.assertEqual(
            mock_fetch_h2h.call_args.kwargs["match_period"],
            FootballMatchPeriod.FIRST_HALF)
        summary = details["head_to_head"]
        self.assertEqual(summary["played"], 1)
        self.assertEqual(summary["wins"], 0)
        self.assertEqual(summary["draws"], 0)
        self.assertEqual(summary["losses"], 1)
        self.assertEqual(summary["goals_for"], 0)
        self.assertEqual(summary["goals_conceded"], 1)
        meeting = summary["meetings"][0]
        self.assertEqual(meeting["home_goals"], 0)
        self.assertEqual(meeting["away_goals"], 1)
        self.assertEqual(meeting["result"], "2")
        self.assertIsNone(meeting["score_resolution"])

    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_drops_period_h2h_without_goals(
            self,
            mock_fetch_match: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        mock_fetch_match.return_value = self._sample_match_frame()
        h2h = self._history_frame(
            home_goals=0,
            away_goals=1,
            result="1")
        h2h.loc[0, "home_team_goals"] = None
        with patch(
                "backend.services.match_service.match_repository"
                ".fetch_head_to_head_for_match",
                return_value=h2h):
            details = get_match_details(
                100,
                match_period=FootballMatchPeriod.FIRST_HALF)

        assert details is not None
        self.assertEqual(details["head_to_head"]["played"], 0)
        self.assertEqual(details["head_to_head"]["meetings"], [])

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
        "backend.services.match_service.match_repository"
        ".fetch_hockey_player_predictions",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_keeps_hockey_history_full(
            self,
            mock_fetch_match: unittest.mock.MagicMock,
            _mock_fetch_props: unittest.mock.MagicMock,
            _mock_fetch_lineups: unittest.mock.MagicMock,
            _mock_fetch_boxscore: unittest.mock.MagicMock,
            _mock_fetch_events: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        frame = self._sample_match_frame()
        frame["sport_id"] = 2
        mock_fetch_match.return_value = frame
        with patch(
                "backend.services.match_service.match_repository"
                ".fetch_team_matches_before_date",
                return_value=pd.DataFrame()) as mock_history:
            with patch(
                    "backend.services.match_service.match_repository"
                    ".fetch_head_to_head_for_match",
                    return_value=pd.DataFrame()) as mock_h2h:
                details = get_match_details(
                    100,
                    match_period=FootballMatchPeriod.FIRST_HALF)
        assert details is not None
        self.assertEqual(details["analysis_period"], "full")
        self.assertIsNone(details["stats_by_period"])
        self.assertEqual(
            mock_history.call_args_list[0].kwargs["match_period"],
            FootballMatchPeriod.FULL)
        self.assertEqual(
            mock_h2h.call_args.kwargs["match_period"],
            FootballMatchPeriod.FULL)

    @patch(
        "backend.services.match_service.match_repository"
        ".fetch_basketball_match_lineups",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.match_repository.fetch_match_by_id")
    def test_get_match_details_keeps_basketball_history_full(
            self,
            mock_fetch_match: unittest.mock.MagicMock,
            _mock_fetch_lineups: unittest.mock.MagicMock) -> None:
        self._patch_match_details_deps()
        frame = self._sample_match_frame()
        frame["sport_id"] = 3
        mock_fetch_match.return_value = frame
        with patch(
                "backend.services.match_service.match_repository"
                ".fetch_team_matches_before_date",
                return_value=pd.DataFrame()) as mock_history:
            details = get_match_details(
                100,
                match_period=FootballMatchPeriod.FIRST_HALF)
        assert details is not None
        self.assertEqual(details["analysis_period"], "full")
        self.assertIsNone(details["stats_by_period"])
        self.assertEqual(
            mock_history.call_args_list[0].kwargs["match_period"],
            FootballMatchPeriod.FULL)


class TestMatchSearchService(unittest.TestCase):
    """Tests for match search by team name queries."""

    def _upcoming_match_frame(self) -> pd.DataFrame:
        return pd.DataFrame([{
            "id": 119435,
            "league_id": 1,
            "season_id": 12,
            "sport_id": 1,
            "round": 8,
            "game_date": datetime(2026, 7, 28, 18, 0),
            "result": "0",
            "home_team_goals": None,
            "away_team_goals": None,
            "home_id": 10,
            "home_name": "Górnik Zabrze",
            "home_shortcut": "GOR",
            "away_id": 20,
            "away_name": "Śląsk Wrocław",
            "away_shortcut": "SLA"
        }])

    def test_search_matches_requires_at_least_one_query(self) -> None:
        with self.assertRaises(ValueError):
            search_matches(team_a_query="  ", team_b_query=None)

    @patch(
        "backend.services.match_service.team_repository.search_teams_by_name",
        return_value=pd.DataFrame())
    def test_search_matches_returns_empty_when_team_missing(
        self,
        mock_search_teams: unittest.mock.MagicMock) -> None:
        payload = search_matches(
            team_a_query="Nieistniejaca",
            from_now=True)
        self.assertEqual(payload["matches"], [])
        self.assertEqual(payload["total_count"], 0)
        self.assertIsNone(payload["filters_applied"]["team_a_id"])
        self.assertTrue(payload["filters_applied"]["warnings"])
        mock_search_teams.assert_called_once()

    @patch(
        "backend.services.match_service.match_repository.search_matches")
    @patch(
        "backend.services.match_service.team_repository.search_teams_by_name")
    def test_search_matches_pair_returns_empty_when_one_team_missing(
        self,
        mock_search_teams: unittest.mock.MagicMock,
        mock_search_matches: unittest.mock.MagicMock) -> None:
        mock_search_teams.side_effect = [
            pd.DataFrame([{
                "id": 10,
                "name": "Górnik Zabrze",
                "shortcut": "GOR",
                "country_id": 1,
                "country_name": "Polska",
                "country_emoji": None,
                "sport_id": 1,
                "sport_name": "Piłka nożna"
            }]),
            pd.DataFrame()
        ]
        payload = search_matches(
            team_a_query="Górnik",
            team_b_query="Nieistniejaca",
            from_now=True)
        self.assertEqual(payload["matches"], [])
        self.assertEqual(payload["total_count"], 0)
        self.assertEqual(payload["filters_applied"]["team_a_id"], 10)
        self.assertIsNone(payload["filters_applied"]["team_b_id"])
        self.assertTrue(payload["filters_applied"]["warnings"])
        mock_search_matches.assert_not_called()

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.match_repository.search_matches")
    @patch(
        "backend.services.match_service.team_repository.search_teams_by_name")
    def test_search_matches_both_teams_maps_summary(
        self,
        mock_search_teams: unittest.mock.MagicMock,
        mock_search_matches: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_search_teams.side_effect = [
            pd.DataFrame([{
                "id": 10,
                "name": "Górnik Zabrze",
                "shortcut": "GOR",
                "country_id": 1,
                "country_name": "Polska",
                "country_emoji": None,
                "sport_id": 1,
                "sport_name": "Piłka nożna"
            }]),
            pd.DataFrame([{
                "id": 20,
                "name": "Śląsk Wrocław",
                "shortcut": "SLA",
                "country_id": 1,
                "country_name": "Polska",
                "country_emoji": None,
                "sport_id": 1,
                "sport_name": "Piłka nożna"
            }])
        ]
        mock_search_matches.return_value = self._upcoming_match_frame()

        payload = search_matches(
            team_a_query="Górnik",
            team_b_query="Śląsk",
            sport_id=1,
            from_now=True,
            played=False,
            page_size=10)

        self.assertEqual(payload["total_count"], 1)
        self.assertEqual(payload["matches"][0]["id"], 119435)
        self.assertEqual(
            payload["matches"][0]["home_team"]["name"],
            "Górnik Zabrze")
        self.assertFalse(payload["matches"][0]["is_played"])
        self.assertEqual(payload["filters_applied"]["team_a_id"], 10)
        self.assertEqual(payload["filters_applied"]["team_b_id"], 20)
        mock_search_matches.assert_called_once_with(
            team_a_id=10,
            team_b_id=20,
            sport_id=1,
            date_from=None,
            date_to=None,
            from_now=True,
            played=False,
            limit=10)

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.match_repository.search_matches",
        return_value=pd.DataFrame())
    @patch(
        "backend.services.match_service.team_repository.search_teams_by_name")
    def test_search_matches_single_team_from_now(
        self,
        mock_search_teams: unittest.mock.MagicMock,
        mock_search_matches: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_search_teams.return_value = pd.DataFrame([{
            "id": 10,
            "name": "Górnik Zabrze",
            "shortcut": "GOR",
            "country_id": 1,
            "country_name": "Polska",
            "country_emoji": None,
            "sport_id": 1,
            "sport_name": "Piłka nożna"
        }])

        payload = search_matches(
            team_a_query="Górnik",
            from_now=True,
            page_size=5)

        self.assertEqual(payload["matches"], [])
        self.assertEqual(payload["total_count"], 0)
        mock_search_matches.assert_called_once_with(
            team_a_id=10,
            team_b_id=None,
            sport_id=None,
            date_from=None,
            date_to=None,
            from_now=True,
            played=None,
            limit=5)

    @patch(
        "backend.services.match_service.team_repository.search_teams_by_name")
    def test_search_matches_warns_on_ambiguous_team(
        self,
        mock_search_teams: unittest.mock.MagicMock) -> None:
        mock_search_teams.return_value = pd.DataFrame([
            {
                "id": 10,
                "name": "Górnik Zabrze",
                "shortcut": "GOR",
                "country_id": 1,
                "country_name": "Polska",
                "country_emoji": None,
                "sport_id": 1,
                "sport_name": "Piłka nożna"
            },
            {
                "id": 11,
                "name": "Górnik Łęczna",
                "shortcut": "LEC",
                "country_id": 1,
                "country_name": "Polska",
                "country_emoji": None,
                "sport_id": 1,
                "sport_name": "Piłka nożna"
            }
        ])
        with patch(
            "backend.services.match_service.match_repository.search_matches",
            return_value=pd.DataFrame()):
            payload = search_matches(team_a_query="Górnik")
        warnings = payload["filters_applied"]["warnings"]
        self.assertEqual(len(warnings), 1)
        self.assertIn("Multiple teams matched", warnings[0])
        self.assertEqual(payload["filters_applied"]["team_a_id"], 10)


class TestDailyMatchesService(unittest.TestCase):
    """Tests for daily active-league match aggregation."""

    def _daily_match_row(
        self,
        *,
        match_id: int,
        league_id: int,
        league_name: str,
        sport_id: int,
        sport_name: str,
        game_date: datetime,
        result: str = "0",
        home_goals: int | None = None,
        away_goals: int | None = None,
        home_name: str = "Home",
        away_name: str = "Away") -> dict[str, object]:
        return {
            "id": match_id,
            "league_id": league_id,
            "season_id": 12,
            "sport_id": sport_id,
            "round": 1,
            "game_date": game_date,
            "result": result,
            "home_team_goals": home_goals,
            "away_team_goals": away_goals,
            "home_id": match_id * 10,
            "home_name": home_name,
            "home_shortcut": "HOM",
            "away_id": match_id * 10 + 1,
            "away_name": away_name,
            "away_shortcut": "AWY",
            "league_name": league_name,
            "sport_name": sport_name
        }

    @patch(
        "backend.services.match_service.match_repository.fetch_daily_matches",
        return_value=pd.DataFrame())
    def test_get_daily_matches_returns_empty_list(
        self,
        mock_fetch: unittest.mock.MagicMock) -> None:
        matches = get_daily_matches(date(2026, 7, 26))
        self.assertEqual(matches, [])
        mock_fetch.assert_called_once_with(date(2026, 7, 26))

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.match_repository.fetch_daily_matches")
    def test_get_daily_matches_maps_played_and_unplayed_fields(
        self,
        mock_fetch: unittest.mock.MagicMock,
        mock_special_rounds: unittest.mock.MagicMock) -> None:
        mock_fetch.return_value = pd.DataFrame([
            self._daily_match_row(
                match_id=1,
                league_id=10,
                league_name="Ekstraklasa",
                sport_id=1,
                sport_name="Piłka nożna",
                game_date=datetime(2026, 7, 26, 15, 0),
                result="1",
                home_goals=2,
                away_goals=0,
                home_name="Legia",
                away_name="Lech"),
            self._daily_match_row(
                match_id=2,
                league_id=20,
                league_name="NHL",
                sport_id=2,
                sport_name="Hokej",
                game_date=datetime(2026, 7, 26, 20, 0),
                result="0",
                home_name="Rangers",
                away_name="Bruins")
        ])

        matches = get_daily_matches(date(2026, 7, 26))

        self.assertEqual(len(matches), 2)
        played = matches[0]
        self.assertEqual(played["id"], 1)
        self.assertEqual(played["league_name"], "Ekstraklasa")
        self.assertEqual(played["sport_id"], 1)
        self.assertEqual(played["sport_name"], "Piłka nożna")
        self.assertTrue(played["is_played"])
        self.assertEqual(played["home_goals"], 2)
        self.assertEqual(played["home_team"]["name"], "Legia")

        unplayed = matches[1]
        self.assertEqual(unplayed["id"], 2)
        self.assertEqual(unplayed["league_name"], "NHL")
        self.assertEqual(unplayed["sport_id"], 2)
        self.assertEqual(unplayed["sport_name"], "Hokej")
        self.assertFalse(unplayed["is_played"])
        self.assertIsNone(unplayed["home_goals"])
        mock_special_rounds.assert_called_once_with()

    @patch(
        "backend.services.match_service.league_repository"
        ".fetch_special_round_names",
        return_value={})
    @patch(
        "backend.services.match_service.match_repository.fetch_daily_matches")
    def test_get_daily_matches_preserves_sport_league_order(
        self,
        mock_fetch: unittest.mock.MagicMock,
        _mock_special_rounds: unittest.mock.MagicMock) -> None:
        # kolejność jak po ORDER BY sport_name, league_name, game_date
        mock_fetch.return_value = pd.DataFrame([
            self._daily_match_row(
                match_id=10,
                league_id=2,
                league_name="NBA",
                sport_id=3,
                sport_name="Koszykówka",
                game_date=datetime(2026, 7, 26, 18, 0)),
            self._daily_match_row(
                match_id=11,
                league_id=3,
                league_name="NHL",
                sport_id=2,
                sport_name="Hokej",
                game_date=datetime(2026, 7, 26, 19, 0)),
            self._daily_match_row(
                match_id=12,
                league_id=1,
                league_name="Ekstraklasa",
                sport_id=1,
                sport_name="Piłka nożna",
                game_date=datetime(2026, 7, 26, 15, 0)),
            self._daily_match_row(
                match_id=13,
                league_id=1,
                league_name="Ekstraklasa",
                sport_id=1,
                sport_name="Piłka nożna",
                game_date=datetime(2026, 7, 26, 17, 30))
        ])

        matches = get_daily_matches(date(2026, 7, 26))
        self.assertEqual(
            [item["id"] for item in matches],
            [10, 11, 12, 13])
        self.assertEqual(
            [item["sport_name"] for item in matches],
            ["Koszykówka", "Hokej", "Piłka nożna", "Piłka nożna"])
        self.assertEqual(
            [item["league_name"] for item in matches],
            ["NBA", "NHL", "Ekstraklasa", "Ekstraklasa"])


if __name__ == "__main__":
    unittest.main()
