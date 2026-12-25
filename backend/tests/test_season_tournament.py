"""Unit tests for Apertura and Clausura detection."""

from __future__ import annotations

import unittest
from datetime import date
from unittest.mock import patch

import pandas as pd

from backend.services.season_tournament import MatchStamp
from backend.services.season_tournament import TOURNAMENT_APERTURA
from backend.services.season_tournament import TOURNAMENT_CLAUSURA
from backend.services.season_tournament import UnknownTournamentError
from backend.services.season_tournament import clausura_start_date
from backend.services.season_tournament import default_tournament
from backend.services.season_tournament import get_season_tournaments
from backend.services.season_tournament import resolve_tournament_window
from backend.services.season_tournament import stamps_from_frame
from backend.services.season_tournament import tournament_date_window


def _stamp(
        match_id: int,
        round_number: int,
        game_date: date) -> MatchStamp:
    return MatchStamp(
        match_id=match_id,
        round_number=round_number,
        game_date=game_date)


_SPLIT_STAMPS = [
    _stamp(1, 1, date(2026, 1, 22)),
    _stamp(2, 16, date(2026, 4, 20)),
    _stamp(3, 970, date(2026, 5, 24)),
    _stamp(4, 1, date(2026, 7, 24)),
    _stamp(5, 16, date(2026, 11, 10)),
    _stamp(6, 970, date(2026, 12, 12))
]


class TestClausuraStartDate(unittest.TestCase):
    """The restart is round 1 after a knockout match."""

    def test_single_opening_round_is_not_split(self) -> None:
        stamps = [
            _stamp(1, 1, date(2024, 1, 20)),
            _stamp(2, 970, date(2024, 5, 12))
        ]
        self.assertIsNone(clausura_start_date(stamps))

    def test_postponed_opening_before_playoffs_is_not_split(self) -> None:
        stamps = [
            _stamp(1, 1, date(2025, 7, 12)),
            _stamp(2, 1, date(2025, 9, 3)),
            _stamp(3, 16, date(2025, 11, 8)),
            _stamp(4, 970, date(2025, 12, 14))
        ]
        self.assertIsNone(clausura_start_date(stamps))

    def test_opening_round_after_playoffs_starts_clausura(self) -> None:
        self.assertEqual(
            clausura_start_date(_SPLIT_STAMPS),
            date(2026, 7, 24))

    def test_apertura_window_ends_the_day_before_restart(self) -> None:
        date_from, date_to = tournament_date_window(
            date(2026, 7, 24),
            TOURNAMENT_APERTURA)
        self.assertIsNone(date_from)
        self.assertEqual(date_to, date(2026, 7, 23))

    def test_clausura_window_starts_on_restart_date(self) -> None:
        date_from, date_to = tournament_date_window(
            date(2026, 7, 24),
            TOURNAMENT_CLAUSURA)
        self.assertEqual(date_from, date(2026, 7, 24))
        self.assertIsNone(date_to)

    def test_default_is_the_tournament_of_the_latest_match(self) -> None:
        self.assertEqual(
            default_tournament(_SPLIT_STAMPS, date(2026, 7, 24)),
            TOURNAMENT_CLAUSURA)
        early = _SPLIT_STAMPS[:4]
        self.assertEqual(
            default_tournament(early, date(2026, 7, 24)),
            TOURNAMENT_CLAUSURA)
        before_restart = _SPLIT_STAMPS[:3]
        self.assertEqual(
            default_tournament(before_restart, date(2026, 7, 24)),
            TOURNAMENT_APERTURA)


class TestResolveTournamentWindow(unittest.TestCase):
    """Window resolution talks to the calendar read, not SQL text."""

    def test_omitted_tournament_leaves_the_season_unfiltered(self) -> None:
        self.assertEqual(
            resolve_tournament_window(33, 12, None),
            (None, None))

    @patch(
        "backend.services.season_tournament.load_season_stamps",
        return_value=_SPLIT_STAMPS)
    def test_requested_half_returns_its_window(
            self,
            _mock_stamps: unittest.mock.MagicMock) -> None:
        self.assertEqual(
            resolve_tournament_window(33, 12, TOURNAMENT_APERTURA),
            (None, date(2026, 7, 23)))
        self.assertEqual(
            resolve_tournament_window(33, 12, TOURNAMENT_CLAUSURA),
            (date(2026, 7, 24), None))

    @patch(
        "backend.services.season_tournament.load_season_stamps",
        return_value=[_stamp(1, 1, date(2025, 8, 1))])
    def test_tournament_on_unsplit_season_is_rejected(
            self,
            _mock_stamps: unittest.mock.MagicMock) -> None:
        with self.assertRaises(UnknownTournamentError):
            resolve_tournament_window(1, 12, TOURNAMENT_APERTURA)

    @patch(
        "backend.services.season_tournament.league_repository.league_exists",
        return_value=True)
    @patch(
        "backend.services.season_tournament.load_season_stamps",
        return_value=_SPLIT_STAMPS)
    def test_split_season_lists_both_tournaments(
            self,
            _mock_stamps: unittest.mock.MagicMock,
            _mock_exists: unittest.mock.MagicMock) -> None:
        payload = get_season_tournaments(33, 12)
        assert payload is not None
        self.assertEqual(
            [item["key"] for item in payload["tournaments"]],
            [TOURNAMENT_APERTURA, TOURNAMENT_CLAUSURA])
        self.assertEqual(
            payload["default_tournament"],
            TOURNAMENT_CLAUSURA)

    @patch(
        "backend.services.season_tournament.league_repository.league_exists",
        return_value=False)
    def test_missing_league_returns_none(
            self,
            _mock_exists: unittest.mock.MagicMock) -> None:
        self.assertIsNone(get_season_tournaments(999999, 12))


class TestSeasonTournamentFrame(unittest.TestCase):
    """Undated rows stay out of the detection calendar."""

    def test_null_dates_are_skipped(self) -> None:
        frame = pd.DataFrame([
            {
                "match_id": 1,
                "round_number": 1,
                "game_date": None
            },
            {
                "match_id": 2,
                "round_number": 1,
                "game_date": date(2026, 1, 22)
            }
        ])
        stamps = stamps_from_frame(frame)
        self.assertEqual(len(stamps), 1)
        self.assertEqual(stamps[0].match_id, 2)


if __name__ == "__main__":
    unittest.main()
