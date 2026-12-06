"""Choose a league scoring query and map rows for the API."""

from __future__ import annotations

from typing import Any

import pandas as pd

from backend.repositories import league_repository
from backend.repositories.league_player_scoring_repository import (
    fetch_football_player_scoring)
from backend.repositories.league_player_scoring_repository import (
    fetch_hockey_player_scoring)
from backend.repositories.sport_league_repository import REGULAR_SEASON_ROUND

# 1 to piłka, 2 to hokej.
FOOTBALL_SPORT_ID = 1
HOCKEY_SPORT_ID = 2
_UNAVAILABLE = "Player scoring is not available for this league"


class LeaguePlayerScoringUnavailableError(Exception):
    """League exists but scoring classification is not offered."""


def get_league_player_scoring(
        league_id: int,
        season_id: int,
        phase: int | None) -> dict[str, Any] | None:
    """Return season scoring rows, or None when the league is missing."""
    frame = league_repository.fetch_league_by_id(league_id)
    if frame.empty:
        return None
    sport_id = _sport_id(frame.iloc[0])
    stats = _load_stats(
        league_id,
        season_id,
        phase,
        sport_id,
        frame.iloc[0].get("has_player_stats"))
    rows = _map_rows(stats)
    return {
        "league_id": league_id,
        "season_id": season_id,
        "sport_id": sport_id,
        "rows": rows,
        "total_count": len(rows)}


def _sport_id(row: pd.Series) -> int:
    if pd.isna(row.get("sport_id")):
        raise LeaguePlayerScoringUnavailableError(_UNAVAILABLE)
    return int(row["sport_id"])


def _load_stats(
        league_id: int,
        season_id: int,
        phase: int | None,
        sport_id: int,
        has_player_stats: object) -> pd.DataFrame:
    if sport_id == FOOTBALL_SPORT_ID:
        if not _flag_enabled(has_player_stats):
            raise LeaguePlayerScoringUnavailableError(_UNAVAILABLE)
        return fetch_football_player_scoring(league_id, season_id)
    if sport_id == HOCKEY_SPORT_ID:
        # Brak fazy na hokeju znaczy sezon zasadniczy.
        hockey_phase = REGULAR_SEASON_ROUND if phase is None else phase
        return fetch_hockey_player_scoring(
            league_id,
            season_id,
            hockey_phase)
    raise LeaguePlayerScoringUnavailableError(_UNAVAILABLE)


def _flag_enabled(value: object) -> bool:
    if value is None or pd.isna(value):
        return False
    return bool(int(value))


def _map_rows(frame: pd.DataFrame) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        goals = int(row["goals"])
        assists = int(row["assists"])
        rows.append({
            "player_id": int(row["player_id"]),
            "player_name": str(row["player_name"]),
            "team_id": int(row["team_id"]),
            "team_name": str(row["team_name"]),
            "goals": goals,
            "assists": assists,
            "points": goals + assists})
    return rows
