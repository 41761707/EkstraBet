"""Pydantic schemas for the league player scoring endpoint."""

from __future__ import annotations

from pydantic import BaseModel, Field


class LeaguePlayerScoringRow(BaseModel):
    """One player in a league scoring classification."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID from the latest match")
    team_name: str = Field(..., description="Team name")
    goals: int = Field(..., description="Season goals")
    assists: int = Field(..., description="Season assists")
    points: int = Field(..., description="Goals plus assists")


class LeaguePlayerScoringResponse(BaseModel):
    """Response model for GET /leagues/{league_id}/player-scoring."""

    league_id: int = Field(..., description="League ID")
    season_id: int = Field(..., description="Season ID")
    sport_id: int = Field(..., description="Sport ID")
    rows: list[LeaguePlayerScoringRow] = Field(
        ...,
        description="Players with at least one goal or assist")
    total_count: int = Field(..., description="Number of rows")
