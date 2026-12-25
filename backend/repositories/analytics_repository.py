"""SQL queries for model analytics and statistics."""

from __future__ import annotations
from datetime import date
import pandas as pd
from backend.database import get_db_connection
from backend.repositories.date_window import game_date_window_sql

#TODO: Get those values from the database
RESULT_EVENT_IDS = (1, 2, 3)
OU_EVENT_IDS = (8, 12)
BTTS_EVENT_IDS = (6, 172)

_STAT_EVENT_IDS = {
    "ou": OU_EVENT_IDS,
    "btts": BTTS_EVENT_IDS,
    "result": RESULT_EVENT_IDS,
}

_PREDICTION_SELECT = """
    SELECT
        m.id AS match_id,
        m.league AS league_id,
        l.name AS league_name,
        m.season AS season_id,
        m.home_team AS home_team_id,
        m.away_team AS away_team_id,
        m.result,
        m.home_team_goals,
        m.away_team_goals,
        p.event_id,
        p.model_id,
        md.name AS model_name,
        fp.outcome AS pred_outcome
    FROM matches m
    JOIN predictions p ON p.match_id = m.id
    JOIN final_predictions fp ON fp.predictions_id = p.id
    LEFT JOIN models md ON md.id = p.model_id
    LEFT JOIN leagues l ON l.id = m.league
    WHERE p.model_id IN ({model_placeholders})
"""

_BET_SELECT = """
    SELECT
        m.id AS match_id,
        m.league AS league_id,
        l.name AS league_name,
        m.season AS season_id,
        m.home_team AS home_team_id,
        m.away_team AS away_team_id,
        m.result,
        m.home_team_goals,
        m.away_team_goals,
        b.event_id AS bet_event_id,
        b.odds,
        b.EV AS ev,
        b.outcome AS bet_outcome,
        b.model_id,
        md.name AS model_name
    FROM matches m
    JOIN bets b ON b.match_id = m.id
    LEFT JOIN models md ON md.id = b.model_id
    LEFT JOIN leagues l ON l.id = m.league
    WHERE b.model_id IN ({model_placeholders})
"""


def _append_in_filter(
    column: str,
    values: list[int] | None,
    conditions: list[str],
    params: list[object]) -> None:
    """Append an IN (...) filter when values are provided."""
    if not values:
        return
    placeholders = ",".join(["%s"] * len(values))
    conditions.append(f"{column} IN ({placeholders})")
    params.extend(values)


def _build_match_filters(
    league_ids: list[int] | None,
    season_id: int | None,
    date_from: date | None,
    date_to: date | None,
    round_from: int | None,
    round_to: int | None,
    team_id: int | None,
    settled_only: bool,
    positive_ev_only: bool,
    apply_tax: bool,
    tax_rate: float,
    sport_id: int | None = None) -> tuple[list[str], list[object]]:
    """Build shared match and bet filter conditions."""
    conditions: list[str] = []
    params: list[object] = []

    _append_in_filter("m.league", league_ids, conditions, params)

    if season_id is not None:
        conditions.append("m.season = %s")
        params.append(season_id)

    if date_from is not None:
        conditions.append("CAST(m.game_date AS DATE) >= %s")
        params.append(date_from)

    if date_to is not None:
        conditions.append("CAST(m.game_date AS DATE) <= %s")
        params.append(date_to)

    if round_from is not None:
        conditions.append("m.round >= %s")
        params.append(round_from)

    if round_to is not None:
        conditions.append("m.round <= %s")
        params.append(round_to)

    if team_id is not None:
        conditions.append("(m.home_team = %s OR m.away_team = %s)")
        params.extend([team_id, team_id])

    if settled_only:
        conditions.append("m.result != '0'")

    if positive_ev_only:
        if apply_tax:
            conditions.append("((b.EV + 1) * (1 - %s) - 1) > 0")
            params.append(tax_rate)
        else:
            conditions.append("b.EV > 0")

    if sport_id is not None:
        conditions.append("m.sport_id = %s")
        params.append(sport_id)

    return conditions, params


