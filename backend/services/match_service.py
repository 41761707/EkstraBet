"""Business logic for match schedule and detail endpoints."""

from __future__ import annotations

import json
import logging
from datetime import date, datetime
from typing import Any

import pandas as pd

from backend.repositories import (
    league_repository,
    match_assessment_repository,
    match_repository,
    team_repository)
from backend.repositories.match_repository import (
    DEFAULT_MATCH_SEARCH_LIMIT,
    MAX_MATCH_SEARCH_LIMIT)
from backend.repositories.sport_league_repository import (
    BASKETBALL_SPORT_ID,
    FOOTBALL_SPORT_ID,
    HOCKEY_SPORT_ID)
from backend.services import odds_service, prediction_service
from backend.services.match_score import map_score_resolution
from backend.services.round_label import resolve_round_label
from backend.services.season_tournament import date_window_is_empty
from backend.services.season_tournament import intersect_date_bounds
from backend.services.season_tournament import resolve_tournament_window
from backend.sports.basketball.lineups import map_basketball_lineups
from backend.sports.football.lineups import map_football_lineups
from backend.sports.football.match_period import FootballMatchPeriod
from backend.sports.football.match_stats import map_football_half_stats
from backend.sports.hockey.boxscore import map_hockey_boxscore
from backend.sports.hockey.events import map_hockey_match_events
from backend.sports.hockey.game_rating import build_match_rating
from backend.sports.hockey.first_period_goals import fetch_first_period_goals
from backend.sports.hockey.lineups import map_current_roster_lineups
from backend.sports.hockey.lineups import map_hockey_lineups
from backend.sports.hockey.match_stats import map_hockey_match_stats
from backend.sports.hockey.player_predictions import (
    HOCKEY_PLAYER_PROPS_MODEL_NAME)
from backend.sports.hockey.player_predictions import (
    map_hockey_player_predictions)
from backend.sports.hockey.schedule_context import (
    build_hockey_schedule_context)
from backend.sports.hockey.season_match_point import map_hockey_season_match_point
from backend.services.team_service import (
    _build_head_to_head_summary,
    _map_season_match_point,
    matches_with_period_results,
    resolve_analysis_match_period)

logger = logging.getLogger(__name__)


def _to_datetime(value: object) -> datetime | date | None:
    """Convert database datetime values to plain dates or datetimes."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return value
    if isinstance(value, pd.Timestamp):
        if value.hour == 0 and value.minute == 0 and value.second == 0:
            return value.date()
        return value.to_pydatetime()
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return None
    if parsed.hour == 0 and parsed.minute == 0 and parsed.second == 0:
        return parsed.date()
    return parsed.to_pydatetime()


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


def _map_team(row: pd.Series, prefix: str) -> dict[str, Any]:
    """Map home or away team columns from a match row."""
    shortcut = row.get(f"{prefix}_shortcut")
    return {
        "id": int(row[f"{prefix}_id"]),
        "name": str(row[f"{prefix}_name"]),
        "shortcut": str(shortcut) if pd.notna(shortcut) else None
    }


def _is_played(result: object) -> bool:
    """Return True when the match has a recorded result."""
    if result is None or (isinstance(result, float) and pd.isna(result)):
        return False
    return str(result) != "0"


def _map_match_summary_row(
    row: pd.Series,
    special_rounds: dict[int, str]) -> dict[str, Any]:
    """Map a match dataframe row to a MatchSummary dictionary."""
    game_date = _to_datetime(row["game_date"])
    if game_date is None:
        raise ValueError("Match row is missing game_date")
    result = str(row["result"]) if pd.notna(row["result"]) else "0"
    round_number = _optional_int(row.get("round"))
    return {
        "id": int(row["id"]),
        "league_id": int(row["league_id"]),
        "season_id": int(row["season_id"]),
        "round": round_number,
        "round_label": resolve_round_label(round_number, special_rounds),
        "game_date": game_date,
        "home_team": _map_team(row, "home"),
        "away_team": _map_team(row, "away"),
        "home_goals": _optional_int(row.get("home_team_goals")),
        "away_goals": _optional_int(row.get("away_team_goals")),
        "result": result,
        "is_played": _is_played(result),
        "score_resolution": map_score_resolution(row)
    }


def _has_basic_stats(row: pd.Series) -> bool:
    """Return True when at least one stat column is populated."""
    stat_columns = [
        "home_team_goals",
        "away_team_goals",
        "home_team_xg",
        "away_team_xg",
        "home_team_bp",
        "away_team_bp",
        "home_team_sc",
        "away_team_sc"]
    return any(pd.notna(row.get(column)) for column in stat_columns)


def _map_player_stat_value(value: object) -> int | None:
    """Map nullable player stat values, treating -1 as missing."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    numeric = int(value)
    if numeric < 0:
        return None
    return numeric


