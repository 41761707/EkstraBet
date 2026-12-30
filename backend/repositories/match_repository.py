"""SQL queries for match schedule and detail data."""

from __future__ import annotations

from datetime import date, datetime, time, timedelta

import pandas as pd

from backend.database import get_db_connection
from backend.sports.football.match_period import (
    FootballMatchPeriod,
    football_match_period_db_value)
from backend.sports.hockey.game_rating import (
    DEFAULT_SAVE_RATE,
    MIN_SEASON_SHOTS_AGAINST)
from backend.sports.hockey.player_predictions import (
    HOCKEY_PLAYER_PROPS_MODEL_NAME)

_MATCH_BASE_COLUMNS = """
    m.id,
    m.league AS league_id,
    m.season AS season_id,
    m.sport_id,
    m.round,
    m.game_date,
    m.result,
    m.home_team_goals,
    m.away_team_goals,
    m.home_team AS home_id,
    t1.name AS home_name,
    t1.shortcut AS home_shortcut,
    m.away_team AS away_id,
    t2.name AS away_name,
    t2.shortcut AS away_shortcut
"""

_MATCH_CHART_STATS_COLUMNS = """
    m.home_team_sc,
    m.away_team_sc,
    m.home_team_sog,
    m.away_team_sog,
    m.home_team_fk,
    m.away_team_fk,
    m.home_team_fouls,
    m.away_team_fouls,
    m.home_team_ck,
    m.away_team_ck,
    m.home_team_off,
    m.away_team_off,
    m.home_team_yc,
    m.away_team_yc,
    m.home_team_rc,
    m.away_team_rc
"""

_HOCKEY_SCORE_RESOLUTION_COLUMNS = """
    hma.OT AS hma_ot,
    hma.SO AS hma_so,
    hma.OTwinner AS hma_ot_winner,
    hma.SOwinner AS hma_so_winner
"""

_HOCKEY_MATCH_ADD_STATS_COLUMNS = """
    hma.home_team_pp_goals,
    hma.away_team_pp_goals,
    hma.home_team_sh_goals,
    hma.away_team_sh_goals,
    hma.home_team_shots_acc,
    hma.away_team_shots_acc,
    hma.home_team_saves,
    hma.away_team_saves,
    hma.home_team_saves_acc,
    hma.away_team_saves_acc,
    hma.home_team_pp_acc,
    hma.away_team_pp_acc,
    hma.home_team_pk_acc,
    hma.away_team_pk_acc,
    hma.home_team_faceoffs,
    hma.away_team_faceoffs,
    hma.home_team_faceoffs_acc,
    hma.away_team_faceoffs_acc,
    hma.home_team_hits,
    hma.away_team_hits,
    hma.home_team_to,
    hma.away_team_to,
    hma.home_team_en,
    hma.away_team_en
"""

_HOCKEY_MATCHES_ADD_JOIN = """
    LEFT JOIN hockey_matches_add hma ON m.id = hma.match_id
"""

_MATCH_DETAIL_STATS_COLUMNS = """
    m.home_team_xg,
    m.away_team_xg,
    m.home_team_bp,
    m.away_team_bp,
    m.home_team_sc,
    m.away_team_sc,
    m.home_team_sog,
    m.away_team_sog,
    m.home_team_fk,
    m.away_team_fk,
    m.home_team_ck,
    m.away_team_ck,
    m.home_team_off,
    m.away_team_off,
    m.home_team_fouls,
    m.away_team_fouls,
    m.home_team_yc,
    m.away_team_yc,
    m.home_team_rc,
    m.away_team_rc
"""

_FOOTBALL_HALF_STATS_COLUMNS = """
    match_id,
    period,
    home_team_goals,
    away_team_goals,
    home_team_xg,
    away_team_xg,
    home_team_bp,
    away_team_bp,
    home_team_sc,
    away_team_sc,
    home_team_sog,
    away_team_sog,
    home_team_fk,
    away_team_fk,
    home_team_ck,
    away_team_ck,
    home_team_off,
    away_team_off,
    home_team_fouls,
    away_team_fouls,
    home_team_yc,
    away_team_yc,
    home_team_rc,
    away_team_rc
"""

