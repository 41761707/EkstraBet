"""Season scoring totals for one football or hockey league."""

from __future__ import annotations

import pandas as pd

from backend.database import get_db_connection

# Sezon zasadniczy hokeja. Inna faza znaczy play-off (kolejka inna niż 100).
REGULAR_SEASON_ROUND = 100
_UNPLAYED_RESULT = "0"
_SCORING_COLUMNS = [
    "player_id",
    "player_name",
    "team_id",
    "team_name",
    "goals",
    "assists",
    "points"]


def fetch_football_player_scoring(
        league_id: int,
        season_id: int) -> pd.DataFrame:
    """Sum football goals and assists for played matches in one league."""
    query = _classification_query("football_player_stats", "fps", "")
    scope = (league_id, season_id, _UNPLAYED_RESULT)
    frame = _read_sql(query, scope + scope)
    return frame.reindex(columns=_SCORING_COLUMNS)


def fetch_hockey_player_scoring(
        league_id: int,
        season_id: int,
        phase: int | None) -> pd.DataFrame:
    """Sum hockey goals and assists, optionally split by season phase."""
    round_sql, round_params = _hockey_round_sql(phase)
    query = _classification_query(
        "hockey_match_player_stats",
        "hps",
        round_sql)
    scope = (league_id, season_id, _UNPLAYED_RESULT, *round_params)
    frame = _read_sql(query, scope + scope)
    return frame.reindex(columns=_SCORING_COLUMNS)


def _hockey_round_sql(phase: int | None) -> tuple[str, list[object]]:
    """Build the same round filter as sport league matches."""
    if phase is None:
        return "", []
    if phase == REGULAR_SEASON_ROUND:
        return " AND m.round = %s", [REGULAR_SEASON_ROUND]
    # Play-off to każda kolejka poza sezonem zasadniczym, nie numer 200.
    return " AND m.round != %s", [REGULAR_SEASON_ROUND]


def _classification_query(table: str, alias: str, round_sql: str) -> str:
    """Return scoring SQL. Table and alias come from this module only."""
    # latest_rank, nie row_number: w MySQL 8 to słowo zarezerwowane i SQL pada
    goals = _non_negative(alias, "goals")
    assists = _non_negative(alias, "assists")
    where = (
        "m.league = %s "
        "AND m.season = %s "
        "AND m.result <> %s"
        f"{round_sql}")
    return f"""
        SELECT
            sums.player_id,
            sums.player_name,
            latest.team_id,
            t.name AS team_name,
            sums.goals,
            sums.assists,
            sums.goals + sums.assists AS points
        FROM (
            SELECT
                p.id AS player_id,
                p.common_name AS player_name,
                SUM({goals}) AS goals,
                SUM({assists}) AS assists
            FROM {table} {alias}
            JOIN matches m ON m.id = {alias}.match_id
            JOIN players p ON p.id = {alias}.player_id
            WHERE {where}
                AND p.common_name IS NOT NULL
                AND p.common_name <> ''
            GROUP BY p.id, p.common_name
            HAVING goals + assists > 0
        ) sums
        JOIN (
            SELECT player_id, team_id
            FROM (
                SELECT
                    {alias}.player_id,
                    {alias}.team_id,
                    ROW_NUMBER() OVER (
                        PARTITION BY {alias}.player_id
                        ORDER BY m.game_date DESC, m.id DESC
                    ) AS latest_rank
                FROM {table} {alias}
                JOIN matches m ON m.id = {alias}.match_id
                WHERE {where}
            ) numbered
            WHERE numbered.latest_rank = 1
        ) latest ON latest.player_id = sums.player_id
        JOIN teams t ON t.id = latest.team_id
    """


def _non_negative(alias: str, column: str) -> str:
    """Treat missing and sentinel negatives as zero."""
    return (
        f"CASE WHEN {alias}.{column} IS NULL "
        f"OR {alias}.{column} < 0 THEN 0 "
        f"ELSE {alias}.{column} END")


def _read_sql(query: str, params: tuple[object, ...]) -> pd.DataFrame:
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=params)
