"""API tests for match schedule and detail endpoints."""

from __future__ import annotations

import os
import unittest
from datetime import date, datetime
from unittest.mock import patch

from fastapi.testclient import TestClient

os.environ.setdefault("DB_PASSWORD", "test-db-password")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-unit-tests-only")
os.environ.setdefault("AUTH_ENABLED", "false")

from api.main import create_app
from backend.sports.football.match_period import FootballMatchPeriod


def _season_match_point(
    *,
    match_id: int,
    team_fouls: int,
    opponent_fouls: int,
    total_fouls: int,
) -> dict[str, object]:
    return {
        "match_id": match_id,
        "match_date": datetime(2025, 3, 15, 18, 0),
        "opponent_shortcut": "LPO",
        "opponent_name": "Lech",
        "total_goals": 3,
        "btts": True,
        "result": "W",
        "home_team_name": "Legia",
        "away_team_name": "Lech",
        "home_goals": 2,
        "away_goals": 1,
        "is_home": True,
        "team_cards": 2,
        "opponent_cards": 2,
        "total_cards": 4,
        "team_offsides": 2,
        "opponent_offsides": 1,
        "total_offsides": 3,
        "team_corners": 7,
        "opponent_corners": 4,
        "total_corners": 11,
        "team_shots": 14,
        "opponent_shots": 9,
        "total_shots": 23,
        "team_shots_on_target": 6,
        "opponent_shots_on_target": 3,
        "total_shots_on_target": 9,
        "team_fouls": team_fouls,
        "opponent_fouls": opponent_fouls,
        "total_fouls": total_fouls,
    }