_MATCH_SCORE_RESOLUTION_COLUMNS = """
    fsr.OT AS fsr_ot,
    fsr.PEN AS fsr_pen,
    fsr.home_team_goals_post_ot AS fsr_post_ot_home_goals,
    fsr.away_team_goals_post_ot AS fsr_post_ot_away_goals,
    fsr.home_team_pen_score AS fsr_penalties_home_goals,
    fsr.away_team_pen_score AS fsr_penalties_away_goals
"""

_MATCH_SCORE_RESOLUTION_JOIN = """
    LEFT JOIN football_special_round_add fsr ON fsr.match_id = m.id
"""

_MATCH_SELECT_COLUMNS = f"""
    {_MATCH_BASE_COLUMNS},
    {_MATCH_CHART_STATS_COLUMNS},
    {_MATCH_SCORE_RESOLUTION_COLUMNS},
    {_HOCKEY_SCORE_RESOLUTION_COLUMNS}
"""

_MATCH_HISTORY_IDENTITY_COLUMNS = """
    m.id,
    m.league AS league_id,
    m.season AS season_id,
    m.sport_id,
    m.round,
    m.game_date,
    m.result,
    m.home_team AS home_id,
    t1.name AS home_name,
    t1.shortcut AS home_shortcut,
    m.away_team AS away_id,
    t2.name AS away_name,
    t2.shortcut AS away_shortcut
"""

_FOOTBALL_HISTORY_STAT_NAMES = (
    "home_team_goals",
    "away_team_goals",
    "home_team_sc",
    "away_team_sc",
    "home_team_sog",
    "away_team_sog",
    "home_team_fk",
    "away_team_fk",
    "home_team_fouls",
    "away_team_fouls",
    "home_team_ck",
    "away_team_ck",
    "home_team_off",
    "away_team_off",
    "home_team_yc",
    "away_team_yc",
    "home_team_rc",
    "away_team_rc")

_FOOTBALL_HALF_STATS_JOIN = """
        INNER JOIN football_match_half_stats fmhs
            ON fmhs.match_id = m.id
"""

_MATCH_DETAIL_SELECT_COLUMNS = f"""
    {_MATCH_BASE_COLUMNS},
    {_MATCH_DETAIL_STATS_COLUMNS},
    {_MATCH_SCORE_RESOLUTION_COLUMNS},
    {_HOCKEY_SCORE_RESOLUTION_COLUMNS},
    {_HOCKEY_MATCH_ADD_STATS_COLUMNS}
"""

MAX_MATCH_HISTORY = 50
DEFAULT_MATCH_SEARCH_LIMIT = 10
MAX_MATCH_SEARCH_LIMIT = 20


def football_history_stat_columns(
        match_period: FootballMatchPeriod) -> str:
    """Return history stat columns from matches or one half-stat period."""
    table_alias = (
        "m" if match_period == FootballMatchPeriod.FULL else "fmhs")
    return ",\n            ".join(
        f"{table_alias}.{column}"
        for column in _FOOTBALL_HISTORY_STAT_NAMES)


def football_history_period_join(
        match_period: FootballMatchPeriod) -> str:
    """Return INNER JOIN to one half-stat period, or empty for full."""
    if football_match_period_db_value(match_period) is None:
        return ""
    return _FOOTBALL_HALF_STATS_JOIN


def football_history_period_filter(
        match_period: FootballMatchPeriod) -> tuple[str, list[object]]:
    """Return a bound period predicate, or empty fragments for full."""
    db_period = football_match_period_db_value(match_period)
    if db_period is None:
        return "", []
    # numer okresu idzie parametrem, nie z surowego query
    return "fmhs.period = %s", [db_period]


def football_match_history_select_columns(
        match_period: FootballMatchPeriod) -> str:
    """Return match-history SELECT columns for the requested period."""
    if match_period == FootballMatchPeriod.FULL:
        return _MATCH_SELECT_COLUMNS
    return f"""
    {_MATCH_HISTORY_IDENTITY_COLUMNS},
            {football_history_stat_columns(match_period)},
    {_MATCH_SCORE_RESOLUTION_COLUMNS},
    {_HOCKEY_SCORE_RESOLUTION_COLUMNS}
"""


