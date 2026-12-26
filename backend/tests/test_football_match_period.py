"""Unit tests for football match period parsing and DB mapping."""

from __future__ import annotations

import unittest

from backend.sports.football.match_period import (
    FootballMatchPeriod,
    football_match_period_db_value,
    football_match_period_from_db,
    parse_football_match_period)


class TestParseFootballMatchPeriod(unittest.TestCase):
    """API values map to the enum; unknown values are rejected."""

    def test_missing_value_defaults_to_full(self) -> None:
        self.assertEqual(
            parse_football_match_period(None),
            FootballMatchPeriod.FULL)
        self.assertEqual(
            parse_football_match_period(""),
            FootballMatchPeriod.FULL)

    def test_accepts_known_api_values(self) -> None:
        self.assertEqual(
            parse_football_match_period("full"),
            FootballMatchPeriod.FULL)
        self.assertEqual(
            parse_football_match_period("first_half"),
            FootballMatchPeriod.FIRST_HALF)
        self.assertEqual(
            parse_football_match_period("second_half"),
            FootballMatchPeriod.SECOND_HALF)
        self.assertEqual(
            parse_football_match_period("extra_time"),
            FootballMatchPeriod.EXTRA_TIME)
        self.assertEqual(
            parse_football_match_period(FootballMatchPeriod.FIRST_HALF),
            FootballMatchPeriod.FIRST_HALF)

    def test_rejects_unknown_enum_values(self) -> None:
        for raw_value in ("1", "half", "penalties", "FULL", "first-half"):
            with self.subTest(raw_value=raw_value):
                with self.assertRaises(ValueError):
                    parse_football_match_period(raw_value)


class TestFootballMatchPeriodDbMapping(unittest.TestCase):
    """Enum values map to stored period numbers 1/2/3."""

    def test_maps_half_periods_to_db_numbers(self) -> None:
        self.assertIsNone(
            football_match_period_db_value(FootballMatchPeriod.FULL))
        self.assertEqual(
            football_match_period_db_value(FootballMatchPeriod.FIRST_HALF),
            1)
        self.assertEqual(
            football_match_period_db_value(FootballMatchPeriod.SECOND_HALF),
            2)
        self.assertEqual(
            football_match_period_db_value(FootballMatchPeriod.EXTRA_TIME),
            3)

    def test_maps_db_numbers_back_to_enum(self) -> None:
        self.assertEqual(
            football_match_period_from_db(1),
            FootballMatchPeriod.FIRST_HALF)
        self.assertEqual(
            football_match_period_from_db(2),
            FootballMatchPeriod.SECOND_HALF)
        self.assertEqual(
            football_match_period_from_db(3),
            FootballMatchPeriod.EXTRA_TIME)
        self.assertIsNone(football_match_period_from_db(0))
        self.assertIsNone(football_match_period_from_db(4))


if __name__ == "__main__":
    unittest.main()