def _map_player_stat_row(row: pd.Series) -> dict[str, Any]:
    """Map a football player stats row for match boxscore."""
    return {
        "player_id": int(row["player_id"]),
        "player_name": str(row["player_name"]),
        "team_id": int(row["team_id"]),
        "team_name": str(row["team_name"]),
        "goals": _map_player_stat_value(row.get("goals")),
        "assists": _map_player_stat_value(row.get("assists")),
        "red_cards": _map_player_stat_value(row.get("red_cards")),
        "yellow_cards": _map_player_stat_value(row.get("yellow_cards")),
        "corners_won": _map_player_stat_value(row.get("corners_won")),
        "shots": _map_player_stat_value(row.get("shots")),
        "shots_on_target": _map_player_stat_value(row.get("shots_on_target")),
        "blocked_shots": _map_player_stat_value(row.get("blocked_shots")),
        "passes": _map_player_stat_value(row.get("passes")),
        "crosses": _map_player_stat_value(row.get("crosses")),
        "tackles": _map_player_stat_value(row.get("tackles")),
        "offsides": _map_player_stat_value(row.get("offsides")),
        "fouls_conceded": _map_player_stat_value(row.get("fouls_conceded")),
        "fouls_won": _map_player_stat_value(row.get("fouls_won")),
        "saves": _map_player_stat_value(row.get("saves"))
    }


_VALID_FINAL_ASSESSMENTS = frozenset({
    "HOME_PLAYED_BETTER",
    "DRAW",
    "AWAY_PLAYED_BETTER"
})


def _parse_feature_snapshot(value: object) -> dict[str, float] | None:
    """Parse JSON feature_snapshot from DB into a float dict."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    raw: object = value
    if isinstance(value, str):
        try:
            raw = json.loads(value)
        except json.JSONDecodeError:
            return None
    if not isinstance(raw, dict):
        return None
    snapshot: dict[str, float] = {}
    for key, item in raw.items():
        try:
            if item is None or (isinstance(item, float) and pd.isna(item)):
                continue
            snapshot[str(key)] = float(item)
        except (TypeError, ValueError):
            continue
    return snapshot or None


def _map_assessment_row(row: pd.Series) -> dict[str, Any] | None:
    """Map one assessment row or return None when the row is invalid."""
    final_assessment = str(row["final_assessment"])
    if final_assessment not in _VALID_FINAL_ASSESSMENTS:
        logger.warning(
            "Skipping assessment with invalid final_assessment=%s model_id=%s",
            final_assessment,
            row.get("model_id"))
        return None
    return {
        "model_id": int(row["model_id"]),
        "model_name": str(row["model_name"]),
        "model_version": str(row["model_version"]),
        "assessment_type": str(row["assessment_type"]),
        "home_played_better_probability": float(
            row["home_played_better_probability"]),
        "draw_probability": float(row["draw_probability"]),
        "away_played_better_probability": float(
            row["away_played_better_probability"]),
        "final_assessment": final_assessment,
        "confidence": _optional_float(row.get("confidence")),
        "dominance_score": _optional_float(row.get("dominance_score")),
        "feature_snapshot": _parse_feature_snapshot(
            row.get("feature_snapshot")),
        "updated_at": _to_datetime(row.get("updated_at"))
    }


def _map_match_assessments(frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Map assessment rows to API dictionaries, skipping invalid rows."""
    if frame.empty:
        return []
    assessments: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        try:
            mapped = _map_assessment_row(row)
        except (TypeError, ValueError, KeyError) as exc:
            logger.warning(
                "Skipping malformed assessment row model_id=%s: %s",
                row.get("model_id"),
                exc)
            continue
        if mapped is not None:
            assessments.append(mapped)
    return assessments