def football_h2h_select_columns(
        match_period: FootballMatchPeriod) -> str:
    """Return H2H SELECT columns for the full match or one period."""
    if match_period == FootballMatchPeriod.FULL:
        return f"""
            {_MATCH_BASE_COLUMNS},
            {_MATCH_SCORE_RESOLUTION_COLUMNS},
            {_HOCKEY_SCORE_RESOLUTION_COLUMNS}
        """
    # wynik połowy nie może dostać dopisku dogrywki z całego meczu
    return f"""
            {_MATCH_HISTORY_IDENTITY_COLUMNS},
            fmhs.home_team_goals,
            fmhs.away_team_goals
    """


def football_h2h_score_joins(
        match_period: FootballMatchPeriod) -> str:
    """Return score-resolution joins only for full-match H2H."""
    if match_period != FootballMatchPeriod.FULL:
        return ""
    return f"""
        {_MATCH_SCORE_RESOLUTION_JOIN}
        {_HOCKEY_MATCHES_ADD_JOIN}
    """


def search_matches(
    *,
    team_a_id: int | None = None,
    team_b_id: int | None = None,
    sport_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    from_now: bool = True,
    played: bool | None = None,
    limit: int = DEFAULT_MATCH_SEARCH_LIMIT) -> pd.DataFrame:
    """Return matches filtered by teams, sport, date and played status."""
    if team_a_id is None and team_b_id is None:
        raise ValueError("At least one of team_a_id or team_b_id is required")

    capped_limit = max(1, min(int(limit), MAX_MATCH_SEARCH_LIMIT))
    conditions: list[str] = []
    params: list[object] = []

    if team_a_id is not None and team_b_id is not None:
        # mecz między dwiema drużynami w dowolnej kolejności H/A
        conditions.append(
            "((m.home_team = %s AND m.away_team = %s) "
            "OR (m.home_team = %s AND m.away_team = %s))")
        params.extend([team_a_id, team_b_id, team_b_id, team_a_id])
    elif team_a_id is not None:
        conditions.append("(m.home_team = %s OR m.away_team = %s)")
        params.extend([team_a_id, team_a_id])
    else:
        conditions.append("(m.home_team = %s OR m.away_team = %s)")
        params.extend([team_b_id, team_b_id])

    if sport_id is not None:
        conditions.append("m.sport_id = %s")
        params.append(sport_id)

    if from_now:
        conditions.append("m.game_date >= CURRENT_TIMESTAMP")

    if date_from is not None:
        conditions.append("CAST(m.game_date AS DATE) >= %s")
        params.append(date_from)

    if date_to is not None:
        conditions.append("CAST(m.game_date AS DATE) <= %s")
        params.append(date_to)

    if played is True:
        conditions.append("m.result != '0'")
    elif played is False:
        conditions.append("m.result = '0'")

    # nadchodzące / from_now: najbliższe pierwsze; inaczej najnowsze pierwsze
    order_direction = "ASC" if from_now or played is False else "DESC"
    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT
            {_MATCH_BASE_COLUMNS}
        FROM matches m
        JOIN teams t1 ON m.home_team = t1.id
        JOIN teams t2 ON m.away_team = t2.id
        WHERE {where_clause}
        ORDER BY m.game_date {order_direction}
        LIMIT %s
    """
    params.append(capped_limit)
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=tuple(params))


def fetch_league_matches(
    league_id: int,
    season_id: int,
    round_num: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None) -> pd.DataFrame:
    """Return matches for a league season with optional filters."""
    conditions = ["m.league = %s", "m.season = %s"]
    params: list[object] = [league_id, season_id]

    if round_num is not None:
        conditions.append("m.round = %s")
        params.append(round_num)

    if date_from is not None:
        conditions.append("CAST(m.game_date AS DATE) >= %s")
        params.append(date_from)

    if date_to is not None:
        conditions.append("CAST(m.game_date AS DATE) <= %s")
        params.append(date_to)

    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT
            {_MATCH_SELECT_COLUMNS}
        FROM matches m
        JOIN teams t1 ON m.home_team = t1.id
        JOIN teams t2 ON m.away_team = t2.id
        {_MATCH_SCORE_RESOLUTION_JOIN}
        {_HOCKEY_MATCHES_ADD_JOIN}
        WHERE {where_clause}
        ORDER BY m.game_date ASC
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=tuple(params))


def fetch_daily_matches(match_date: date) -> pd.DataFrame:
    """Return active-league matches for a calendar day.

    Uses a half-open ``[start, next_day)`` filter on ``game_date`` so the
    existing date index can be used without casting to DATE.
    """
    # półotwarty zakres dnia — bez CAST, żeby zadziałał idx_matches_date
    day_start = datetime.combine(match_date, time.min)
    day_end = day_start + timedelta(days=1)
    query = f"""
        SELECT
            {_MATCH_SELECT_COLUMNS},
            l.name AS league_name,
            s.name AS sport_name
        FROM matches m
        JOIN teams t1 ON m.home_team = t1.id
        JOIN teams t2 ON m.away_team = t2.id
        JOIN leagues l ON m.league = l.id
        JOIN sports s ON m.sport_id = s.id
        {_MATCH_SCORE_RESOLUTION_JOIN}
        {_HOCKEY_MATCHES_ADD_JOIN}
        WHERE m.game_date >= %s
            AND m.game_date < %s
            AND l.active = 1
        ORDER BY s.id ASC, l.name ASC, m.game_date ASC
    """
    with get_db_connection() as conn:
        return pd.read_sql(
            query,
            conn,
            params=(day_start, day_end))


def match_exists(match_id: int) -> bool:
    """Return True when the match id exists in the database."""
    query = "SELECT 1 FROM matches WHERE id = %s LIMIT 1"
    with get_db_connection() as conn:
        frame = pd.read_sql(query, conn, params=(match_id,))
    return not frame.empty


def fetch_football_match_half_stats(match_id: int) -> pd.DataFrame:
    """Return half-stat rows for one football match, ordered by period."""
    query = f"""
        SELECT
            {_FOOTBALL_HALF_STATS_COLUMNS}
        FROM football_match_half_stats
        WHERE match_id = %s
        ORDER BY period
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_match_by_id(match_id: int) -> pd.DataFrame:
    """Return a single match row with teams and basic stats."""
    query = f"""
        SELECT
            {_MATCH_DETAIL_SELECT_COLUMNS}
        FROM matches m
        JOIN teams t1 ON m.home_team = t1.id
        JOIN teams t2 ON m.away_team = t2.id
        {_MATCH_SCORE_RESOLUTION_JOIN}
        {_HOCKEY_MATCHES_ADD_JOIN}
        WHERE m.id = %s
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_head_to_head_for_match(
    home_team_id: int,
    away_team_id: int,
    exclude_match_id: int,
    limit: int = MAX_MATCH_HISTORY,
    match_period: FootballMatchPeriod = FootballMatchPeriod.FULL
) -> pd.DataFrame:
    """Return played H2H matches excluding the current match."""
    conditions = [
        """(
            (m.home_team = %s AND m.away_team = %s)
            OR (m.home_team = %s AND m.away_team = %s)
        )""",
        "m.result != '0'",
        "m.id != %s"]
    params: list[object] = [
        home_team_id,
        away_team_id,
        away_team_id,
        home_team_id,
        exclude_match_id]
    period_condition, period_params = football_history_period_filter(
        match_period)
    if period_condition:
        conditions.append(period_condition)
        params.extend(period_params)
    params.append(limit)
    where_clause = " AND ".join(conditions)
    query = f"""
        SELECT
            {football_h2h_select_columns(match_period)}
        FROM matches m
        JOIN teams t1 ON m.home_team = t1.id
        JOIN teams t2 ON m.away_team = t2.id
        {football_history_period_join(match_period)}
        {football_h2h_score_joins(match_period)}
        WHERE {where_clause}
        ORDER BY m.game_date DESC
        LIMIT %s
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=tuple(params))


