"""SQL queries for league standings data."""

from __future__ import annotations

from datetime import date

import pandas as pd

from backend.database import get_db_connection
from backend.repositories.date_window import game_date_window_sql


def fetch_league_results(
    league_id: int,
    season_id: int,
    date_from: date | None = None,
    date_to: date | None = None) -> pd.DataFrame:
    """Return played match results for standings calculation."""
    window_sql, window_params = game_date_window_sql(
        date_from,
        date_to,
        "m.game_date")
    query = f"""
        SELECT
            m.home_team AS home_team_id,
            m.away_team AS away_team_id,
            m.home_team_goals,
            m.away_team_goals,
            m.result
        FROM matches m
        WHERE m.league = %s
            AND m.season = %s
            AND m.result != '0'
            AND m.round < 900{window_sql}
    """
    params = (league_id, season_id) + window_params
    with get_db_connection() as conn:
        return pd.read_sql(
            query,
            conn,
            params=params)


def fetch_teams_in_season(
    league_id: int,
    season_id: int,
    date_from: date | None = None,
    date_to: date | None = None) -> pd.DataFrame:
    """Return distinct teams participating in a league season."""
    window_sql, window_params = game_date_window_sql(
        date_from,
        date_to,
        "m.game_date")
    query = f"""
        SELECT team_id, team_name
        FROM (
            SELECT DISTINCT
                m.home_team AS team_id,
                t.name AS team_name
            FROM matches m
            JOIN teams t ON m.home_team = t.id
            WHERE m.league = %s AND m.season = %s{window_sql}
            UNION
            SELECT DISTINCT
                m.away_team AS team_id,
                t.name AS team_name
            FROM matches m
            JOIN teams t ON m.away_team = t.id
            WHERE m.league = %s AND m.season = %s{window_sql}
        ) AS season_teams
        ORDER BY team_name
    """
    params = (
        (league_id, season_id)
        + window_params
        + (league_id, season_id)
        + window_params)
    with get_db_connection() as conn:
        return pd.read_sql(
            query,
            conn,
            params=params)