def _safe_fetch_match_assessments(match_id: int) -> list[dict[str, Any]]:
    """Load assessments without failing the whole match details payload."""
    try:
        frame = match_assessment_repository.fetch_match_assessments(match_id)
        return _map_match_assessments(frame)
    except Exception:
        logger.exception(
            "Failed to load model assessments for match_id=%s",
            match_id)
        return []


def _map_match_boxscore(match_id: int) -> list[dict[str, Any]] | None:
    """Return player stats for a match or None when unavailable."""
    frame = match_repository.fetch_match_player_stats(match_id)
    if frame.empty:
        return None
    return [
        _map_player_stat_row(row)
        for _, row in frame.iterrows()
    ]


def _map_basic_stats(row: pd.Series) -> dict[str, Any] | None:
    """Map in-match statistics from a match row."""
    if not _has_basic_stats(row):
        return None
    return {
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
        "away_red_cards": _optional_int(row.get("away_team_rc"))
    }


def _map_football_stats_by_period(
        match_id: int,
        sport_id: int | None,
        full_stats: dict[str, Any] | None) -> dict[str, Any] | None:
    """Return period stats for football; other sports stay null."""
    if sport_id != FOOTBALL_SPORT_ID:
        return None
    half_stats = map_football_half_stats(
        match_repository.fetch_football_match_half_stats(match_id))
    return {
        "full": full_stats,
        "first_half": half_stats[FootballMatchPeriod.FIRST_HALF.value],
        "second_half": half_stats[FootballMatchPeriod.SECOND_HALF.value],
        "extra_time": half_stats[FootballMatchPeriod.EXTRA_TIME.value]}


def _football_detail_stats(
        match_id: int,
        sport_id: int | None,
        row: pd.Series) -> tuple[
            dict[str, Any] | None,
            dict[str, Any] | None]:
    """Map full-match stats and the football period availability map."""
    football_stats = None
    if sport_id != HOCKEY_SPORT_ID:
        football_stats = _map_basic_stats(row)
    return football_stats, _map_football_stats_by_period(
        match_id,
        sport_id,
        football_stats)


def _league_has_player_stats(league_id: int) -> bool:
    """Return True when the league exposes football player stats."""
    frame = league_repository.fetch_league_by_id(league_id)
    if frame.empty:
        return False
    value = frame.iloc[0].get("has_player_stats")
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return False
    return bool(int(value))


def _map_team_history(
    team_id: int,
    matches_frame: pd.DataFrame) -> list[dict[str, Any]]:
    """Map played matches to chart-friendly history points."""
    if matches_frame.empty:
        return []

    sport_id = matches_frame.iloc[0].get("sport_id")
    is_hockey = (
        sport_id is not None
        and not (isinstance(sport_id, float) and pd.isna(sport_id))
        and int(sport_id) == HOCKEY_SPORT_ID)
    first_period_map: dict[int, int] = {}
    if is_hockey:
        match_ids = [int(row["id"]) for _, row in matches_frame.iterrows()]
        first_period_map = fetch_first_period_goals(match_ids)

    history: list[dict[str, Any]] = []
    for _, row in matches_frame.iterrows():
        if is_hockey:
            history.append(map_hockey_season_match_point(
                team_id,
                row,
                first_period_goals=first_period_map.get(int(row["id"]))))
        else:
            history.append(_map_season_match_point(team_id, row))
    return history


