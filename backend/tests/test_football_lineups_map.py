"""Unit tests for football match lineup mapping."""

from __future__ import annotations

import unittest
from typing import Any

import pandas as pd

from api.schemas.match import FootballMatchLineups
from backend.sports.football.lineups import map_football_lineups


HOME_TEAM_ID = 9
AWAY_TEAM_ID = 8
HOME_TEAM_NAME = "Piast Gliwice"
AWAY_TEAM_NAME = "Zaglebie Lubin"
FOREIGN_TEAM_ID = 99


def _player_row(
    *,
    player_id: object,
    player_name: str,
    team_id: int,
    formation: object = "4-4-2",
    shirt_number: object = 10,
    is_starter: object = 1,
    line_index: object = 1,
    slot_index: object = 0,
    came_on: object = 0,
    minute_on: object = None,
    minute_off: object = None,
    replaced_player_id: object = None,
    flash_id: object = "flash-1",
    replaced_flash_id: object = None,
    position: object = "MID",
    minutes_played: object = 90) -> dict[str, object]:
    """Build one lineup row as returned by the repository query."""
    team_name = HOME_TEAM_NAME
    team_formation = formation
    if team_id != HOME_TEAM_ID:
        team_name = AWAY_TEAM_NAME
        if formation == "4-4-2":
            team_formation = "5-4-1"
    return {
        "player_id": player_id,
        "player_name": player_name,
        "flash_id": flash_id,
        "flash_name": player_name,
        "team_id": team_id,
        "team_name": team_name,
        "formation": team_formation,
        "shirt_number": shirt_number,
        "is_starter": is_starter,
        "line_index": line_index,
        "slot_index": slot_index,
        "came_on": came_on,
        "minute_on": minute_on,
        "minute_off": minute_off,
        "replaced_player_id": replaced_player_id,
        "replaced_flash_id": replaced_flash_id,
        "position": position,
        "minutes_played": minutes_played
    }


def _map_lineups(frame: pd.DataFrame) -> dict[str, Any] | None:
    """Map lineup rows with the default home and away teams."""
    return map_football_lineups(
        frame,
        HOME_TEAM_ID,
        HOME_TEAM_NAME,
        AWAY_TEAM_ID,
        AWAY_TEAM_NAME)


class TestMapFootballLineups(unittest.TestCase):
    """Tests for grouping football lineup rows into home and away."""

    def test_map_football_lineups_splits_starters_and_bench(self) -> None:
        frame = pd.DataFrame([
            _player_row(
                player_id=101,
                player_name="Franty",
                team_id=HOME_TEAM_ID,
                shirt_number=1,
                line_index=0,
                slot_index=0,
                position="GK"),
            _player_row(
                player_id=102,
                player_name="Katsantonis",
                team_id=HOME_TEAM_ID,
                shirt_number=70,
                is_starter=0,
                line_index=None,
                slot_index=None,
                came_on=1,
                minute_on=76,
                replaced_player_id=103,
                flash_id="on-76",
                replaced_flash_id="off-76",
                position="FW",
                minutes_played=14),
            _player_row(
                player_id=201,
                player_name="Alomerovic",
                team_id=AWAY_TEAM_ID,
                shirt_number=33,
                line_index=0,
                slot_index=0,
                position="GK")
        ])

        payload = _map_lineups(frame)
        assert payload is not None
        FootballMatchLineups.model_validate(payload)

        home = payload["home"]
        away = payload["away"]
        self.assertEqual(home["team_id"], HOME_TEAM_ID)
        self.assertEqual(home["team_name"], HOME_TEAM_NAME)
        self.assertEqual(home["formation"], "4-4-2")
        self.assertEqual(len(home["starters"]), 1)
        self.assertEqual(home["starters"][0]["player_name"], "Franty")
        self.assertTrue(home["starters"][0]["is_starter"])
        self.assertEqual(home["starters"][0]["position"], "GK")
        self.assertEqual(len(home["bench"]), 1)
        bench_player = home["bench"][0]
        self.assertEqual(bench_player["player_name"], "Katsantonis")
        self.assertFalse(bench_player["is_starter"])
        self.assertTrue(bench_player["came_on"])
        self.assertEqual(bench_player["minute_on"], 76)
        self.assertEqual(bench_player["replaced_player_id"], 103)
        self.assertEqual(bench_player["flash_id"], "on-76")
        self.assertEqual(bench_player["replaced_flash_id"], "off-76")
        self.assertEqual(bench_player["minutes_played"], 14)
        self.assertEqual(away["formation"], "5-4-1")
        self.assertEqual(away["starters"][0]["player_id"], 201)
        self.assertEqual(away["bench"], [])

    def test_map_football_lineups_keeps_unmatched_player_id_null(
        self) -> None:
        frame = pd.DataFrame([
            _player_row(
                player_id=None,
                player_name="Wozniak A.",
                team_id=HOME_TEAM_ID,
                shirt_number=11,
                is_starter=0,
                line_index=None,
                slot_index=None,
                position=None,
                minutes_played=None),
            _player_row(
                player_id=float("nan"),
                player_name="Bonecki S.",
                team_id=HOME_TEAM_ID,
                shirt_number=14,
                is_starter=0,
                line_index=None,
                slot_index=None,
                position=float("nan"),
                minutes_played=float("nan"))
        ])

        payload = _map_lineups(frame)
        assert payload is not None
        bench = payload["home"]["bench"]
        self.assertEqual(len(bench), 2)
        self.assertIsNone(bench[0]["player_id"])
        self.assertEqual(bench[0]["player_name"], "Wozniak A.")
        self.assertIsNone(bench[0]["position"])
        self.assertIsNone(bench[0]["minutes_played"])
        self.assertIsNone(bench[1]["player_id"])
        self.assertIsNone(bench[1]["minutes_played"])

    def test_map_football_lineups_returns_none_for_empty_frame(
        self) -> None:
        self.assertIsNone(_map_lineups(pd.DataFrame()))

    def test_map_football_lineups_skips_foreign_team(self) -> None:
        frame = pd.DataFrame([
            _player_row(
                player_id=101,
                player_name="Franty",
                team_id=HOME_TEAM_ID),
            _player_row(
                player_id=999,
                player_name="Visitor",
                team_id=FOREIGN_TEAM_ID)
        ])

        payload = _map_lineups(frame)
        assert payload is not None
        self.assertEqual(len(payload["home"]["starters"]), 1)
        self.assertEqual(payload["away"]["starters"], [])
        self.assertEqual(payload["away"]["bench"], [])
        self.assertIsNone(payload["away"]["formation"])
        self.assertEqual(payload["away"]["team_id"], AWAY_TEAM_ID)


if __name__ == "__main__":
    unittest.main()
