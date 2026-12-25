"""Split a double-tournament season into Apertura and Clausura."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from datetime import datetime
from datetime import timedelta
from typing import Any

import pandas as pd

from backend.repositories import league_repository


OPENING_ROUND = 1
KNOCKOUT_ROUND = 900
TOURNAMENT_APERTURA = "apertura"
TOURNAMENT_CLAUSURA = "clausura"
TOURNAMENT_LABELS = {
    TOURNAMENT_APERTURA: "Apertura",
    TOURNAMENT_CLAUSURA: "Clausura"
}
_TOURNAMENT_KEYS = (TOURNAMENT_APERTURA, TOURNAMENT_CLAUSURA)


class UnknownTournamentError(ValueError):
    """Raised when the requested tournament is not available."""


@dataclass(frozen=True)
class MatchStamp:
    """One dated match used to detect a tournament restart."""

    match_id: int
    round_number: int
    game_date: date


def clausura_start_date(stamps: list[MatchStamp]) -> date | None:
    """Return the date when round 1 restarts after knockout play.

    The first opening round starts the search. A later opening
    round counts only after a knockout match. A postponed opening
    match before playoffs does not start Clausura.
    """
    ordered = sorted(
        stamps,
        key=lambda stamp: (stamp.game_date, stamp.match_id))
    seen_opening = False
    seen_knockout = False
    for stamp in ordered:
        if not seen_opening:
            if stamp.round_number == OPENING_ROUND:
                seen_opening = True
            continue
        if not seen_knockout:
            if stamp.round_number >= KNOCKOUT_ROUND:
                seen_knockout = True
            continue
        if stamp.round_number == OPENING_ROUND:
            return stamp.game_date
    return None


def default_tournament(
        stamps: list[MatchStamp],
        clausura_start: date) -> str:
    """Return the tournament that contains the latest dated match."""
    latest = max(stamp.game_date for stamp in stamps)
    if latest >= clausura_start:
        return TOURNAMENT_CLAUSURA
    return TOURNAMENT_APERTURA


def tournament_date_window(
        clausura_start: date,
        tournament: str) -> tuple[date | None, date | None]:
    """Return inclusive date bounds for one tournament half."""
    if tournament == TOURNAMENT_APERTURA:
        return None, clausura_start - timedelta(days=1)
    if tournament == TOURNAMENT_CLAUSURA:
        return clausura_start, None
    raise UnknownTournamentError(
        f"Tournament {tournament} is not available")


def stamps_from_frame(frame: pd.DataFrame) -> list[MatchStamp]:
    """Map calendar rows and skip matches without a date."""
    stamps: list[MatchStamp] = []
    if frame.empty:
        return stamps
    for _, row in frame.iterrows():
        game_date = _to_date(row["game_date"])
        if game_date is None:
            continue
        stamps.append(MatchStamp(
            match_id=int(row["match_id"]),
            round_number=int(row["round_number"]),
            game_date=game_date))
    return stamps


def load_season_stamps(
        league_id: int,
        season_id: int) -> list[MatchStamp]:
    """Load dated matches for one league season."""
    frame = league_repository.fetch_season_match_stamps(
        league_id,
        season_id)
    return stamps_from_frame(frame)


def get_season_tournaments(
        league_id: int,
        season_id: int) -> dict[str, Any] | None:
    """Return tournament options or None when the league is missing."""
    if not league_repository.league_exists(league_id):
        return None
    stamps = load_season_stamps(league_id, season_id)
    start = clausura_start_date(stamps)
    if start is None:
        return {
            "league_id": league_id,
            "season_id": season_id,
            "tournaments": [],
            "default_tournament": None
        }
    tournaments = [
        {
            "key": key,
            "label": TOURNAMENT_LABELS[key]
        }
        for key in _TOURNAMENT_KEYS
    ]
    return {
        "league_id": league_id,
        "season_id": season_id,
        "tournaments": tournaments,
        "default_tournament": default_tournament(stamps, start)
    }


def resolve_tournament_window(
        league_id: int,
        season_id: int,
        tournament: str | None) -> tuple[date | None, date | None]:
    """Return date bounds for a requested tournament.

    An omitted tournament leaves the whole season unfiltered.
    """
    if tournament is None:
        return None, None
    stamps = load_season_stamps(league_id, season_id)
    start = clausura_start_date(stamps)
    if start is None or tournament not in _TOURNAMENT_KEYS:
        raise UnknownTournamentError(
            f"Tournament {tournament} is not available")
    return tournament_date_window(start, tournament)


def intersect_date_bounds(
        left_from: date | None,
        left_to: date | None,
        right_from: date | None,
        right_to: date | None) -> tuple[date | None, date | None]:
    """Return the overlapping inclusive date window."""
    date_from = _later_date(left_from, right_from)
    date_to = _earlier_date(left_to, right_to)
    return date_from, date_to


def date_window_is_empty(
        date_from: date | None,
        date_to: date | None) -> bool:
    """Return True when the inclusive window cannot contain a day."""
    if date_from is None or date_to is None:
        return False
    return date_from > date_to


def _later_date(
        left: date | None,
        right: date | None) -> date | None:
    if left is None:
        return right
    if right is None:
        return left
    return max(left, right)


def _earlier_date(
        left: date | None,
        right: date | None) -> date | None:
    if left is None:
        return right
    if right is None:
        return left
    return min(left, right)


def _to_date(value: object) -> date | None:
    """Convert a database date value, or None when it is missing."""
    if value is None or pd.isna(value):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, pd.Timestamp):
        return value.date()
    parsed = pd.to_datetime(value, errors="coerce")
    if pd.isna(parsed):
        return None
    return parsed.date()
