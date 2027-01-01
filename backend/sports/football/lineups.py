"""Map football match lineup rows into home and away sheets."""

from __future__ import annotations

from typing import Any

import pandas as pd


def _optional_int(value: object) -> int | None:
    """Convert nullable numeric values to integers."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    return int(value)


def _optional_str(value: object) -> str | None:
    """Return a stripped string, or None when missing."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    text = str(value).strip()
    if not text:
        return None
    return text


def _flag(value: object) -> bool:
    """Return True only when the stored flag is exactly 1."""
    return _optional_int(value) == 1


def _player_name(row: pd.Series) -> str:
    """Prefer the matched player name, then the Flashscore label."""
    matched = _optional_str(row.get("player_name"))
    if matched is not None:
        return matched
    flash_name = _optional_str(row.get("flash_name"))
    if flash_name is not None:
        return flash_name
    return ""


def _map_player_row(row: pd.Series) -> dict[str, Any]:
    """Map one football lineup player row."""
    return {
        "player_id": _optional_int(row.get("player_id")),
        "player_name": _player_name(row),
        "flash_id": _optional_str(row.get("flash_id")),
        "shirt_number": _optional_int(row.get("shirt_number")),
        "is_starter": _flag(row.get("is_starter")),
        "line_index": _optional_int(row.get("line_index")),
        "slot_index": _optional_int(row.get("slot_index")),
        "came_on": _flag(row.get("came_on")),
        "minute_on": _optional_int(row.get("minute_on")),
        "minute_off": _optional_int(row.get("minute_off")),
        "replaced_player_id": _optional_int(row.get("replaced_player_id")),
        "replaced_flash_id": _optional_str(row.get("replaced_flash_id")),
        "position": _optional_str(row.get("position")),
        "minutes_played": _optional_int(row.get("minutes_played"))
    }


def _starter_sort_key(player: dict[str, Any]) -> tuple[int, int, int, int]:
    """Order starters by pitch row, then slot, then shirt number."""
    line_index = player["line_index"]
    slot_index = player["slot_index"]
    shirt_number = player["shirt_number"]
    return (
        1 if line_index is None else 0,
        0 if line_index is None else line_index,
        0 if slot_index is None else slot_index,
        0 if shirt_number is None else shirt_number
    )


def _bench_sort_key(player: dict[str, Any]) -> tuple[int, int, str]:
    """Order the bench by shirt number, then display name."""
    shirt_number = player["shirt_number"]
    return (
        1 if shirt_number is None else 0,
        0 if shirt_number is None else shirt_number,
        player["player_name"]
    )


def _team_formation(rows: list[pd.Series]) -> str | None:
    """Return the first stored formation for the team."""
    for row in rows:
        formation = _optional_str(row.get("formation"))
        if formation is not None:
            return formation
    return None


def _team_lineup(
    frame: pd.DataFrame,
    team_id: int,
    team_name: str) -> dict[str, Any]:
    """Collect starters, bench and formation for one team."""
    team_rows: list[pd.Series] = []
    starters: list[dict[str, Any]] = []
    bench: list[dict[str, Any]] = []
    for _, row in frame.iterrows():
        row_team_id = _optional_int(row.get("team_id"))
        if row_team_id != team_id:
            continue
        team_rows.append(row)
        player = _map_player_row(row)
        if player["is_starter"]:
            starters.append(player)
        else:
            bench.append(player)
    starters.sort(key=_starter_sort_key)
    bench.sort(key=_bench_sort_key)
    return {
        "team_id": team_id,
        "team_name": team_name,
        "formation": _team_formation(team_rows),
        "starters": starters,
        "bench": bench
    }


def map_football_lineups(
    frame: pd.DataFrame,
    home_team_id: int,
    home_team_name: str,
    away_team_id: int,
    away_team_name: str) -> dict[str, Any] | None:
    """Group lineup rows into home/away sheets, or None if empty."""
    if frame.empty:
        return None
    return {
        "home": _team_lineup(frame, home_team_id, home_team_name),
        "away": _team_lineup(frame, away_team_id, away_team_name)
    }