def get_league_matches(
    league_id: int,
    season_id: int,
    round_num: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    tournament: str | None = None) -> list[dict[str, Any]] | None:
    """Return league matches or None when the league does not exist."""
    if not league_repository.league_exists(league_id):
        return None
    window_from, window_to = resolve_tournament_window(
        league_id,
        season_id,
        tournament)
    date_from, date_to = intersect_date_bounds(
        date_from,
        date_to,
        window_from,
        window_to)
    if date_window_is_empty(date_from, date_to):
        return []
    frame = match_repository.fetch_league_matches(
        league_id=league_id,
        season_id=season_id,
        round_num=round_num,
        date_from=date_from,
        date_to=date_to)
    if frame.empty:
        return []
    special_rounds = league_repository.fetch_special_round_names()
    return [
        _map_match_summary_row(row, special_rounds)
        for _, row in frame.iterrows()
    ]


def get_daily_matches(match_date: date) -> list[dict[str, Any]]:
    """Return daily matches for active leagues with sport and league context."""
    frame = match_repository.fetch_daily_matches(match_date)
    if frame.empty:
        return []
    # nazwy rund specjalnych pobieramy raz dla całego dnia
    special_rounds = league_repository.fetch_special_round_names()
    matches: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        summary = _map_match_summary_row(row, special_rounds)
        summary["league_name"] = str(row["league_name"])
        summary["sport_id"] = int(row["sport_id"])
        summary["sport_name"] = str(row["sport_name"])
        matches.append(summary)
    return matches


def _normalize_team_query(value: str | None) -> str | None:
    """Trim a team query string and treat blanks as missing."""
    if value is None:
        return None
    normalized = " ".join(value.split())
    return normalized or None


def _resolve_team_from_query(
    query: str,
    sport_id: int | None,
    warnings: list[str],
    label: str) -> tuple[int | None, str | None]:
    """Resolve a team name query to the top matching team id."""
    candidates = team_repository.search_teams_by_name(
        query,
        sport_id=sport_id,
        limit=5)
    if candidates.empty:
        warnings.append(f"No team matched {label}={query!r}")
        return None, None
    if len(candidates) > 1:
        names = ", ".join(str(row["name"]) for _, row in candidates.iterrows())
        warnings.append(
            f"Multiple teams matched {label}={query!r}; "
            f"using top match among: {names}")
    top = candidates.iloc[0]
    return int(top["id"]), str(top["name"])


def search_matches(
    *,
    team_a_query: str | None = None,
    team_b_query: str | None = None,
    sport_id: int | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    from_now: bool = True,
    played: bool | None = None,
    page_size: int = DEFAULT_MATCH_SEARCH_LIMIT) -> dict[str, Any]:
    """Search matches by team names with optional date and status filters."""
    normalized_a = _normalize_team_query(team_a_query)
    normalized_b = _normalize_team_query(team_b_query)
    if normalized_a is None and normalized_b is None:
        raise ValueError(
            "At least one of team_a_query or team_b_query is required")

    capped_page_size = max(
        1,
        min(int(page_size), MAX_MATCH_SEARCH_LIMIT))
    warnings: list[str] = []
    team_a_id: int | None = None
    team_a_name: str | None = None
    team_b_id: int | None = None
    team_b_name: str | None = None

    if normalized_a is not None:
        team_a_id, team_a_name = _resolve_team_from_query(
            normalized_a,
            sport_id,
            warnings,
            "team_a_query")
    if normalized_b is not None:
        team_b_id, team_b_name = _resolve_team_from_query(
            normalized_b,
            sport_id,
            warnings,
            "team_b_query")

    filters_applied: dict[str, Any] = {
        "team_a_id": team_a_id,
        "team_b_id": team_b_id,
        "team_a_query": normalized_a,
        "team_b_query": normalized_b,
        "team_a_name": team_a_name,
        "team_b_name": team_b_name,
        "sport_id": sport_id,
        "date_from": date_from,
        "date_to": date_to,
        "from_now": from_now,
        "played": played,
        "page_size": capped_page_size,
        "warnings": warnings
    }

    # para A vs B wymaga obu ID; częściowa resolucja nie degraduje do jednej drużyny
    pair_incomplete = (
        normalized_a is not None
        and normalized_b is not None
        and (team_a_id is None or team_b_id is None))
    if pair_incomplete or (team_a_id is None and team_b_id is None):
        return {
            "matches": [],
            "total_count": 0,
            "filters_applied": filters_applied
        }

    frame = match_repository.search_matches(
        team_a_id=team_a_id,
        team_b_id=team_b_id,
        sport_id=sport_id,
        date_from=date_from,
        date_to=date_to,
        from_now=from_now,
        played=played,
        limit=capped_page_size)
    if frame.empty:
        return {
            "matches": [],
            "total_count": 0,
            "filters_applied": filters_applied
        }

    special_rounds = league_repository.fetch_special_round_names()
    matches = [
        _map_match_summary_row(row, special_rounds)
        for _, row in frame.iterrows()
    ]
    return {
        "matches": matches,
        "total_count": len(matches),
        "filters_applied": filters_applied
    }