def fetch_team_matches_before_date(
    team_id: int,
    before_game_date: object,
    exclude_match_id: int,
    season_id: int | None = None,
    limit: int | None = MAX_MATCH_HISTORY,
    match_period: FootballMatchPeriod = FootballMatchPeriod.FULL
) -> pd.DataFrame:
    """Return played team matches strictly before a reference kick-off."""
    conditions = [
        "(m.home_team = %s OR m.away_team = %s)",
        "m.result != '0'",
        "m.game_date < %s",
        "m.id != %s"]
    params: list[object] = [
        team_id,
        team_id,
        before_game_date,
        exclude_match_id]

    if season_id is not None:
        conditions.append("m.season = %s")
        params.append(season_id)

    period_condition, period_params = football_history_period_filter(
        match_period)
    if period_condition:
        conditions.append(period_condition)
        params.extend(period_params)

    where_clause = " AND ".join(conditions)
    limit_clause = ""
    if limit is not None:
        limit_clause = "LIMIT %s"
        params.append(limit)

    query = f"""
        SELECT
            {football_match_history_select_columns(match_period)}
        FROM matches m
        JOIN teams t1 ON m.home_team = t1.id
        JOIN teams t2 ON m.away_team = t2.id
        {football_history_period_join(match_period)}
        {_MATCH_SCORE_RESOLUTION_JOIN}
        {_HOCKEY_MATCHES_ADD_JOIN}
        WHERE {where_clause}
        ORDER BY m.game_date DESC
        {limit_clause}
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=tuple(params))


def fetch_hockey_match_boxscore(match_id: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return goalie and skater stats for a hockey match."""
    goalie_query = """
        SELECT
            p.id AS player_id,
            p.common_name AS player_name,
            box.team_id,
            t.name AS team_name,
            box.points,
            box.penalty_minutes,
            box.toi,
            box.shots_against,
            box.shots_saved,
            box.saves_acc
        FROM hockey_match_player_stats box
        JOIN players p ON box.player_id = p.id
        JOIN teams t ON box.team_id = t.id
        WHERE box.match_id = %s
            AND p.position = 'G'
        ORDER BY t.name, p.common_name
    """
    skater_query = """
        SELECT
            p.id AS player_id,
            p.common_name AS player_name,
            box.team_id,
            t.name AS team_name,
            box.goals,
            box.assists,
            box.points,
            box.plus_minus,
            box.penalty_minutes,
            box.sog,
            box.toi
        FROM hockey_match_player_stats box
        JOIN players p ON box.player_id = p.id
        JOIN teams t ON box.team_id = t.id
        WHERE box.match_id = %s
            AND p.position <> 'G'
        ORDER BY t.name, box.points DESC, p.common_name
    """
    with get_db_connection() as conn:
        goalies = pd.read_sql(goalie_query, conn, params=(match_id,))
        skaters = pd.read_sql(skater_query, conn, params=(match_id,))
    return goalies, skaters