class TestMatchesRouter(unittest.TestCase):
    """HTTP contract tests for match detail endpoints."""

    def setUp(self) -> None:
        self.client = TestClient(create_app())

    @patch(
        "api.routers.matches.match_service.get_match_details",
        return_value=None)
    def test_get_match_details_returns_404_for_missing_match(
        self,
        _mock_get_details: unittest.mock.MagicMock) -> None:
        response = self.client.get("/matches/999999/details")
        self.assertEqual(response.status_code, 404)

    @patch("api.routers.matches.match_service.get_match_details")
    def test_get_match_details_returns_payload(
        self,
        mock_get_details: unittest.mock.MagicMock) -> None:
        mock_get_details.return_value = {
            "id": 100,
            "league_id": 1,
            "season_id": 12,
            "sport_id": 1,
            "round": 5,
            "round_label": "5",
            "game_date": datetime(2025, 3, 15, 18, 0),
            "home_team": {
                "id": 10,
                "name": "Legia",
                "shortcut": "LEG",
            },
            "away_team": {
                "id": 20,
                "name": "Lech",
                "shortcut": "LPO",
            },
            "home_goals": 2,
            "away_goals": 1,
            "result": "1",
            "is_played": True,
            "sport_id": 1,
            "final_predictions": [{
                "prediction_id": 10,
                "event_id": 1,
                "event_name": "1",
                "event_family": {"id": 2, "name": "REZULTAT"},
                "model_id": 3,
                "model_name": "Model A",
                "value": 0.55,
                "outcome": 1,
            }],
            "odds": [{
                "id": 1,
                "match_id": 100,
                "bookmaker_id": 4,
                "bookmaker_name": "STS",
                "event_id": 1,
                "event_name": "1",
                "event_family": {"id": 2, "name": "REZULTAT"},
                "odds": 1.95,
            }],
            "stats": {
                "home_goals": 2,
                "away_goals": 1,
                "home_xg": 1.8,
                "away_xg": 1.1,
                "home_possession": 55,
                "away_possession": 45,
                "home_shots": 12,
                "away_shots": 8,
                "home_shots_on_goal": 5,
                "away_shots_on_goal": 3,
                "home_free_kicks": 6,
                "away_free_kicks": 8,
                "home_corners": 6,
                "away_corners": 4,
                "home_offsides": 2,
                "away_offsides": 1,
                "home_fouls": 11,
                "away_fouls": 14,
                "home_yellow_cards": 2,
                "away_yellow_cards": 3,
                "home_red_cards": 0,
                "away_red_cards": 1,
            },
            "hockey_stats": None,
            "hockey_boxscore": None,
            "hockey_lineups": None,
            "hockey_events": None,
            "basketball_lineups": None,
            "has_player_stats": False,
            "head_to_head": {
                "team_id": 10,
                "opponent_id": 20,
                "played": 0,
                "wins": 0,
                "draws": 0,
                "losses": 0,
                "goals_for": 0,
                "goals_conceded": 0,
                "btts_count": 0,
                "btts_percentage": 0.0,
                "avg_goals_per_match": 0.0,
                "meetings": [],
            },
            "home_team_history": [
                _season_match_point(
                    match_id=101,
                    team_fouls=11,
                    opponent_fouls=14,
                    total_fouls=25,
                ),
            ],
            "away_team_history": [
                _season_match_point(
                    match_id=102,
                    team_fouls=9,
                    opponent_fouls=13,
                    total_fouls=22,
                ),
            ],
            "boxscore": None,
            "model_assessments": [],
        }
        response = self.client.get("/matches/100/details")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["id"], 100)
        self.assertEqual(payload["home_team"]["name"], "Legia")
        self.assertEqual(len(payload["final_predictions"]), 1)
        self.assertIsNone(payload["hockey_lineups"])
        self.assertIsNone(payload["basketball_lineups"])
        home_history = payload["home_team_history"][0]
        self.assertEqual(home_history["team_fouls"], 11)
        self.assertEqual(home_history["opponent_fouls"], 14)
        self.assertEqual(home_history["total_fouls"], 25)
        away_history = payload["away_team_history"][0]
        self.assertEqual(away_history["team_fouls"], 9)
        self.assertEqual(away_history["opponent_fouls"], 13)
        self.assertEqual(away_history["total_fouls"], 22)
        self.assertEqual(payload["stats"]["home_goals"], 2)
        self.assertIsNone(payload["stats_by_period"])

    @patch("api.routers.matches.match_service.get_match_details")
    def test_get_match_details_returns_stats_by_period(
            self,
            mock_get_details: unittest.mock.MagicMock) -> None:
        full_stats = {
            "home_goals": 2,
            "away_goals": 1,
            "home_xg": 1.8,
            "away_xg": 1.1,
            "home_possession": 55,
            "away_possession": 45,
            "home_shots": 12,
            "away_shots": 8,
            "home_shots_on_goal": 5,
            "away_shots_on_goal": 3,
            "home_free_kicks": 6,
            "away_free_kicks": 8,
            "home_corners": 6,
            "away_corners": 4,
            "home_offsides": 2,
            "away_offsides": 1,
            "home_fouls": 11,
            "away_fouls": 14,
            "home_yellow_cards": 2,
            "away_yellow_cards": 3,
            "home_red_cards": 0,
            "away_red_cards": 1}
        first_half = dict(full_stats)
        first_half["home_goals"] = 1
        first_half["away_goals"] = 0
        mock_get_details.return_value = {
            "id": 100,
            "league_id": 1,
            "season_id": 12,
            "sport_id": 1,
            "round": 5,
            "round_label": "5",
            "game_date": datetime(2025, 3, 15, 18, 0),
            "home_team": {
                "id": 10,
                "name": "Legia",
                "shortcut": "LEG"},
            "away_team": {
                "id": 20,
                "name": "Lech",
                "shortcut": "LPO"},
            "home_goals": 2,
            "away_goals": 1,
            "result": "1",
            "is_played": True,
            "final_predictions": [],
            "odds": [],
            "stats": full_stats,
            "stats_by_period": {
                "full": full_stats,
                "first_half": first_half,
                "second_half": None,
                "extra_time": None},
            "hockey_stats": None,
            "hockey_boxscore": None,
            "hockey_lineups": None,
            "hockey_events": None,
            "basketball_lineups": None,
            "has_player_stats": False,
            "head_to_head": {
                "team_id": 10,
                "opponent_id": 20,
                "played": 0,
                "wins": 0,
                "draws": 0,
                "losses": 0,
                "goals_for": 0,
                "goals_conceded": 0,
                "btts_count": 0,
                "btts_percentage": 0.0,
                "avg_goals_per_match": 0.0,
                "meetings": []},
            "home_team_history": [],
            "away_team_history": [],
            "boxscore": None,
            "model_assessments": []}
        response = self.client.get("/matches/100/details")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["stats"]["home_goals"], 2)
        self.assertEqual(payload["stats_by_period"]["full"]["home_goals"], 2)
        self.assertEqual(
            payload["stats_by_period"]["first_half"]["home_goals"],
            1)
        self.assertIsNone(payload["stats_by_period"]["second_half"])
        self.assertIsNone(payload["stats_by_period"]["extra_time"])

    def test_invalid_match_id_is_rejected(self) -> None:
        response = self.client.get("/matches/0/details")
        self.assertEqual(response.status_code, 422)

    def test_invalid_model_ids_format_returns_400(self) -> None:
        response = self.client.get("/matches/100/details?model_ids=abc")
        self.assertEqual(response.status_code, 400)

    def test_invalid_match_period_returns_422(self) -> None:
        response = self.client.get(
            "/matches/100/details?match_period=half_time")
        self.assertEqual(response.status_code, 422)

    @patch("api.routers.matches.match_service.get_match_details")
    def test_get_match_details_passes_match_period(
            self,
            mock_get_details: unittest.mock.MagicMock) -> None:
        mock_get_details.return_value = {
            "id": 100,
            "league_id": 1,
            "season_id": 12,
            "sport_id": 1,
            "round": 5,
            "round_label": "5",
            "game_date": datetime(2025, 3, 15, 18, 0),
            "home_team": {
                "id": 10,
                "name": "Legia",
                "shortcut": "LEG"},
            "away_team": {
                "id": 20,
                "name": "Lech",
                "shortcut": "LPO"},
            "home_goals": 2,
            "away_goals": 1,
            "result": "1",
            "is_played": True,
            "final_predictions": [],
            "odds": [],
            "stats": None,
            "stats_by_period": {
                "full": None,
                "first_half": None,
                "second_half": None,
                "extra_time": None},
            "analysis_period": "second_half",
            "hockey_stats": None,
            "hockey_boxscore": None,
            "hockey_lineups": None,
            "hockey_events": None,
            "basketball_lineups": None,
            "has_player_stats": False,
            "head_to_head": {
                "team_id": 10,
                "opponent_id": 20,
                "played": 0,
                "wins": 0,
                "draws": 0,
                "losses": 0,
                "goals_for": 0,
                "goals_conceded": 0,
                "btts_count": 0,
                "btts_percentage": 0.0,
                "avg_goals_per_match": 0.0,
                "meetings": []},
            "home_team_history": [],
            "away_team_history": [],
            "boxscore": None,
            "model_assessments": []}
        response = self.client.get(
            "/matches/100/details?match_period=second_half")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["analysis_period"],
            "second_half")
        self.assertEqual(
            mock_get_details.call_args.kwargs["match_period"],
            FootballMatchPeriod.SECOND_HALF)