_HOCKEY_SECTION_EMPTY = {
    "hockey_stats": None,
    "hockey_lineups": None,
    "hockey_boxscore": None,
    "hockey_game_rating": None,
    "hockey_events": None,
    "hockey_prediction_stage": None,
    "hockey_schedule_context": None,
    "hockey_player_predictions": None
}
_PREMATCH_EMPTY = {
    "hockey_prediction_stage": None,
    "hockey_schedule_context": None
}


def _hockey_lineups_for_match(
    match_id: int,
    roster_frame: pd.DataFrame,
    home_team_id: int,
    home_team_name: str,
    away_team_id: int,
    away_team_name: str,
    is_played: bool) -> dict[str, Any] | None:
    """Use the box score, or the current roster before the game."""
    lineups = map_hockey_lineups(
        roster_frame,
        home_team_id,
        home_team_name,
        away_team_id,
        away_team_name)
    if lineups is not None or is_played:
        return lineups
    roster = match_repository.fetch_hockey_club_rosters(
        home_team_id,
        away_team_id)
    return map_current_roster_lineups(
        roster,
        home_team_id,
        home_team_name,
        away_team_id,
        away_team_name)


def _hockey_score_charts(
        sport_id: int | None,
        match_id: int) -> list[dict[str, Any]]:
    """Goal charts for NHL. Other sports stay on an empty list."""
    if sport_id != HOCKEY_SPORT_ID:
        return []
    return prediction_service.get_hockey_score_charts(match_id)


def _hockey_player_predictions(
    match_id: int,
    home_team_id: int,
    away_team_id: int) -> dict[str, Any] | None:
    """Stored player props, including after the match is played."""
    frame = match_repository.fetch_hockey_player_predictions(
        match_id,
        HOCKEY_PLAYER_PROPS_MODEL_NAME)
    return map_hockey_player_predictions(
        frame,
        home_team_id,
        away_team_id)


def _hockey_prematch_fields(
    match_id: int,
    sport_id: int | None,
    is_played: bool,
    game_date: object,
    home_team_id: int,
    away_team_id: int,
    home_history: pd.DataFrame,
    away_history: pd.DataFrame) -> dict[str, Any]:
    """Schedule context for an unplayed NHL match."""
    if sport_id != HOCKEY_SPORT_ID or is_played:
        return dict(_PREMATCH_EMPTY)
    arenas = match_repository.fetch_hockey_team_arenas()
    return {
        "hockey_prediction_stage": None,
        "hockey_schedule_context": build_hockey_schedule_context(
            home_history,
            away_history,
            arenas,
            match_id=match_id,
            home_team_id=home_team_id,
            away_team_id=away_team_id,
            game_date=game_date)
    }