def fetch_hockey_game_rating_players(match_id: int) -> pd.DataFrame:
    """Return both teams' box-score rows used to rate one match."""
    query = """
        SELECT
            p.id AS player_id,
            p.common_name AS player_name,
            box.team_id,
            t.name AS team_name,
            box.goals,
            box.assists,
            box.plus_minus,
            box.sog,
            box.blocked,
            box.faceoff,
            box.faceoff_won,
            box.shots_against,
            box.shots_saved,
            hmr.position AS roster_position,
            p.position AS player_position
        FROM hockey_match_player_stats box
        JOIN players p ON box.player_id = p.id
        JOIN teams t ON box.team_id = t.id
        LEFT JOIN hockey_match_rosters hmr
            ON hmr.match_id = box.match_id
            AND hmr.player_id = box.player_id
        WHERE box.match_id = %s
        ORDER BY t.name, p.common_name
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_hockey_season_save_rate(match_id: int) -> float:
    """Return the season save rate, or the default below the shot floor."""
    # Krótka próbka sezonu zostawia zapasową skuteczność obron.
    query = """
        SELECT
            COALESCE(SUM(box.shots_against), 0) AS shots_against,
            COALESCE(SUM(box.shots_saved), 0) AS shots_saved
        FROM matches current_match
        JOIN matches season_match
            ON season_match.season = current_match.season
        JOIN hockey_match_player_stats box
            ON box.match_id = season_match.id
        WHERE current_match.id = %s
            AND box.shots_against > 0
    """
    with get_db_connection() as conn:
        totals = pd.read_sql(query, conn, params=(match_id,))
    shots_against = int(totals.iloc[0]["shots_against"])
    if shots_against < MIN_SEASON_SHOTS_AGAINST:
        return DEFAULT_SAVE_RATE
    shots_saved = float(totals.iloc[0]["shots_saved"])
    return shots_saved / float(shots_against)


def fetch_hockey_match_lineups(match_id: int) -> pd.DataFrame:
    """Return roster rows for one hockey match."""
    query = """
        SELECT
            hmr.player_id,
            p.common_name AS player_name,
            hmr.team_id,
            t.name AS team_name,
            hmr.position,
            hmr.number,
            hmr.line
        FROM hockey_match_rosters hmr
        JOIN players p ON p.id = hmr.player_id
        JOIN teams t ON t.id = hmr.team_id
        WHERE hmr.match_id = %s
        ORDER BY hmr.team_id, hmr.line, hmr.number, p.common_name
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_hockey_match_events(match_id: int) -> pd.DataFrame:
    """Return play-by-play rows for one hockey match."""
    query = """
        SELECT
            hme.id,
            hme.team_id,
            t.name AS team_name,
            hme.player_id,
            p.common_name AS player_name,
            hme.event_id,
            e.name AS event_name,
            hme.period,
            hme.event_time,
            hme.pp_flag,
            hme.en_flag,
            hme.description
        FROM hockey_match_events hme
        JOIN players p ON p.id = hme.player_id
        JOIN events e ON e.id = hme.event_id
        JOIN teams t ON t.id = hme.team_id
        WHERE hme.match_id = %s
        ORDER BY hme.period, hme.event_time, hme.id
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_match_player_stats(match_id: int) -> pd.DataFrame:
    """Return per-player football stats for a single match."""
    query = """
        SELECT
            p.id AS player_id,
            p.common_name AS player_name,
            fps.team_id,
            t.name AS team_name,
            fps.goals,
            fps.assists,
            fps.red_cards,
            fps.yellow_cards,
            fps.corners_won,
            fps.shots,
            fps.shots_on_target,
            fps.blocked_shots,
            fps.passes,
            fps.crosses,
            fps.tackles,
            fps.offsides,
            fps.fouls_conceded,
            fps.fouls_won,
            fps.saves
        FROM football_player_stats fps
        JOIN players p ON fps.player_id = p.id
        JOIN teams t ON fps.team_id = t.id
        WHERE fps.match_id = %s
        ORDER BY t.name, p.common_name
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_football_match_lineups(match_id: int) -> pd.DataFrame:
    """Return stored football lineup rows for one match."""
    query = """
        SELECT
            fmlp.player_id,
            COALESCE(p.common_name, fmlp.flash_name) AS player_name,
            fmlp.flash_id,
            fmlp.flash_name,
            fmlp.team_id,
            t.name AS team_name,
            fml.formation,
            fmlp.shirt_number,
            fmlp.is_starter,
            fmlp.line_index,
            fmlp.slot_index,
            fmlp.came_on,
            fmlp.minute_on,
            fmlp.minute_off,
            fmlp.replaced_player_id,
            fmlp.replaced_flash_id,
            fmlp.position,
            fmlp.minutes_played
        FROM football_match_lineup_players fmlp
        LEFT JOIN football_match_lineups fml
            ON fml.match_id = fmlp.match_id
            AND fml.team_id = fmlp.team_id
        JOIN teams t ON t.id = fmlp.team_id
        LEFT JOIN players p ON p.id = fmlp.player_id
        WHERE fmlp.match_id = %s
        ORDER BY
            fmlp.team_id,
            fmlp.is_starter DESC,
            fmlp.line_index,
            fmlp.slot_index,
            fmlp.shirt_number,
            fmlp.flash_name
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_basketball_match_lineups(match_id: int) -> pd.DataFrame:
    """Return roster rows for one basketball match."""
    query = """
        SELECT
            bmr.player_id,
            p.common_name AS player_name,
            bmr.team_id,
            t.name AS team_name,
            bmr.number,
            bmr.starter
        FROM basketball_match_roster bmr
        JOIN players p ON p.id = bmr.player_id
        JOIN teams t ON t.id = bmr.team_id
        WHERE bmr.match_id = %s
        ORDER BY bmr.team_id, bmr.starter DESC, bmr.number, p.common_name
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn, params=(match_id,))