class TestDailyMatchesRouter(unittest.TestCase):
    """HTTP contract tests for GET /matches/daily."""

    def setUp(self) -> None:
        self.client = TestClient(create_app())

    def test_daily_requires_match_date(self) -> None:
        response = self.client.get("/matches/daily")
        self.assertEqual(response.status_code, 422)

    def test_daily_rejects_invalid_match_date(self) -> None:
        response = self.client.get("/matches/daily?match_date=not-a-date")
        self.assertEqual(response.status_code, 422)

    @patch(
        "api.routers.matches.match_service.get_daily_matches",
        return_value=[])
    def test_daily_returns_empty_list(
        self,
        mock_get_daily: unittest.mock.MagicMock) -> None:
        response = self.client.get("/matches/daily?match_date=2026-07-26")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["match_date"], "2026-07-26")
        self.assertEqual(payload["matches"], [])
        self.assertEqual(payload["total_count"], 0)
        mock_get_daily.assert_called_once_with(date(2026, 7, 26))

    @patch("api.routers.matches.match_service.get_daily_matches")
    def test_daily_returns_payload(
        self,
        mock_get_daily: unittest.mock.MagicMock) -> None:
        mock_get_daily.return_value = [{
            "id": 100,
            "league_id": 1,
            "season_id": 12,
            "round": 5,
            "round_label": "5",
            "game_date": datetime(2026, 7, 26, 15, 0),
            "home_team": {
                "id": 10,
                "name": "Legia",
                "shortcut": "LEG"
            },
            "away_team": {
                "id": 20,
                "name": "Lech",
                "shortcut": "LPO"
            },
            "home_goals": 2,
            "away_goals": 0,
            "result": "1",
            "is_played": True,
            "score_resolution": None,
            "league_name": "Ekstraklasa",
            "sport_id": 1,
            "sport_name": "Piłka nożna"
        }]
        response = self.client.get("/matches/daily?match_date=2026-07-26")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["match_date"], "2026-07-26")
        self.assertEqual(payload["total_count"], 1)
        match = payload["matches"][0]
        self.assertEqual(match["id"], 100)
        self.assertEqual(match["league_name"], "Ekstraklasa")
        self.assertEqual(match["sport_id"], 1)
        self.assertEqual(match["sport_name"], "Piłka nożna")
        self.assertEqual(match["home_team"]["name"], "Legia")
        self.assertTrue(match["is_played"])
        mock_get_daily.assert_called_once_with(date(2026, 7, 26))

    @patch(
        "api.routers.matches.match_service.get_daily_matches",
        side_effect=RuntimeError("db down"))
    def test_daily_returns_500_without_sql_details(
        self,
        _mock_get_daily: unittest.mock.MagicMock) -> None:
        response = self.client.get("/matches/daily?match_date=2026-07-26")
        self.assertEqual(response.status_code, 500)
        self.assertEqual(
            response.json()["detail"],
            "Failed to fetch daily matches")


