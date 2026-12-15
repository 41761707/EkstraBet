"""Predict football leagues that still have no predictions on one day.

Reads matches for ``--date`` (default: today). A league with at least
one unplayed match and no row in ``predictions`` is predicted in full:
``predict-batch`` for that league, every upcoming match the model can
score, without a date window.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import date
from datetime import timedelta
from pathlib import Path
from typing import Callable


# Bat ładuje wyłącznie piłkę (sport_id=1) i odrzuca Ligę Mistrzów.
FOOTBALL_SPORT_ID = 1
CHAMPIONS_LEAGUE_ID = 42

_REPO_ROOT = Path(__file__).resolve().parent.parent
_PREDICT_BAT = (
    _REPO_ROOT / "models" / "scripts" / "run_future_events.bat")

_LEAGUES_SQL = """
    SELECT m.league AS league_id, COUNT(*) AS match_count
    FROM matches m
    WHERE m.sport_id = %s
      AND m.league IS NOT NULL
      AND m.league <> %s
      AND (m.result = '0' OR m.result IS NULL)
      AND m.game_date >= %s
      AND m.game_date < %s
      AND NOT EXISTS (
          SELECT 1
          FROM predictions p
          WHERE p.match_id = m.id
      )
    GROUP BY m.league
    ORDER BY m.league
"""


def day_window(day: date) -> tuple[date, date]:
    """Return ``[day, next day)`` bounds for the missing-prediction query."""
    return (day, day + timedelta(days=1))


def leagues_query_params(day: date) -> tuple[int, int, date, date]:
    """Return bound parameters for the missing-prediction league query."""
    start, end = day_window(day)
    return (FOOTBALL_SPORT_ID, CHAMPIONS_LEAGUE_ID, start, end)


def predict_batch_args(league_id: int) -> list[str]:
    """Build ``predict-batch`` arguments for every upcoming match in a league."""
    return [
        "predict-batch",
        "--write-db",
        "--select-finals",
        "--league-id",
        str(league_id)]


def _ensure_repo_on_path() -> None:
    """Allow ``backend`` imports when the script is launched by path."""
    root = str(_REPO_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)


def fetch_leagues_without_predictions(
        day: date) -> list[tuple[int, int]]:
    """Return ``(league_id, match_count)`` for matches still unpredicted."""
    _ensure_repo_on_path()
    from backend.database import get_db_connection

    with get_db_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(_LEAGUES_SQL, leagues_query_params(day))
            rows = cursor.fetchall()
        finally:
            cursor.close()
    return [
        (int(row["league_id"]), int(row["match_count"]))
        for row in rows]


def run_for_leagues(
        day: date,
        leagues: list[tuple[int, int]],
        runner: Callable[[list[str]], int]) -> int:
    """Run one batch per league. Return 1 when any league fails."""
    if not leagues:
        print(f"No matches without predictions on {day.isoformat()}")
        return 0
    failed = 0
    for league_id, match_count in leagues:
        args = predict_batch_args(league_id)
        print(
            f"league_id={league_id} missing_today={match_count} "
            f"{' '.join(args)}")
        code = runner(args)
        if code != 0:
            failed += 1
            print(
                f"league_id={league_id} failed exit={code}",
                file=sys.stderr)
    print(f"leagues={len(leagues)} failed={failed}")
    if failed:
        return 1
    return 0


def bat_command(args: list[str]) -> list[str]:
    """Wrap batch arguments so ``cmd`` can launch the ``.bat`` file."""
    payload = subprocess.list2cmdline([str(_PREDICT_BAT), *args])
    return ["cmd", "/c", payload]


def execute_predict_batch(args: list[str]) -> int:
    """Run ``run_future_events.bat`` and return its exit code."""
    completed = subprocess.run(bat_command(args), cwd=_REPO_ROOT)
    return int(completed.returncode)


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "When a league has unpredicted matches on one day, "
            "predict every upcoming match in that league"))
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        default=None,
        help="Match day YYYY-MM-DD. Defaults to today.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Predict full leagues that still lack predictions on a day."""
    args = _parse_args(argv)
    day = date.today() if args.date is None else args.date
    leagues = fetch_leagues_without_predictions(day)
    return run_for_leagues(day, leagues, execute_predict_batch)


if __name__ == "__main__":
    sys.exit(main())