def fetch_hockey_club_rosters(
        home_team_id: int,
        away_team_id: int) -> pd.DataFrame:
    """Return the current roster rows for both clubs in one match."""
    query = """
        SELECT
            hr.player_id,
            p.common_name AS player_name,
            hr.team_id,
            t.name AS team_name,
            hr.position,
            hr.number,
            hr.line,
            hr.is_injured
        FROM hockey_rosters hr
        JOIN players p ON p.id = hr.player_id
        JOIN teams t ON t.id = hr.team_id
        WHERE hr.team_id IN (%s, %s)
        ORDER BY hr.team_id, hr.line, hr.number, p.common_name
    """
    with get_db_connection() as conn:
        return pd.read_sql(
            query,
            conn,
            params=(home_team_id, away_team_id))


def fetch_hockey_team_arenas() -> pd.DataFrame:
    """Return home-arena coordinates and time zones."""
    query = """
        SELECT
            team_id,
            latitude,
            longitude,
            timezone
        FROM hockey_team_arenas
    """
    with get_db_connection() as conn:
        return pd.read_sql(query, conn)


def fetch_hockey_player_predictions(
    match_id: int,
    model_name: str) -> pd.DataFrame:
    """Return beta skater lines for one props model and match."""
    query = """
        SELECT
            pp.player_id,
            p.common_name AS player_name,
            pp.team_id,
            pp.event_id,
            pp.line,
            pp.expected_value,
            pp.probability
        FROM player_predictions pp
        JOIN players p ON p.id = pp.player_id
        JOIN models m ON m.id = pp.model_id
        WHERE pp.match_id = %s
            AND m.name = %s
        ORDER BY pp.team_id, p.common_name, pp.event_id, pp.line
    """
    with get_db_connection() as conn:
        return pd.read_sql(
            query,
            conn,
            params=(match_id, model_name))


