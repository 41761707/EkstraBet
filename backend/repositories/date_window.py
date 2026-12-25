"""Optional inclusive game-date bounds for league-season reads."""

from __future__ import annotations

from datetime import date


def game_date_window_sql(
        date_from: date | None,
        date_to: date | None,
        column: str = "game_date") -> tuple[str, tuple[date, ...]]:
    """Return an AND-clause and params for inclusive date bounds."""
    clauses: list[str] = []
    params: list[date] = []
    if date_from is not None:
        clauses.append(f"CAST({column} AS DATE) >= %s")
        params.append(date_from)
    if date_to is not None:
        clauses.append(f"CAST({column} AS DATE) <= %s")
        params.append(date_to)
    if not clauses:
        return "", ()
    return " AND " + " AND ".join(clauses), tuple(params)
