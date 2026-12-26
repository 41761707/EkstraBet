"""Unit tests for team history queries."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

from backend.repositories import team_repository
from backend.sports.football.match_period import FootballMatchPeriod


class TestFetchTeamPlayedMatches(unittest.TestCase):
    """Verify full-match compatibility and period joins."""

    def _mock_connection(self, mock_get_conn: MagicMock) -> None:
        mock_conn = MagicMock()
        mock_cm = MagicMock()
        mock_cm.__enter__.return_value = mock_conn
        mock_cm.__exit__.return_value = False
        mock_get_conn.return_value = mock_cm

    @patch("backend.repositories.team_repository.pd.read_sql")
    @patch("backend.repositories.team_repository.get_db_connection")
    def test_default_full_query_keeps_matches_columns(
        self,
        mock_get_conn: MagicMock,
        mock_read_sql: MagicMock) -> None:
        self._mock_connection(mock_get_conn)
        mock_read_sql.return_value = pd.DataFrame()

        frame = team_repository.fetch_team_played_matches(
            team_id=10,
            season_id=12,
            league_id=1)

        self.assertTrue(frame.empty)
        args = mock_read_sql.call_args
        query = args.args[0]
        self.assertIn("m.home_team_goals", query)
        self.assertIn("m.away_team_rc", query)
        self.assertNotIn("football_match_half_stats", query)
        self.assertNotIn("fmhs.", query)
        self.assertIn("hma.OT AS hma_ot", query)
        self.assertEqual(args.kwargs["params"], (10, 10, 12, 1))

    @patch("backend.repositories.team_repository.pd.read_sql")
    @patch("backend.repositories.team_repository.get_db_connection")
    def test_half_period_joins_one_period_and_aliases_home_away(
        self,
        mock_get_conn: MagicMock,
        mock_read_sql: MagicMock) -> None:
        self._mock_connection(mock_get_conn)
        mock_read_sql.return_value = pd.DataFrame()
        period_cases = (
            (FootballMatchPeriod.FIRST_HALF, 1),
            (FootballMatchPeriod.SECOND_HALF, 2),
            (FootballMatchPeriod.EXTRA_TIME, 3))

        for match_period, db_period in period_cases:
            with self.subTest(match_period=match_period):
                team_repository.fetch_team_played_matches(
                    team_id=10,
                    match_period=match_period)
                args = mock_read_sql.call_args
                query = args.args[0]
                self.assertIn(
                    "INNER JOIN football_match_half_stats fmhs",
                    query)
                self.assertNotIn(
                    "LEFT JOIN football_match_half_stats",
                    query)
                self.assertIn("fmhs.period = %s", query)
                self.assertNotIn(f"fmhs.period = {db_period}", query)
                self.assertIn("fmhs.home_team_goals", query)
                self.assertIn("fmhs.away_team_goals", query)
                self.assertIn("fmhs.home_team_fouls", query)
                self.assertIn("fmhs.away_team_fouls", query)
                self.assertNotIn("m.home_team_goals", query)
                self.assertNotIn("COALESCE", query)
                self.assertIn("m.result", query)
                self.assertIn("hma.OT AS hma_ot", query)
                self.assertEqual(
                    args.kwargs["params"],
                    (10, 10, db_period))

    @patch("backend.repositories.team_repository.pd.read_sql")
    @patch("backend.repositories.team_repository.get_db_connection")
    def test_head_to_head_query_stays_full_match(
        self,
        mock_get_conn: MagicMock,
        mock_read_sql: MagicMock) -> None:
        self._mock_connection(mock_get_conn)
        mock_read_sql.return_value = pd.DataFrame()

        team_repository.fetch_head_to_head_matches(10, 20)

        query = mock_read_sql.call_args.args[0]
        self.assertIn("m.home_team_goals", query)
        self.assertNotIn("football_match_half_stats", query)
        self.assertEqual(
            mock_read_sql.call_args.kwargs["params"],
            (10, 20, 20, 10, 5))

    @patch("backend.repositories.team_repository.pd.read_sql")
    @patch("backend.repositories.team_repository.get_db_connection")
    def test_head_to_head_period_joins_half_goals(
        self,
        mock_get_conn: MagicMock,
        mock_read_sql: MagicMock) -> None:
        self._mock_connection(mock_get_conn)
        mock_read_sql.return_value = pd.DataFrame()
        period_cases = (
            (FootballMatchPeriod.FIRST_HALF, 1),
            (FootballMatchPeriod.SECOND_HALF, 2),
            (FootballMatchPeriod.EXTRA_TIME, 3))

        for match_period, db_period in period_cases:
            with self.subTest(match_period=match_period):
                team_repository.fetch_head_to_head_matches(
                    10,
                    20,
                    match_period=match_period)
                args = mock_read_sql.call_args
                query = args.args[0]
                self.assertIn(
                    "INNER JOIN football_match_half_stats fmhs",
                    query)
                self.assertIn("fmhs.period = %s", query)
                self.assertIn("fmhs.home_team_goals", query)
                self.assertIn("fmhs.away_team_goals", query)
                self.assertNotIn("m.home_team_goals", query)
                self.assertNotIn("fsr.OT AS fsr_ot", query)
                self.assertEqual(
                    args.kwargs["params"],
                    (10, 20, 20, 10, db_period, 5))


if __name__ == "__main__":
    unittest.main()