def _build_stat_query(
        base_select: str,
        model_ids: list[int],
        stat_type: str,
        event_column: str,
        league_ids: list[int] | None,
        season_id: int | None,
        date_from: date | None,
        date_to: date | None,
        round_from: int | None,
        round_to: int | None,
        team_id: int | None,
        settled_only: bool,
        positive_ev_only: bool,
        apply_tax: bool,
        tax_rate: float,
        event_ids: tuple[int, ...] | None = None,
        sport_id: int | None = None) -> tuple[str, tuple[object, ...]]:
    """Build a parameterized analytics query for one stat family."""
    resolved_event_ids = (
        event_ids if event_ids is not None else _STAT_EVENT_IDS[stat_type])
    event_placeholders = ",".join(["%s"] * len(resolved_event_ids))
    model_placeholders = ",".join(["%s"] * len(model_ids))

    conditions, params = _build_match_filters(
        league_ids=league_ids,
        season_id=season_id,
        date_from=date_from,
        date_to=date_to,
        round_from=round_from,
        round_to=round_to,
        team_id=team_id,
        settled_only=settled_only,
        positive_ev_only=positive_ev_only,
        apply_tax=apply_tax,
        tax_rate=tax_rate,
        sport_id=sport_id)

    conditions.append(f"{event_column} IN ({event_placeholders})")
    params.extend(resolved_event_ids)

    where_clause = " AND ".join(conditions)
    query = base_select.format(model_placeholders=model_placeholders)
    query = f"{query} AND {where_clause}"
    query_params = tuple(model_ids) + tuple(params)
    return query, query_params


def fetch_prediction_rows(
    stat_type: str,
    model_ids: list[int],
    league_ids: list[int] | None = None,
    season_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    round_from: int | None = None,
    round_to: int | None = None,
    team_id: int | None = None,
    settled_only: bool = True,
    positive_ev_only: bool = False,
    apply_tax: bool = False,
    tax_rate: float = 0.12,
    event_ids: tuple[int, ...] | None = None,
    sport_id: int | None = None) -> pd.DataFrame:
    """Return final prediction rows for one stat family."""
    if not model_ids:
        return pd.DataFrame()

    query, query_params = _build_stat_query(
        _PREDICTION_SELECT,
        model_ids,
        stat_type,
        "p.event_id",
        league_ids,
        season_id,
        date_from,
        date_to,
        round_from,
        round_to,
        team_id,
        settled_only,
        positive_ev_only=False,
        apply_tax=False,
        tax_rate=tax_rate,
        event_ids=event_ids,
        sport_id=sport_id)

    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=query_params)


def fetch_bet_rows(
    stat_type: str,
    model_ids: list[int],
    league_ids: list[int] | None = None,
    season_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    round_from: int | None = None,
    round_to: int | None = None,
    team_id: int | None = None,
    settled_only: bool = True,
    positive_ev_only: bool = False,
    apply_tax: bool = False,
    tax_rate: float = 0.12,
    event_ids: tuple[int, ...] | None = None,
    sport_id: int | None = None) -> pd.DataFrame:
    """Return bet rows for one stat family."""
    if not model_ids:
        return pd.DataFrame()

    query, query_params = _build_stat_query(
        _BET_SELECT,
        model_ids,
        stat_type,
        "b.event_id",
        league_ids,
        season_id,
        date_from,
        date_to,
        round_from,
        round_to,
        team_id,
        settled_only,
        positive_ev_only,
        apply_tax,
        tax_rate,
        event_ids=event_ids,
        sport_id=sport_id)

    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=query_params)


def fetch_prediction_bet_rows(
    stat_type: str,
    model_ids: list[int],
    league_ids: list[int] | None = None,
    season_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    round_from: int | None = None,
    round_to: int | None = None,
    team_id: int | None = None,
    settled_only: bool = True,
    positive_ev_only: bool = False,
    apply_tax: bool = False,
    tax_rate: float = 0.12) -> pd.DataFrame:
    """Return joined prediction and bet rows for one stat family.

    Deprecated: prefer ``fetch_prediction_rows`` and ``fetch_bet_rows``.
    """
    if not model_ids:
        return pd.DataFrame()

    event_ids = _STAT_EVENT_IDS[stat_type]
    event_placeholders = ",".join(["%s"] * len(event_ids))
    model_placeholders = ",".join(["%s"] * len(model_ids))

    conditions, params = _build_match_filters(
        league_ids=league_ids,
        season_id=season_id,
        date_from=date_from,
        date_to=date_to,
        round_from=round_from,
        round_to=round_to,
        team_id=team_id,
        settled_only=settled_only,
        positive_ev_only=positive_ev_only,
        apply_tax=apply_tax,
        tax_rate=tax_rate)

    conditions.append(f"p.event_id IN ({event_placeholders})")
    params.extend(event_ids)

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT
            m.id AS match_id,
            m.league AS league_id,
            m.season AS season_id,
            m.home_team AS home_team_id,
            m.away_team AS away_team_id,
            m.result,
            m.home_team_goals,
            m.away_team_goals,
            p.event_id,
            fp.outcome AS pred_outcome,
            b.event_id AS bet_event_id,
            b.odds,
            b.EV AS ev,
            b.outcome AS bet_outcome
        FROM matches m
        JOIN predictions p ON p.match_id = m.id
        JOIN final_predictions fp ON fp.predictions_id = p.id
        JOIN bets b ON (
            b.match_id = m.id
            AND b.event_id = p.event_id
            AND b.model_id = p.model_id)
        WHERE p.model_id IN ({model_placeholders})
          AND {where_clause}
    """
    query_params = tuple(model_ids) + tuple(params)

    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=query_params)


def _event_id_placeholders(stat_type: str) -> str:
    """Return SQL placeholders for a stat family's event IDs."""
    event_ids = _STAT_EVENT_IDS[stat_type]
    return ",".join(["%s"] * len(event_ids))