class TestMatchSearchRouter(unittest.TestCase):
    """HTTP contract tests for GET /matches/search."""

    def setUp(self) -> None:
        self.client = TestClient(create_app())

    def test_search_requires_team_query(self) -> None:
        response = self.client.get("/matches/search")
        self.assertEqual(response.status_code, 422)

    def test_search_rejects_invalid_date_range(self) -> None:
        response = self.client.get(
            "/matches/search"
            "?team_a_query=Legia&date_from=2026-07-20&date_to=2026-07-10")
        self.assertEqual(response.status_code, 422)

    def test_search_rejects_page_size_above_max(self) -> None:
        response = self.client.get(
            "/matches/search?team_a_query=Legia&page_size=21")
        self.assertEqual(response.status_code, 422)

    @patch("api.routers.matches.match_service.search_matches")
    def test_search_returns_payload(
        self,
        mock_search: unittest.mock.MagicMock) -> None:
        mock_search.return_value = {
            "matches": [{
                "id": 119435,
                "league_id": 1,
                "season_id": 12,
                "round": 8,
                "round_label": "8",
                "game_date": datetime(2026, 7, 28, 18, 0),
                "home_team": {
                    "id": 10,
                    "name": "Górnik Zabrze",
                    "shortcut": "GOR"
                },
                "away_team": {
                    "id": 20,
                    "name": "Śląsk Wrocław",
                    "shortcut": "SLA"
                },
                "home_goals": None,
                "away_goals": None,
                "result": "0",
                "is_played": False,
                "score_resolution": None
            }],
            "total_count": 1,
            "filters_applied": {
                "team_a_id": 10,
                "team_b_id": 20,
                "team_a_query": "Górnik",
                "team_b_query": "Śląsk",
                "team_a_name": "Górnik Zabrze",
                "team_b_name": "Śląsk Wrocław",
                "sport_id": 1,
                "date_from": None,
                "date_to": None,
                "from_now": True,
                "played": False,
                "page_size": 10,
                "warnings": []
            }
        }
        response = self.client.get(
            "/matches/search"
            "?team_a_query=Górnik&team_b_query=Śląsk&sport_id=1&played=false")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total_count"], 1)
        self.assertEqual(payload["matches"][0]["id"], 119435)
        self.assertEqual(payload["filters_applied"]["team_a_id"], 10)
        mock_search.assert_called_once()

    @patch(
        "api.routers.matches.match_service.search_matches",
        return_value={
            "matches": [],
            "total_count": 0,
            "filters_applied": {
                "team_a_id": 10,
                "team_b_id": None,
                "team_a_query": "Legia",
                "team_b_query": None,
                "team_a_name": "Legia Warszawa",
                "team_b_name": None,
                "sport_id": None,
                "date_from": None,
                "date_to": None,
                "from_now": True,
                "played": None,
                "page_size": 10,
                "warnings": []
            }
        })
    def test_search_returns_empty_list(
        self,
        _mock_search: unittest.mock.MagicMock) -> None:
        response = self.client.get("/matches/search?team_a_query=Legia")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["matches"], [])
        self.assertEqual(payload["total_count"], 0)


class TestLeagueMatchesRouter(unittest.TestCase):
    """HTTP contract tests for league match schedule endpoint."""

    def setUp(self) -> None:
        self.client = TestClient(create_app())

    def test_league_matches_requires_season_id(self) -> None:
        response = self.client.get("/leagues/1/matches")
        self.assertEqual(response.status_code, 422)

    @patch(
        "api.routers.leagues.match_service.get_league_matches",
        return_value=None)
    def test_league_matches_returns_404_for_missing_league(
        self,
        _mock_get_matches: unittest.mock.MagicMock) -> None:
        response = self.client.get("/leagues/999999/matches?season_id=1")
        self.assertEqual(response.status_code, 404)

    @patch(
        "api.routers.leagues.match_service.get_league_matches",
        return_value=[])
    def test_league_matches_returns_empty_list(
        self,
        _mock_get_matches: unittest.mock.MagicMock) -> None:
        response = self.client.get("/leagues/1/matches?season_id=12")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["total_count"], 0)
        self.assertEqual(payload["matches"], [])

    def test_league_matches_rejects_invalid_date_range(self) -> None:
        response = self.client.get(
            "/leagues/1/matches"
            "?season_id=12&date_from=2025-06-10&date_to=2025-06-01")
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
