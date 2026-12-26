"""Map football period rows onto the MatchBasicStats field names."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.sports.football.match_period import (
    FootballMatchPeriod,
    football_match_period_from_db)


_PERIOD_STAT_KEYS = (
    "home_goals",
    "away_goals",
    "home_xg",
    "away_xg",
    "home_possession",
    "away_possession",
    "home_shots",
    "away_shots",
    "home_shots_on_goal",
    "away_shots_on_goal",
    "home_free_kicks",
    "away_free_kicks",
    "home_corners",
    "away_corners",
    "home_offsides",
    "away_offsides",
    "home_fouls",
    "away_fouls",
    "home_yellow_cards",
    "away_yellow_cards",
    "home_red_cards",
    "away_red_cards")


def _optional_int(value: object) -> int | None:
    """Convert nullable numeric values to integers."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    return int(value)


def _optional_float(value: object) -> float | None:
    """Convert nullable numeric values to floats."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    return float(value)


def map_football_period_stats_row(
        row: pd.Series) -> dict[str, Any] | None:
    """Map one half-stat row, or None when every metric is missing."""
    mapped = {
        "home_goals": _optional_int(row.get("home_team_goals")),
        "away_goals": _optional_int(row.get("away_team_goals")),
        "home_xg": _optional_float(row.get("home_team_xg")),
        "away_xg": _optional_float(row.get("away_team_xg")),
        "home_possession": _optional_int(row.get("home_team_bp")),
        "away_possession": _optional_int(row.get("away_team_bp")),
        "home_shots": _optional_int(row.get("home_team_sc")),
        "away_shots": _optional_int(row.get("away_team_sc")),
        "home_shots_on_goal": _optional_int(row.get("home_team_sog")),
        "away_shots_on_goal": _optional_int(row.get("away_team_sog")),
        "home_free_kicks": _optional_int(row.get("home_team_fk")),
        "away_free_kicks": _optional_int(row.get("away_team_fk")),
        "home_corners": _optional_int(row.get("home_team_ck")),
        "away_corners": _optional_int(row.get("away_team_ck")),
        "home_offsides": _optional_int(row.get("home_team_off")),
        "away_offsides": _optional_int(row.get("away_team_off")),
        "home_fouls": _optional_int(row.get("home_team_fouls")),
        "away_fouls": _optional_int(row.get("away_team_fouls")),
        "home_yellow_cards": _optional_int(row.get("home_team_yc")),
        "away_yellow_cards": _optional_int(row.get("away_team_yc")),
        "home_red_cards": _optional_int(row.get("home_team_rc")),
        "away_red_cards": _optional_int(row.get("away_team_rc"))}
    # zero zostaje zerem; None tylko gdy cały okres jest pusty
    if all(mapped[key] is None for key in _PERIOD_STAT_KEYS):
        return None
    return mapped


def map_football_half_stats(
        frame: pd.DataFrame) -> dict[str, dict[str, Any] | None]:
    """Map fetched half-stat rows to first_half, second_half and extra_time."""
    mapped: dict[str, dict[str, Any] | None] = {
        FootballMatchPeriod.FIRST_HALF.value: None,
        FootballMatchPeriod.SECOND_HALF.value: None,
        FootballMatchPeriod.EXTRA_TIME.value: None}
    if frame.empty:
        return mapped
    for _, row in frame.iterrows():
        period_number = _optional_int(row.get("period"))
        if period_number is None:
            continue
        period = football_match_period_from_db(period_number)
        if period is None:
            continue
        mapped[period.value] = map_football_period_stats_row(row)
    return mapped