def fetch_league_prediction_aggregation(
    season_id: int,
    stat_type: str) -> pd.DataFrame:
    """Return per-league prediction accuracy for active leagues."""
    event_placeholders = _event_id_placeholders(stat_type)
    query = f"""
        SELECT
            l.id AS entity_id,
            l.name AS entity_name,
            COUNT(CASE WHEN p.event_id IN ({event_placeholders}) THEN 1 END)
                AS total_predictions,
            COUNT(
                CASE
                    WHEN p.event_id IN ({event_placeholders})
                        AND fp.outcome = 1 THEN 1
                END) AS correct_predictions
        FROM predictions p
        JOIN final_predictions fp ON fp.predictions_id = p.id
        JOIN matches m ON p.match_id = m.id
        JOIN leagues l ON m.league = l.id
        WHERE m.season = %s
            AND m.result != '0'
            AND l.active = 1
            AND p.event_id IN ({event_placeholders})
        GROUP BY l.id, l.name
        HAVING total_predictions > 0
        ORDER BY l.name
    """
    event_ids = _STAT_EVENT_IDS[stat_type]
    params = (season_id, *event_ids, *event_ids, *event_ids)

    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=params)


def fetch_team_prediction_aggregation(
    season_id: int,
    league_id: int,
    stat_type: str) -> pd.DataFrame:
    """Return per-team prediction accuracy for one league and season."""
    event_placeholders = _event_id_placeholders(stat_type)
    query = f"""
        SELECT
            t.id AS entity_id,
            t.name AS entity_name,
            COUNT(CASE WHEN p.event_id IN ({event_placeholders}) THEN 1 END)
                AS total_predictions,
            COUNT(
                CASE
                    WHEN p.event_id IN ({event_placeholders})
                        AND fp.outcome = 1 THEN 1
                END) AS correct_predictions
        FROM predictions p
        JOIN final_predictions fp ON fp.predictions_id = p.id
        JOIN matches m ON p.match_id = m.id
        JOIN teams t ON (m.home_team = t.id OR m.away_team = t.id)
        WHERE m.season = %s
            AND m.league = %s
            AND m.result != '0'
            AND p.event_id IN ({event_placeholders})
        GROUP BY t.id, t.name
        HAVING total_predictions > 0
        ORDER BY t.name
    """
    event_ids = _STAT_EVENT_IDS[stat_type]
    params = (season_id, league_id, *event_ids, *event_ids, *event_ids)

    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=params)


