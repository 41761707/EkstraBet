"""Report whether results, odds and predictions are in the database.

``--date`` is the reference day and defaults to today. Results are
checked for the previous day. Odds and predictions are checked for the
reference day. Football and the NHL are reported separately. Gaps are
warnings in the summary. The process still exits 0.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from datetime import date
from datetime import datetime
from datetime import timedelta
from pathlib import Path


# Piłka to sport_id 1. NHL to liga 45, nie cały hokej.
FOOTBALL_SPORT_ID = 1
NHL_LEAGUE_ID = 45
_FOOTBALL_LABEL = "Piłka nożna"
_NHL_LABEL = "NHL"

_REPO_ROOT = Path(__file__).resolve().parent.parent

_MATCHES_SQL = """
    SELECT
        m.id AS match_id,
        m.sport_id AS sport_id,
        m.league AS league_id,
        l.name AS league_name,
        ht.name AS home_name,
        at.name AS away_name,
        m.game_date AS game_date,
        CASE
            WHEN m.result IS NOT NULL AND m.result <> '0' THEN 1
            ELSE 0
        END AS has_result,
        CASE
            WHEN EXISTS (
                SELECT 1 FROM odds o WHERE o.match_id = m.id
            ) THEN 1
            ELSE 0
        END AS has_odds,
        CASE
            WHEN EXISTS (
                SELECT 1 FROM predictions p WHERE p.match_id = m.id
            ) THEN 1
            ELSE 0
        END AS has_predictions
    FROM matches m
    LEFT JOIN leagues l ON l.id = m.league
    LEFT JOIN teams ht ON ht.id = m.home_team
    LEFT JOIN teams at ON at.id = m.away_team
    WHERE m.game_date >= %s
      AND m.game_date < %s
      AND (m.sport_id = %s OR m.league = %s)
    ORDER BY m.game_date, m.id