def fetch_upcoming_hockey_player_props() -> pd.DataFrame:
    """Return prop lines for unplayed matches of the hockey props model.

    Played matches stay out via ``result = '0'``, the same rule as
    ``_is_played``. An empty table comes back as an empty frame.
    """
    query = """
        SELECT
            pp.player_id,
            p.common_name AS player_name,
            pp.team_id,
            club.name AS team_name,
            club.shortcut AS team_shortcut,
            m.id AS match_id,
            m.game_date,
            m.home_team AS home_team_id,
            m.away_team AS away_team_id,
            home.name AS home_name,
            home.shortcut AS home_shortcut,
            away.name AS away_name,
            away.shortcut AS away_shortcut,
            pp.event_id,
            pp.line,
            pp.expected_value,
            pp.probability
        FROM player_predictions pp
        JOIN models mo ON mo.id = pp.model_id
        JOIN matches m ON m.id = pp.match_id
        JOIN players p ON p.id = pp.player_id
        JOIN teams club ON club.id = pp.team_id
        JOIN teams home ON home.id = m.home_team
        JOIN teams away ON away.id = m.away_team
        WHERE mo.name = %s
            AND m.result = '0'
            AND (
                (pp.event_id = 190 AND pp.line = 2.5)
                OR (
                    pp.event_id IN (192, 194, 196)
                    AND pp.line = 0.5
                )
            )
    """
    with get_db_connection() as conn:
        return pd.read_sql(
            query,
            conn,
            params=(HOCKEY_PLAYER_PROPS_MODEL_NAME,))


