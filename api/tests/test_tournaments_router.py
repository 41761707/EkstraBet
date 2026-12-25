"""API tests for the league tournaments endpoint."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

os.environ.setdefault("DB_PASSWORD", "test-db-password")
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-unit-tests-only")
os.environ.setdefault("AUTH_ENABLED", "false")

from api.main import create_app
from backend.services.season_tournament import UnknownTournamentError


class TestTournamentsRouter(unittest.TestCase):
    """HTTP contract tests. The service is mocked, so no database."""

    def setUp(self) -> None:
        self.client = TestClient(create_app())

    def test_tournaments_requires_season_id(self) -> None:
        response = self.client.get("/leagues/33/tournaments")
        self.assertEqual(response.status_code, 422)

    @patch(
        "api.routers.leagues.get_season_tournaments",
        return_value=None)
    def test_tournaments_returns_404_for_missing_league(
            self,
            _mock_get: unittest.mock.MagicMock) -> None:
        response = self.client.get(
            "/leagues/999999/tournaments?season_id=12")
        self.assertEqual(response.status_code, 404)

    @patch("api.routers.leagues.get_season_tournaments")
    def test_tournaments_returns_split_options(
            self,
            mock_get: unittest.mock.MagicMock) -> None:
        mock_get.return_value = {
            "league_id": 33,
            "season_id": 12,
            "tournaments": [
                {"key": "apertura", "label": "Apertura"},
                {"key": "clausura", "label": "Clausura"}
            ],
            "default_tournament": "clausura"
        }
        response = self.client.get("/leagues/33/tournaments?season_id=12")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["default_tournament"], "clausura")
        self.assertEqual(len(payload["tournaments"]), 2)

    @patch(
        "api.routers.leagues.league_service.get_league_rounds",
        side_effect=UnknownTournamentError(
            "Tournament apertura is not available"))
    def test_rounds_rejects_unavailable_tournament(
            self,
            _mock_rounds: unittest.mock.MagicMock) -> None:
        response = self.client.get(
            "/leagues/1/rounds/12?tournament=apertura")
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