def _hockey_detail_sections(
    match_id: int,
    row: pd.Series,
    summary: dict[str, Any],
    sport_id: int | None,
    game_date: object,
    home_team_id: int,
    away_team_id: int,
    home_history: pd.DataFrame,
    away_history: pd.DataFrame) -> dict[str, Any]:
    """Stats, lineups, box score, events and prematch fields for NHL."""
    sections = dict(_HOCKEY_SECTION_EMPTY)
    if sport_id != HOCKEY_SPORT_ID:
        return sections
    sections["hockey_stats"] = map_hockey_match_stats(row)
    lineup_frame = match_repository.fetch_hockey_match_lineups(match_id)
    sections["hockey_lineups"] = _hockey_lineups_for_match(
        match_id,
        lineup_frame,
        home_team_id,
        summary["home_team"]["name"],
        away_team_id,
        summary["away_team"]["name"],
        summary["is_played"])
    if summary["is_played"]:
        _fill_played_hockey(
            sections,
            match_id,
            home_team_id,
            away_team_id,
            summary["home_team"]["name"],
            summary["away_team"]["name"])
    sections.update(_hockey_prematch_fields(
        match_id,
        sport_id,
        summary["is_played"],
        game_date,
        home_team_id,
        away_team_id,
        home_history,
        away_history))
    sections["hockey_player_predictions"] = _hockey_player_predictions(
        match_id,
        home_team_id,
        away_team_id)
    return sections


def _fill_played_hockey(
    sections: dict[str, Any],
    match_id: int,
    home_team_id: int,
    away_team_id: int,
    home_team_name: str,
    away_team_name: str) -> None:
    """Attach box score, rating and play-by-play of a finished game."""
    goalies_frame, skaters_frame = (
        match_repository.fetch_hockey_match_boxscore(match_id))
    events_frame = match_repository.fetch_hockey_match_events(match_id)
    if not goalies_frame.empty or not skaters_frame.empty:
        sections["hockey_boxscore"] = map_hockey_boxscore(
            goalies_frame,
            skaters_frame)
        # Odczyt oceny tylko przy niepustym box score.
        players = match_repository.fetch_hockey_game_rating_players(
            match_id)
        save_rate = match_repository.fetch_hockey_season_save_rate(
            match_id)
        sections["hockey_game_rating"] = build_match_rating(
            players,
            events_frame,
            save_rate,
            home_team_id,
            away_team_id,
            home_team_name,
            away_team_name)
    sections["hockey_events"] = map_hockey_match_events(
        events_frame,
        home_team_id)


def _load_analysis_histories(
        home_team_id: int,
        away_team_id: int,
        game_date: object,
        match_id: int,
        analysis_period: FootballMatchPeriod) -> tuple[
            pd.DataFrame,
            pd.DataFrame]:
    """Load prematch histories for the analysis period."""
    home_history_frame = match_repository.fetch_team_matches_before_date(
        home_team_id,
        game_date,
        exclude_match_id=match_id,
        match_period=analysis_period)
    away_history_frame = match_repository.fetch_team_matches_before_date(
        away_team_id,
        game_date,
        exclude_match_id=match_id,
        match_period=analysis_period)
    home_history = matches_with_period_results(
        home_history_frame,
        analysis_period)
    away_history = matches_with_period_results(
        away_history_frame,
        analysis_period)
    return home_history, away_history


