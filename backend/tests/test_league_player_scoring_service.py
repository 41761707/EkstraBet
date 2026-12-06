"""Service gate for league player scoring."""

from __future__ import annotations

import pandas as pd
import pytest

from backend.services.league_player_scoring_service import (
    LeaguePlayerScoringUnavailableError)
from backend.services.league_player_scoring_service import (
    get_league_player_scoring)

LEAGUE_ID = 1
SEASON_ID = 13


def _league(sport_id: object, has_player_stats: object) -> pd.DataFrame:
    return pd.DataFrame([{
        "sport_id": sport_id,
        "has_player_stats": has_player_stats}])


def _row() -> pd.DataFrame:
    return pd.DataFrame([{
        "player_id": 10,
        "player_name": "Jan Nowak",
        "team_id": 4,
        "team_name": "Legia",
        "goals": 2,
        "assists": 1,
        "points": 0}])


def _install(
        monkeypatch,
        league: pd.DataFrame,
        football_calls: list[tuple[object, ...]],
        hockey_calls: list[tuple[object, ...]],
        stats: pd.DataFrame | None = None) -> None:
    payload = stats if stats is not None else _row()

    def football(league_id: int, season_id: int) -> pd.DataFrame:
        football_calls.append((league_id, season_id))
        return payload

    def hockey(
            league_id: int,
            season_id: int,
            phase: int | None) -> pd.DataFrame:
        hockey_calls.append((league_id, season_id, phase))
        return payload

    monkeypatch.setattr(
        "backend.services.league_player_scoring_service"
        ".league_repository.fetch_league_by_id",
        lambda league_id: league)
    monkeypatch.setattr(
        "backend.services.league_player_scoring_service"
        ".fetch_football_player_scoring",
        football)
    monkeypatch.setattr(
        "backend.services.league_player_scoring_service"
        ".fetch_hockey_player_scoring",
        hockey)


def test_missing_league_skips_scoring_queries(monkeypatch) -> None:
    football_calls: list[tuple[object, ...]] = []
    hockey_calls: list[tuple[object, ...]] = []
    _install(monkeypatch, pd.DataFrame(), football_calls, hockey_calls)

    assert get_league_player_scoring(LEAGUE_ID, SEASON_ID, None) is None
    assert football_calls == []
    assert hockey_calls == []


def test_football_flag_maps_points_and_ignores_phase(monkeypatch) -> None:
    football_calls: list[tuple[object, ...]] = []
    hockey_calls: list[tuple[object, ...]] = []
    _install(
        monkeypatch,
        _league(1, 1),
        football_calls,
        hockey_calls)

    payload = get_league_player_scoring(LEAGUE_ID, SEASON_ID, 200)

    assert football_calls == [(LEAGUE_ID, SEASON_ID)]
    assert hockey_calls == []
    assert payload is not None
    assert payload["rows"][0]["points"] == 3
    assert payload["total_count"] == 1


@pytest.mark.parametrize("flag", [0, None])
def test_football_without_flag_rejects_the_league(
        monkeypatch,
        flag: object) -> None:
    football_calls: list[tuple[object, ...]] = []
    hockey_calls: list[tuple[object, ...]] = []
    _install(
        monkeypatch,
        _league(1, flag),
        football_calls,
        hockey_calls)

    with pytest.raises(LeaguePlayerScoringUnavailableError):
        get_league_player_scoring(LEAGUE_ID, SEASON_ID, None)
    assert football_calls == []
    assert hockey_calls == []


def test_hockey_ignores_disabled_flag_and_defaults_phase(monkeypatch) -> None:
    football_calls: list[tuple[object, ...]] = []
    hockey_calls: list[tuple[object, ...]] = []
    _install(
        monkeypatch,
        _league(2, 0),
        football_calls,
        hockey_calls,
        pd.DataFrame())

    payload = get_league_player_scoring(45, SEASON_ID, None)

    assert football_calls == []
    assert hockey_calls == [(45, SEASON_ID, 100)]
    assert payload is not None
    assert payload["rows"] == []
    assert payload["total_count"] == 0


def test_hockey_keeps_requested_playoff_phase(monkeypatch) -> None:
    hockey_calls: list[tuple[object, ...]] = []
    _install(monkeypatch, _league(2, 0), [], hockey_calls)

    get_league_player_scoring(45, SEASON_ID, 200)

    assert hockey_calls == [(45, SEASON_ID, 200)]


def test_basketball_is_rejected(monkeypatch) -> None:
    football_calls: list[tuple[object, ...]] = []
    hockey_calls: list[tuple[object, ...]] = []
    _install(
        monkeypatch,
        _league(3, 1),
        football_calls,
        hockey_calls)

    with pytest.raises(LeaguePlayerScoringUnavailableError):
        get_league_player_scoring(46, SEASON_ID, None)
    assert football_calls == []
    assert hockey_calls == []
