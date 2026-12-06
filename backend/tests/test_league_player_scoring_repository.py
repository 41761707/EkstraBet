"""SQL contract for league player scoring totals."""

from __future__ import annotations

import pandas as pd

from backend.repositories.league_player_scoring_repository import (
    fetch_football_player_scoring)
from backend.repositories.league_player_scoring_repository import (
    fetch_hockey_player_scoring)

LEAGUE_ID = 1
SEASON_ID = 13
_COLUMNS = [
    "player_id",
    "player_name",
    "team_id",
    "team_name",
    "goals",
    "assists",
    "points"]


def _patch_read(monkeypatch, queries: list[tuple[str, tuple[object, ...]]]) -> None:
    def fake_read(
            query: str,
            params: tuple[object, ...]) -> pd.DataFrame:
        queries.append((query, params))
        return pd.DataFrame()

    monkeypatch.setattr(
        "backend.repositories.league_player_scoring_repository._read_sql",
        fake_read)


def test_football_query_sums_played_matches(monkeypatch) -> None:
    queries: list[tuple[str, tuple[object, ...]]] = []
    _patch_read(monkeypatch, queries)

    frame = fetch_football_player_scoring(LEAGUE_ID, SEASON_ID)

    query, params = queries[0]
    assert "football_player_stats" in query
    assert "m.result <> %s" in query
    assert "goals < 0" in query
    assert "ROW_NUMBER()" in query
    assert "latest_rank" in query
    assert "AS row_number" not in query
    assert "m.game_date DESC, m.id DESC" in query
    assert "HAVING goals + assists > 0" in query
    assert "hockey_match_player_stats" not in query
    assert params == (LEAGUE_ID, SEASON_ID, "0") * 2
    assert list(frame.columns) == _COLUMNS


def test_hockey_regular_season_filters_round_100(monkeypatch) -> None:
    queries: list[tuple[str, tuple[object, ...]]] = []
    _patch_read(monkeypatch, queries)

    fetch_hockey_player_scoring(LEAGUE_ID, SEASON_ID, 100)

    query, params = queries[0]
    assert "hockey_match_player_stats" in query
    assert query.count("m.round = %s") == 2
    assert "s.points" not in query
    assert "h.points" not in query
    assert params.count(100) == 2


def test_hockey_playoffs_exclude_regular_season_round(monkeypatch) -> None:
    queries: list[tuple[str, tuple[object, ...]]] = []
    _patch_read(monkeypatch, queries)

    fetch_hockey_player_scoring(LEAGUE_ID, SEASON_ID, 200)

    query, params = queries[0]
    assert query.count("m.round != %s") == 2
    # 200 to znacznik fazy z UI. W SQL play-off to kolejka inna niż 100.
    assert params.count(100) == 2
    assert 200 not in params


def test_hockey_without_phase_skips_round_filter(monkeypatch) -> None:
    queries: list[tuple[str, tuple[object, ...]]] = []
    _patch_read(monkeypatch, queries)

    fetch_hockey_player_scoring(LEAGUE_ID, SEASON_ID, None)

    query, params = queries[0]
    assert "m.round" not in query
    assert params == (LEAGUE_ID, SEASON_ID, "0") * 2
