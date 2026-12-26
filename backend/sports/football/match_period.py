"""Football match period values used by API filters and half-stat rows."""

from __future__ import annotations

from enum import StrEnum


class FootballMatchPeriod(StrEnum):
    """API values for a football match slice."""

    FULL = "full"
    FIRST_HALF = "first_half"
    SECOND_HALF = "second_half"
    EXTRA_TIME = "extra_time"


_DB_PERIOD_BY_MATCH_PERIOD = {
    FootballMatchPeriod.FIRST_HALF: 1,
    FootballMatchPeriod.SECOND_HALF: 2,
    FootballMatchPeriod.EXTRA_TIME: 3}
_MATCH_PERIOD_BY_DB = {
    db_period: match_period
    for match_period, db_period in _DB_PERIOD_BY_MATCH_PERIOD.items()}


def parse_football_match_period(
        value: str | FootballMatchPeriod | None) -> FootballMatchPeriod:
    """Return a period enum from an API value.

    Missing or empty input means the full match. Unknown values raise
    ``ValueError`` so a raw query string never reaches SQL.
    """
    if value is None or value == "":
        return FootballMatchPeriod.FULL
    if isinstance(value, FootballMatchPeriod):
        return value
    try:
        return FootballMatchPeriod(value)
    except ValueError as exc:
        raise ValueError(
            f"Unsupported football match period: {value}") from exc


def football_match_period_db_value(
        period: FootballMatchPeriod) -> int | None:
    """Return ``1``/``2``/``3`` for a half-stat period, or ``None`` for full."""
    return _DB_PERIOD_BY_MATCH_PERIOD.get(period)


def football_match_period_from_db(
        period: int) -> FootballMatchPeriod | None:
    """Return the API period for a stored ``period`` number."""
    return _MATCH_PERIOD_BY_DB.get(period)
