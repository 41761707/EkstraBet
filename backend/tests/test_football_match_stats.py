"""Unit tests for football half-stat mapping."""

from __future__ import annotations

import unittest

import pandas as pd

from backend.sports.football.match_stats import (
    map_football_half_stats,
    map_football_period_stats_row)


def _period_row(**overrides: object) -> pd.Series:
    row = {
        "match_id": 128877,
        "period": 1,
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
    return pd.Series(row)


def _empty_period_row(period: int) -> pd.Series:
    empty_metrics = {
        "home_team_goals": None,
        "away_team_goals": None,
        "home_team_xg": None,
        "away_team_xg": None,
        "home_team_bp": None,
        "away_team_bp": None,
        "home_team_sc": None,
        "away_team_sc": None,
        "home_team_sog": None,
        "away_team_sog": None,
        "home_team_fk": None,
        "away_team_fk": None,
        "home_team_ck": None,
        "away_team_ck": None,
        "home_team_off": None,
        "away_team_off": None,
        "home_team_fouls": None,
        "away_team_fouls": None,
        "home_team_yc": None,
        "away_team_yc": None,
        "home_team_rc": None,
        "away_team_rc": None}
    return _period_row(period=period, **empty_metrics)


class TestMapFootballPeriodStatsRow(unittest.TestCase):
    """Zero stays zero; a fully empty period maps to None."""

    def test_maps_first_half_metrics(self) -> None:
        mapped = map_football_period_stats_row(_period_row(period=1))

        self.assertIsNotNone(mapped)
        assert mapped is not None
        self.assertEqual(mapped["home_goals"], 1)
        self.assertEqual(mapped["away_goals"], 0)
        self.assertEqual(mapped["home_xg"], 0.8)
        self.assertEqual(mapped["home_possession"], 55)
        self.assertEqual(mapped["away_corners"], 1)

    def test_maps_second_half_and_extra_time_rows(self) -> None:
        second_half = map_football_period_stats_row(
            _period_row(period=2, home_team_goals=2, away_team_goals=1))
        extra_time = map_football_period_stats_row(
            _period_row(period=3, home_team_goals=1, away_team_goals=0))

        self.assertIsNotNone(second_half)
        self.assertIsNotNone(extra_time)
        assert second_half is not None
        assert extra_time is not None
        self.assertEqual(second_half["home_goals"], 2)
        self.assertEqual(extra_time["home_goals"], 1)

    def test_keeps_partial_nulls(self) -> None:
        mapped = map_football_period_stats_row(_period_row(
            home_team_xg=None,
            away_team_xg=float("nan"),
            home_team_yc=None,
            away_team_rc=None))

        self.assertIsNotNone(mapped)
        assert mapped is not None
        self.assertEqual(mapped["home_goals"], 1)
        self.assertIsNone(mapped["home_xg"])
        self.assertIsNone(mapped["away_xg"])
        self.assertIsNone(mapped["home_yellow_cards"])
        self.assertIsNone(mapped["away_red_cards"])
        self.assertEqual(mapped["home_shots"], 7)

    def test_keeps_all_zero_metrics(self) -> None:
        mapped = map_football_period_stats_row(_period_row(
            home_team_goals=0,
            away_team_goals=0,
            home_team_xg=0.0,
            away_team_xg=0.0,
            home_team_bp=0,
            away_team_bp=0,
            home_team_sc=0,
            away_team_sc=0,
            home_team_sog=0,
            away_team_sog=0,
            home_team_fk=0,
            away_team_fk=0,
            home_team_ck=0,
            away_team_ck=0,
            home_team_off=0,
            away_team_off=0,
            home_team_fouls=0,
            away_team_fouls=0,
            home_team_yc=0,
            away_team_yc=0,
            home_team_rc=0,
            away_team_rc=0))

        self.assertIsNotNone(mapped)
        assert mapped is not None
        self.assertEqual(mapped["home_goals"], 0)
        self.assertEqual(mapped["away_xg"], 0.0)
        self.assertEqual(mapped["home_red_cards"], 0)
        self.assertEqual(mapped["away_corners"], 0)

    def test_returns_none_for_completely_empty_period(self) -> None:
        self.assertIsNone(
            map_football_period_stats_row(_empty_period_row(1)))
        nan_row = _empty_period_row(2)
        for column in nan_row.index:
            if column not in {"match_id", "period"}:
                nan_row[column] = float("nan")
        self.assertIsNone(map_football_period_stats_row(nan_row))


class TestMapFootballHalfStats(unittest.TestCase):
    """Fetched rows land on first_half, second_half and extra_time."""

    def test_maps_periods_one_two_and_three(self) -> None:
        frame = pd.DataFrame([
            _period_row(period=1, home_team_goals=1).to_dict(),
            _period_row(period=2, home_team_goals=2).to_dict(),
            _period_row(period=3, home_team_goals=0).to_dict()])

        mapped = map_football_half_stats(frame)

        self.assertEqual(mapped["first_half"]["home_goals"], 1)
        self.assertEqual(mapped["second_half"]["home_goals"], 2)
        self.assertEqual(mapped["extra_time"]["home_goals"], 0)

    def test_empty_frame_leaves_all_periods_missing(self) -> None:
        mapped = map_football_half_stats(pd.DataFrame())

        self.assertIsNone(mapped["first_half"])
        self.assertIsNone(mapped["second_half"])
        self.assertIsNone(mapped["extra_time"])

    def test_empty_period_row_maps_to_none(self) -> None:
        frame = pd.DataFrame([
            _period_row(period=1).to_dict(),
            _empty_period_row(2).to_dict()])

        mapped = map_football_half_stats(frame)

        self.assertIsNotNone(mapped["first_half"])
        self.assertIsNone(mapped["second_half"])
        self.assertIsNone(mapped["extra_time"])


if __name__ == "__main__":
    unittest.main()
