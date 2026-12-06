"""API tests for the league player scoring endpoint."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

os.environ.setdefault("DB_PASSWORD", "test-db-password")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-unit-tests-only")
os.environ.setdefault("AUTH_ENABLED", "false")

from api.main import create_app
from backend.services.league_player_scoring_service import (
    LeaguePlayerScoringUnavailableError)


class TestLeaguePlayerScoringRouter(unittest.TestCase):
    """HTTP contract tests for league player scoring."""

    def setUp(self) -> None:
        self.client = TestClient(create_app())

    def test_player_scoring_requires_season_id(self) -> None:
        response = self.client.get("/leagues/1/player-scoring")
        self.assertEqual(response.status_code, 422)

    @patch(
        "api.routers.leagues.league_player_scoring_service"
        ".get_league_player_scoring",
        return_value=None)
    def test_player_scoring_returns_404_for_missing_league(
            self,
            _mock_get: unittest.mock.MagicMock) -> None:
        response = self.client.get("/leagues/999999/player-scoring?season_id=1")
        self.assertEqual(response.status_code, 404)

    @patch(
        "api.routers.leagues.league_player_scoring_service"
        ".get_league_player_scoring")
    def test_player_scoring_returns_400_when_unavailable(
            self,
            mock_get: unittest.mock.MagicMock) -> None:
        mock_get.side_effect = LeaguePlayerScoringUnavailableError(
            "Player scoring is not available for this league")
        response = self.client.get("/leagues/1/player-scoring?season_id=1")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Player scoring is not available for this league")

    @patch(
        "api.routers.leagues.league_player_scoring_service"
        ".get_league_player_scoring")
    def test_player_scoring_returns_one_row(
            self,
            mock_get: unittest.mock.MagicMock) -> None:
        mock_get.return_value = {
            "league_id": 1,
            "season_id": 13,
            "sport_id": 1,
            "total_count": 1,
            "rows": [{
                "player_id": 10,
                "player_name": "Jan Nowak",
                "team_id": 4,
                "team_name": "Legia",
                "goals": 12,
                "assists": 3,
                "points": 15}]}
        response = self.client.get("/leagues/1/player-scoring?season_id=13")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["rows"][0]["goals"], 12)
        self.assertEqual(body["rows"][0]["assists"], 3)
        self.assertEqual(body["rows"][0]["points"], 15)