"""


@dataclass(frozen=True)
class MatchRow:
    """One football or NHL match inside the two-day window."""

    match_id: int
    sport_id: int
    league_id: int | None
    league_name: str
    home_name: str
    away_name: str
    game_date: datetime
    has_result: bool
    has_odds: bool
    has_predictions: bool


@dataclass(frozen=True)
class Gap:
    """A match that is missing the thing currently being checked."""

    match_id: int
    league_name: str
    kickoff: datetime
    home_name: str
    away_name: str


@dataclass(frozen=True)
class Check:
    """Coverage of one scope, such as football results."""

    label: str
    total: int
    ready: int
    gaps: tuple[Gap, ...]


@dataclass(frozen=True)
class Report:
    """The three checks for one reference day."""

    reference_day: date
    previous_day: date
    results: tuple[Check, Check]
    odds: tuple[Check, Check]
    predictions: tuple[Check, Check]


def build_report(reference_day: date, rows: list[MatchRow]) -> Report:
    """Split rows into yesterday's results and today's odds and predictions."""
    previous = reference_day - timedelta(days=1)
    yesterday = [row for row in rows if _on_day(row.game_date, previous)]
    today = [row for row in rows if _on_day(row.game_date, reference_day)]
    return Report(
        reference_day=reference_day,
        previous_day=previous,
        results=_scopes(yesterday, "has_result"),
        odds=_scopes(today, "has_odds"),
        predictions=_scopes(today, "has_predictions"))


def format_report(report: Report) -> str:
    """Render the report as a short Polish status text."""
    lines = [
        f"Raport na {report.reference_day.isoformat()}",
        (
            f"Wyniki z {report.previous_day.isoformat()}. "
            f"Kursy i predykcje na {report.reference_day.isoformat()}."),
        "",
        f"Wyniki z {report.previous_day.isoformat()}"]
    lines.extend(_format_checks(report.results, "wynik"))
    lines.append("")
    lines.append(f"Kursy na {report.reference_day.isoformat()}")
    lines.extend(_format_checks(report.odds, "kurs"))
    lines.append("")
    lines.append(f"Predykcje na {report.reference_day.isoformat()}")
    lines.extend(_format_checks(report.predictions, "predykcję"))
    lines.append("")
    lines.append("Podsumowanie")
    lines.extend(_summary_lines(report))
    return "\n".join(lines)


def _scopes(
        rows: list[MatchRow],
        flag: str) -> tuple[Check, Check]:
    football = [row for row in rows if _is_football(row)]
    nhl = [row for row in rows if _is_nhl(row)]
    return (
        _check(football, _FOOTBALL_LABEL, flag),
        _check(nhl, _NHL_LABEL, flag))


def _check(rows: list[MatchRow], label: str, flag: str) -> Check:
    gaps = tuple(_gap(row) for row in rows if not getattr(row, flag))
    ready = len(rows) - len(gaps)
    return Check(label, len(rows), ready, gaps)


def _gap(row: MatchRow) -> Gap:
    return Gap(
        match_id=row.match_id,
        league_name=row.league_name,
        kickoff=row.game_date,
        home_name=row.home_name,
        away_name=row.away_name)


def _is_football(row: MatchRow) -> bool:
    return (
        row.sport_id == FOOTBALL_SPORT_ID
        and row.league_id != NHL_LEAGUE_ID)


def _is_nhl(row: MatchRow) -> bool:
    return row.league_id == NHL_LEAGUE_ID


def _on_day(moment: datetime | date, day: date) -> bool:
    if isinstance(moment, datetime):
        return moment.date() == day
    return moment == day


def _format_checks(checks: tuple[Check, Check], noun: str) -> list[str]:
    lines: list[str] = []
    for check in checks:
        lines.extend(_format_check(check, noun))
    return lines


def _format_check(check: Check, noun: str) -> list[str]:
    if check.total == 0:
        status = "UWAGA"
        detail = "brak meczów w bazie"
    elif check.gaps:
        status = "UWAGA"
        detail = f"{check.ready}/{check.total} ma {noun}"
    else:
        status = "OK"
        detail = f"{check.total}/{check.total} ma {noun}"
    lines = [f"  {status:<5}  {check.label}: {detail}"]
    if check.gaps:
        lines.extend(_format_gaps(check.gaps))
    return lines


def _format_gaps(gaps: tuple[Gap, ...]) -> list[str]:
    lines: list[str] = []
    for league_name, items in _group_gaps(gaps):
        lines.append(f"         {league_name} ({len(items)})")
        for item in items:
            stamp = item.kickoff.strftime("%H:%M")
            lines.append(
                f"           {stamp}  {item.home_name} - "
                f"{item.away_name}  (id {item.match_id})")
    return lines


def _group_gaps(gaps: tuple[Gap, ...]) -> list[tuple[str, list[Gap]]]:
    grouped: dict[str, list[Gap]] = {}
    order: list[str] = []
    for gap in gaps:
        bucket = grouped.get(gap.league_name)
        if bucket is None:
            bucket = []
            grouped[gap.league_name] = bucket
            order.append(gap.league_name)
        bucket.append(gap)
    return [(name, grouped[name]) for name in order]


def _summary_lines(report: Report) -> list[str]:
    notes = [
        note
        for note in (
            _problem(report.results, report.previous_day, "wyniki"),
            _problem(report.odds, report.reference_day, "kursy"),
            _problem(
                report.predictions,
                report.reference_day,
                "predykcje"))
        if note is not None]
    flat = [line for group in notes for line in group]
    if not flat:
        return ["  Komplet."]
    return flat


def _problem(
        checks: tuple[Check, Check],
        day: date,
        topic: str) -> list[str] | None:
    lines = []
    for check in checks:
        if check.total == 0:
            lines.append(
                f"  UWAGA  {topic} {day.isoformat()}, "
                f"{check.label}: brak meczów w bazie")
        elif check.gaps:
            missing = len(check.gaps)
            lines.append(
                f"  UWAGA  {topic} {day.isoformat()}, "
                f"{check.label}: brakuje {missing} z {check.total}")
    if not lines:
        return None
    return lines


def _ensure_repo_on_path() -> None:
    """Allow ``backend`` imports when the script is launched by path."""
    root = str(_REPO_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)


def fetch_matches(reference_day: date) -> list[MatchRow]:
    """Load football and NHL matches for the previous day and this day."""
    _ensure_repo_on_path()
    from backend.database import get_db_connection

    previous = reference_day - timedelta(days=1)
    end = reference_day + timedelta(days=1)
    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                _MATCHES_SQL,
                (previous, end, FOOTBALL_SPORT_ID, NHL_LEAGUE_ID))
            raw_rows = cursor.fetchall()
        finally:
            cursor.close()
    return [_row_from_db(raw) for raw in raw_rows]


def _row_from_db(raw: dict) -> MatchRow:
    kickoff = raw["game_date"]
    if isinstance(kickoff, str):
        kickoff = datetime.fromisoformat(kickoff)
    league_id = raw["league_id"]
    return MatchRow(
        match_id=int(raw["match_id"]),
        sport_id=int(raw["sport_id"]),
        league_id=None if league_id is None else int(league_id),
        league_name=raw["league_name"] or "bez ligi",
        home_name=raw["home_name"] or "?",
        away_name=raw["away_name"] or "?",
        game_date=kickoff,
        has_result=bool(int(raw["has_result"])),
        has_odds=bool(int(raw["has_odds"])),
        has_predictions=bool(int(raw["has_predictions"])))


def _configure_stdio_utf8() -> None:
    """Keep Polish letters intact in a Windows console."""
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8")


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Report yesterday's results and today's odds and "
            "predictions for football and the NHL"))
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        default=None,
        help="Reference day YYYY-MM-DD. Defaults to today.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Print the status report. Always return 0."""
    _configure_stdio_utf8()
    args = _parse_args(argv)
    day = date.today() if args.date is None else args.date
    print(format_report(build_report(day, fetch_matches(day))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