def get_match_details(
    match_id: int,
    model_ids: list[int] | None = None,
    match_period: FootballMatchPeriod = FootballMatchPeriod.FULL
) -> dict[str, Any] | None:
    """Return match details or None when the match does not exist."""
    frame = match_repository.fetch_match_by_id(match_id)
    if frame.empty:
        return None

    row = frame.iloc[0]
    special_rounds = league_repository.fetch_special_round_names()
    summary = _map_match_summary_row(row, special_rounds)
    final_predictions = prediction_service.get_match_final_predictions(
        match_id,
        model_ids=model_ids)
    prediction_analysis = prediction_service.get_match_prediction_analysis(
        match_id,
        model_ids=model_ids)
    odds = odds_service.get_match_odds_items(match_id)

    home_team_id = int(row["home_id"])
    away_team_id = int(row["away_id"])
    game_date = row["game_date"]
    has_player_stats = _league_has_player_stats(int(row["league_id"]))
    sport_id = _optional_int(row.get("sport_id"))
    analysis_period = resolve_analysis_match_period(
        sport_id,
        match_period)

    h2h_frame = match_repository.fetch_head_to_head_for_match(
        home_team_id,
        away_team_id,
        exclude_match_id=match_id,
        match_period=analysis_period)
    h2h_frame = matches_with_period_results(
        h2h_frame,
        analysis_period)
    head_to_head = _build_head_to_head_summary(
        home_team_id,
        away_team_id,
        h2h_frame,
        special_rounds)

    home_history_frame, away_history_frame = _load_analysis_histories(
        home_team_id,
        away_team_id,
        game_date,
        match_id,
        analysis_period)

    boxscore = None
    if has_player_stats and summary["is_played"]:
        boxscore = _map_match_boxscore(match_id)

    sport_fields = _match_detail_sport_fields(
        match_id,
        row,
        summary,
        sport_id,
        game_date,
        home_team_id,
        away_team_id,
        home_history_frame,
        away_history_frame)
    has_hockey_boxscore = sport_fields["hockey_boxscore"] is not None

    return {
        **summary,
        "sport_id": sport_id,
        "final_predictions": final_predictions,
        "hockey_score_charts": sport_fields["hockey_score_charts"],
        "prediction_analysis": prediction_analysis,
        "odds": odds,
        "stats": sport_fields["stats"],
        "stats_by_period": sport_fields["stats_by_period"],
        "analysis_period": analysis_period.value,
        "has_player_stats": has_player_stats or has_hockey_boxscore,
        "head_to_head": head_to_head,
        "home_team_history": _map_team_history(
            home_team_id,
            home_history_frame),
        "away_team_history": _map_team_history(
            away_team_id,
            away_history_frame),
        "boxscore": boxscore,
        **{
            key: sport_fields[key]
            for key in (
                "hockey_stats",
                "hockey_lineups",
                "hockey_boxscore",
                "hockey_game_rating",
                "hockey_events",
                "hockey_prediction_stage",
                "hockey_schedule_context",
                "hockey_player_predictions",
                "basketball_lineups",
                "football_lineups")
        },
        "model_assessments": _safe_fetch_match_assessments(match_id)
    }


def _match_detail_sport_fields(
        match_id: int,
        row: pd.Series,
        summary: dict[str, Any],
        sport_id: int | None,
        game_date: object,
        home_team_id: int,
        away_team_id: int,
        home_history_frame: pd.DataFrame,
        away_history_frame: pd.DataFrame) -> dict[str, Any]:
    """Collect sport-specific stats, lineups and hockey extras."""
    football_stats, stats_by_period = _football_detail_stats(
        match_id,
        sport_id,
        row)
    hockey = _hockey_detail_sections(
        match_id,
        row,
        summary,
        sport_id,
        game_date,
        home_team_id,
        away_team_id,
        home_history_frame,
        away_history_frame)
    basketball_lineups = None
    if sport_id == BASKETBALL_SPORT_ID:
        lineup_frame = match_repository.fetch_basketball_match_lineups(
            match_id)
        basketball_lineups = map_basketball_lineups(
            lineup_frame,
            home_team_id,
            summary["home_team"]["name"],
            away_team_id,
            summary["away_team"]["name"])
    football_lineups = None
    if sport_id == FOOTBALL_SPORT_ID:
        lineup_frame = match_repository.fetch_football_match_lineups(
            match_id)
        football_lineups = map_football_lineups(
            lineup_frame,
            home_team_id,
            summary["home_team"]["name"],
            away_team_id,
            summary["away_team"]["name"])
    return {
        "hockey_score_charts": _hockey_score_charts(sport_id, match_id),
        "stats": football_stats,
        "stats_by_period": stats_by_period,
        "basketball_lineups": basketball_lineups,
        "football_lineups": football_lineups,
        **hockey
    }