def fetch_league_average_prediction_stats(
    season_id: int,
    stat_type: str,
    league_id: int | None = None) -> tuple[int, int]:
    """Return league-wide or global prediction totals for one stat family."""
    event_placeholders = _event_id_placeholders(stat_type)
    conditions = [
        "m.season = %s",
        "m.result != '0'",
        f"p.event_id IN ({event_placeholders})",
    ]
    params: list[object] = [season_id, *_STAT_EVENT_IDS[stat_type]]

    if league_id is not None:
        conditions.append("m.league = %s")
        params.append(league_id)

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT
            COUNT(CASE WHEN p.event_id IN ({event_placeholders}) THEN 1 END)
                AS total_predictions,
            COUNT(
                CASE
                    WHEN p.event_id IN ({event_placeholders})
                        AND fp.outcome = 1 THEN 1
                END) AS correct_predictions
        FROM predictions p
        JOIN final_predictions fp ON fp.predictions_id = p.id
        JOIN matches m ON p.match_id = m.id
        WHERE {where_clause}
    """
    params.extend(_STAT_EVENT_IDS[stat_type])
    params.extend(_STAT_EVENT_IDS[stat_type])

    with get_db_connection() as conn:
        frame = pd.read_sql(query, conn, params=tuple(params))

    if frame.empty:
        return 0, 0
    row = frame.iloc[0]
    return int(row["total_predictions"]), int(row["correct_predictions"])


def fetch_league_bet_profit_aggregation(
    season_id: int,
    apply_tax: bool,
    tax_rate: float) -> pd.DataFrame:
    """Return per-league bet profit broken down by stat family."""
    if apply_tax:
        profit_expr = """
            SUM(CASE
                WHEN b.event_id IN (1, 2, 3) AND b.outcome = 1
                    THEN (b.odds * (1 - %s)) - 1
                WHEN b.event_id IN (1, 2, 3) AND b.outcome = 0 THEN -1
                ELSE 0 END) AS result_profit,
            SUM(CASE
                WHEN b.event_id IN (8, 12) AND b.outcome = 1
                    THEN (b.odds * (1 - %s)) - 1
                WHEN b.event_id IN (8, 12) AND b.outcome = 0 THEN -1
                ELSE 0 END) AS ou_profit,
            SUM(CASE
                WHEN b.event_id IN (6, 172) AND b.outcome = 1
                    THEN (b.odds * (1 - %s)) - 1
                WHEN b.event_id IN (6, 172) AND b.outcome = 0 THEN -1
                ELSE 0 END) AS btts_profit
        """
        profit_params = (tax_rate, tax_rate, tax_rate)
    else:
        profit_expr = """
            SUM(CASE
                WHEN b.event_id IN (1, 2, 3) AND b.outcome = 1 THEN b.odds - 1
                WHEN b.event_id IN (1, 2, 3) AND b.outcome = 0 THEN -1
                ELSE 0 END) AS result_profit,
            SUM(CASE
                WHEN b.event_id IN (8, 12) AND b.outcome = 1 THEN b.odds - 1
                WHEN b.event_id IN (8, 12) AND b.outcome = 0 THEN -1
                ELSE 0 END) AS ou_profit,
            SUM(CASE
                WHEN b.event_id IN (6, 172) AND b.outcome = 1 THEN b.odds - 1
                WHEN b.event_id IN (6, 172) AND b.outcome = 0 THEN -1
                ELSE 0 END) AS btts_profit
        """
        profit_params = ()

    query = f"""
        SELECT
            l.id AS entity_id,
            l.name AS entity_name,
            {profit_expr}
        FROM bets b
        JOIN matches m ON b.match_id = m.id
        JOIN leagues l ON m.league = l.id
        WHERE m.season = %s
            AND m.result != '0'
            AND l.active = 1
        GROUP BY l.id, l.name
        HAVING (
            COUNT(CASE WHEN b.event_id IN (1, 2, 3) THEN 1 END) > 0
        )
        ORDER BY l.name
    """
    params = profit_params + (season_id,)

    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=params)


def fetch_league_characteristics(
    league_id: int,
    season_id: int,
    date_from: date | None = None,
    date_to: date | None = None) -> dict[str, object] | None:
    """Return OU, BTTS and 1X2 distribution for a league season."""
    window_sql, window_params = game_date_window_sql(
        date_from,
        date_to)
    query = f"""
        SELECT
            COUNT(*) AS played_matches,
            SUM(CASE WHEN home_team_goals + away_team_goals > 1.5 THEN 1 ELSE 0 END)
                AS over_1_5_count,
            SUM(CASE WHEN home_team_goals + away_team_goals <= 1.5 THEN 1 ELSE 0 END)
                AS under_1_5_count,
            SUM(CASE WHEN home_team_goals + away_team_goals > 2.5 THEN 1 ELSE 0 END)
                AS over_2_5_count,
            SUM(CASE WHEN home_team_goals + away_team_goals <= 2.5 THEN 1 ELSE 0 END)
                AS under_2_5_count,
            SUM(CASE WHEN home_team_goals + away_team_goals > 3.5 THEN 1 ELSE 0 END)
                AS over_3_5_count,
            SUM(CASE WHEN home_team_goals + away_team_goals <= 3.5 THEN 1 ELSE 0 END)
                AS under_3_5_count,
            AVG(home_team_goals + away_team_goals) AS avg_goals,
            SUM(CASE WHEN home_team_goals > 0 AND away_team_goals > 0 THEN 1 ELSE 0 END)
                AS btts_yes_count,
            SUM(CASE WHEN home_team_goals = 0 OR away_team_goals = 0 THEN 1 ELSE 0 END)
                AS btts_no_count,
            SUM(CASE WHEN result = '1' THEN 1 ELSE 0 END) AS home_win_count,
            SUM(CASE WHEN result = 'X' THEN 1 ELSE 0 END) AS draw_count,
            SUM(CASE WHEN result = '2' THEN 1 ELSE 0 END) AS away_win_count
        FROM matches
        WHERE league = %s
            AND season = %s
            AND result != '0'
            AND round < 900{window_sql}
    """
    params = (league_id, season_id) + window_params
    with get_db_connection() as conn:
        frame = pd.read_sql(
            query,
            conn,
            params=params)

    if frame.empty:
        return None

    row = frame.iloc[0]
    played = int(row["played_matches"])
    if played == 0:
        return None

    def _pct(count: float) -> float:
        return round(float(count) * 100 / played, 2)

    return {
        "played_matches": played,
        "avg_goals_per_match": round(float(row["avg_goals"]), 2),
        "ou": {
            "under_1_5": {
                "count": int(row["under_1_5_count"]),
                "percentage": _pct(row["under_1_5_count"]),
            },
            "over_1_5": {
                "count": int(row["over_1_5_count"]),
                "percentage": _pct(row["over_1_5_count"]),
            },
            "under_2_5": {
                "count": int(row["under_2_5_count"]),
                "percentage": _pct(row["under_2_5_count"]),
            },
            "over_2_5": {
                "count": int(row["over_2_5_count"]),
                "percentage": _pct(row["over_2_5_count"]),
            },
            "under_3_5": {
                "count": int(row["under_3_5_count"]),
                "percentage": _pct(row["under_3_5_count"]),
            },
            "over_3_5": {
                "count": int(row["over_3_5_count"]),
                "percentage": _pct(row["over_3_5_count"]),
            },
        },
        "btts": {
            "no": {
                "count": int(row["btts_no_count"]),
                "percentage": _pct(row["btts_no_count"]),
            },
            "yes": {
                "count": int(row["btts_yes_count"]),
                "percentage": _pct(row["btts_yes_count"]),
            },
        },
        "result": {
            "home": {
                "count": int(row["home_win_count"]),
                "percentage": _pct(row["home_win_count"]),
            },
            "draw": {
                "count": int(row["draw_count"]),
                "percentage": _pct(row["draw_count"]),
            },
            "away": {
                "count": int(row["away_win_count"]),
                "percentage": _pct(row["away_win_count"]),
            },
        },
    }


def fetch_leagues_outcome_comparison(
    league_ids: list[int],
    season_id: int | None = None) -> pd.DataFrame:
    """Return per-league outcome rates for multi-league comparison charts.

    When season_id is omitted, each league uses its latest finished season.
    """
    if not league_ids:
        return pd.DataFrame()

    placeholders = ",".join(["%s"] * len(league_ids))
    if season_id is None:
        # najnowszy sezon z wynikami per liga — porównywalne „aktualne” formy
        season_join = f"""
            INNER JOIN (
                SELECT league, MAX(season) AS season
                FROM matches
                WHERE league IN ({placeholders})
                    AND result != '0'
                    AND round < 900
                GROUP BY league
            ) latest
                ON latest.league = m.league
                AND latest.season = m.season
        """
        params: list[object] = list(league_ids) + list(league_ids)
    else:
        season_join = ""
        params = list(league_ids) + [season_id]

    season_filter = "" if season_id is None else "AND m.season = %s"
    query = f"""
        SELECT
            m.league AS league_id,
            l.name AS league_name,
            COUNT(*) AS played_matches,
            SUM(CASE WHEN m.home_team_goals + m.away_team_goals > 2.5
                THEN 1 ELSE 0 END) AS over_2_5_count,
            SUM(CASE WHEN m.home_team_goals > 0 AND m.away_team_goals > 0
                THEN 1 ELSE 0 END) AS btts_yes_count,
            SUM(CASE WHEN m.result = '1' THEN 1 ELSE 0 END) AS home_win_count,
            SUM(CASE WHEN m.result = '2' THEN 1 ELSE 0 END) AS away_win_count
        FROM matches m
        INNER JOIN leagues l ON l.id = m.league
        {season_join}
        WHERE m.league IN ({placeholders})
            AND m.result != '0'
            AND m.round < 900
            {season_filter}
        GROUP BY m.league, l.name
        HAVING COUNT(*) > 0
        ORDER BY l.name
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=params)
