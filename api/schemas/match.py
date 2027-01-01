"""Pydantic schemas for match schedule and detail endpoints."""

from __future__ import annotations
from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field

from api.schemas.odds import OddsItem
from api.schemas.prediction import MatchPredictionItem
from api.schemas.prediction import PredictionPreviewResponse

FormResult = Literal["W", "D", "L", "WPD", "PPD"]
HockeyLineupStatus = Literal["confirmed", "probable"]
HockeyPredictionStage = Literal["initial", "final"]
FootballMatchPeriodValue = Literal[
    "full",
    "first_half",
    "second_half",
    "extra_time"]


class TeamInMatch(BaseModel):
    """Team reference embedded in a match response."""

    id: int = Field(..., description="Team ID")
    name: str = Field(..., description="Team name")
    shortcut: str | None = Field(None, description="Team shortcut")


class MatchScoreResolution(BaseModel):
    """Knockout match score metadata for extra time and penalties."""

    has_extra_time: bool = Field(
        ...,
        description="Whether the match went to extra time")
    has_penalties: bool = Field(
        ...,
        description="Whether the match was decided on penalties")
    post_ot_home_goals: int | None = Field(
        None,
        description="Home goals after extra time")
    post_ot_away_goals: int | None = Field(
        None,
        description="Away goals after extra time")
    penalties_home_goals: int | None = Field(
        None,
        description="Home penalty shootout goals")
    penalties_away_goals: int | None = Field(
        None,
        description="Away penalty shootout goals")
    overtime_winner: int | None = Field(
        None,
        description="Hockey OT winner (1=home, 2=away, 3=shootout)")
    shootout_winner: int | None = Field(
        None,
        description="Hockey SO winner (1=home, 2=away)")


class MatchSummary(BaseModel):
    """Summary data for a single match in a league schedule."""

    id: int = Field(..., description="Match ID")
    league_id: int = Field(..., description="League ID")
    season_id: int = Field(..., description="Season ID")
    round: int | None = Field(None, description="Round number")
    round_label: str | None = Field(
        None,
        description="User-facing round label with special round names resolved")
    game_date: datetime | date = Field(..., description="Match kick-off date")
    home_team: TeamInMatch = Field(..., description="Home team")
    away_team: TeamInMatch = Field(..., description="Away team")
    home_goals: int | None = Field(None, description="Home team goals")
    away_goals: int | None = Field(None, description="Away team goals")
    result: str = Field(..., description="Match result code")
    is_played: bool = Field(
        ...,
        description="Whether the match has been played")
    score_resolution: MatchScoreResolution | None = Field(
        None,
        description="Extra time and penalty metadata for cup matches")


class LeagueMatchesListResponse(BaseModel):
    """Response model for GET /leagues/{league_id}/matches."""

    matches: list[MatchSummary] = Field(..., description="Match list")
    total_count: int = Field(..., description="Total number of matches")
    league_id: int = Field(..., description="League ID")
    season_id: int = Field(..., description="Season ID")


class DailyMatchSummary(MatchSummary):
    """Match summary enriched with league and sport context for daily views."""

    league_name: str = Field(..., description="League display name")
    sport_id: int = Field(..., description="Sport ID")
    sport_name: str = Field(..., description="Sport display name")


class DailyMatchesResponse(BaseModel):
    """Response model for GET /matches/daily."""

    match_date: date = Field(..., description="Requested match date")
    matches: list[DailyMatchSummary] = Field(
        ...,
        description="Daily matches from active leagues")
    total_count: int = Field(..., description="Number of returned matches")


class MatchSearchFiltersApplied(BaseModel):
    """Filters echoed back by GET /matches/search."""

    team_a_id: int | None = Field(None, description="Resolved team A ID")
    team_b_id: int | None = Field(None, description="Resolved team B ID")
    team_a_query: str | None = Field(
        None,
        description="Original team A name query")
    team_b_query: str | None = Field(
        None,
        description="Original team B name query")
    team_a_name: str | None = Field(
        None,
        description="Resolved team A display name")
    team_b_name: str | None = Field(
        None,
        description="Resolved team B display name")
    sport_id: int | None = Field(None, description="Sport ID filter")
    date_from: date | None = Field(None, description="Inclusive start date")
    date_to: date | None = Field(None, description="Inclusive end date")
    from_now: bool | None = Field(
        None,
        description="Whether only future kick-offs were requested")
    played: bool | None = Field(
        None,
        description="Played status filter when provided")
    page_size: int | None = Field(None, description="Applied page size")
    warnings: list[str] = Field(
        default_factory=list,
        description="Non-fatal resolution warnings")


class MatchSearchResponse(BaseModel):
    """Response model for GET /matches/search."""

    matches: list[MatchSummary] = Field(..., description="Matched fixtures")
    total_count: int = Field(..., description="Number of returned matches")
    filters_applied: MatchSearchFiltersApplied = Field(
        ...,
        description="Resolved filters used for the search")


class MatchBasicStats(BaseModel):
    """Aggregated in-match statistics stored on the match row."""

    home_goals: int | None = Field(None, description="Home team goals")
    away_goals: int | None = Field(None, description="Away team goals")
    home_xg: float | None = Field(None, description="Home expected goals")
    away_xg: float | None = Field(None, description="Away expected goals")
    home_possession: int | None = Field(None, description="Home ball possession %")
    away_possession: int | None = Field(None, description="Away ball possession %")
    home_shots: int | None = Field(None, description="Home total shots")
    away_shots: int | None = Field(None, description="Away total shots")
    home_shots_on_goal: int | None = Field(
        None,
        description="Home shots on goal")
    away_shots_on_goal: int | None = Field(
        None,
        description="Away shots on goal")
    home_free_kicks: int | None = Field(None, description="Home free kicks")
    away_free_kicks: int | None = Field(None, description="Away free kicks")
    home_corners: int | None = Field(None, description="Home corner kicks")
    away_corners: int | None = Field(None, description="Away corner kicks")
    home_offsides: int | None = Field(None, description="Home offsides")
    away_offsides: int | None = Field(None, description="Away offsides")
    home_fouls: int | None = Field(None, description="Home fouls")
    away_fouls: int | None = Field(None, description="Away fouls")
    home_yellow_cards: int | None = Field(
        None,
        description="Home yellow cards")
    away_yellow_cards: int | None = Field(
        None,
        description="Away yellow cards")
    home_red_cards: int | None = Field(None, description="Home red cards")
    away_red_cards: int | None = Field(None, description="Away red cards")


class FootballMatchStatsByPeriod(BaseModel):
    """Football match statistics split by full match and periods."""

    full: MatchBasicStats | None = Field(
        None,
        description="Full-match statistics from the matches row")
    first_half: MatchBasicStats | None = Field(
        None,
        description="First-half statistics when a period row exists")
    second_half: MatchBasicStats | None = Field(
        None,
        description="Second-half statistics when a period row exists")
    extra_time: MatchBasicStats | None = Field(
        None,
        description="Extra-time statistics when a period row exists")


class HockeyMatchStats(BaseModel):
    """Hockey in-match statistics from matches and hockey_matches_add."""

    home_goals: int | None = Field(None, description="Home team goals")
    away_goals: int | None = Field(None, description="Away team goals")
    home_shots_on_goal: int | None = Field(
        None, description="Home shots on goal")
    away_shots_on_goal: int | None = Field(
        None, description="Away shots on goal")
    home_penalty_minutes: int | None = Field(
        None, description="Home penalty minutes")
    away_penalty_minutes: int | None = Field(
        None, description="Away penalty minutes")
    home_penalties: int | None = Field(
        None, description="Home penalties count")
    away_penalties: int | None = Field(
        None, description="Away penalties count")
    home_pp_goals: int | None = Field(
        None, description="Home power-play goals")
    away_pp_goals: int | None = Field(
        None, description="Away power-play goals")
    home_sh_goals: int | None = Field(
        None, description="Home short-handed goals")
    away_sh_goals: int | None = Field(
        None, description="Away short-handed goals")
    home_shots_accuracy: float | None = Field(
        None, description="Home shooting percentage")
    away_shots_accuracy: float | None = Field(
        None, description="Away shooting percentage")
    home_saves: int | None = Field(None, description="Home goalie saves")
    away_saves: int | None = Field(None, description="Away goalie saves")
    home_saves_accuracy: float | None = Field(
        None, description="Home save percentage")
    away_saves_accuracy: float | None = Field(
        None, description="Away save percentage")
    home_pp_accuracy: float | None = Field(
        None, description="Home power-play percentage")
    away_pp_accuracy: float | None = Field(
        None, description="Away power-play percentage")
    home_pk_accuracy: float | None = Field(
        None, description="Home penalty-kill percentage")
    away_pk_accuracy: float | None = Field(
        None, description="Away penalty-kill percentage")
    home_faceoffs_won: int | None = Field(
        None, description="Home faceoffs won")
    away_faceoffs_won: int | None = Field(
        None, description="Away faceoffs won")
    home_faceoffs_accuracy: float | None = Field(
        None, description="Home faceoff win percentage")
    away_faceoffs_accuracy: float | None = Field(
        None, description="Away faceoff win percentage")
    home_hits: int | None = Field(None, description="Home hits")
    away_hits: int | None = Field(None, description="Away hits")
    home_turnovers: int | None = Field(None, description="Home turnovers")
    away_turnovers: int | None = Field(None, description="Away turnovers")
    home_empty_net_goals: int | None = Field(
        None, description="Home empty-net goals")
    away_empty_net_goals: int | None = Field(
        None, description="Away empty-net goals")


class TeamSeasonMatchPoint(BaseModel):
    """Single played match used for team season charts."""

    match_id: int = Field(..., description="Match ID")
    match_date: date | datetime = Field(..., description="Match kick-off date")
    opponent_shortcut: str = Field(
        ...,
        description="Opponent shortcut for chart labels")
    opponent_name: str = Field(..., description="Opponent full name")
    total_goals: int = Field(..., description="Combined goals in the match")
    btts: bool = Field(
        ...,
        description="Whether both teams scored")
    result: FormResult = Field(
        ...,
        description="Match result from the team perspective")
    home_team_name: str = Field(..., description="Home team name")
    away_team_name: str = Field(..., description="Away team name")
    home_goals: int = Field(..., description="Home team goals")
    away_goals: int = Field(..., description="Away team goals")
    is_home: bool = Field(
        ...,
        description="Whether the profiled team played at home")
    team_cards: int = Field(
        ...,
        description="Yellow and red cards for the profiled team")
    opponent_cards: int = Field(
        ...,
        description="Yellow and red cards for the opponent")
    total_cards: int = Field(
        ...,
        description="Combined yellow and red cards in the match")
    team_offsides: int = Field(
        ...,
        description="Offsides for the profiled team")
    opponent_offsides: int = Field(
        ...,
        description="Offsides for the opponent")
    total_offsides: int = Field(
        ...,
        description="Combined offsides in the match")
    team_corners: int = Field(
        ...,
        description="Corner kicks for the profiled team")
    opponent_corners: int = Field(
        ...,
        description="Corner kicks for the opponent")
    total_corners: int = Field(
        ...,
        description="Combined corner kicks in the match")
    team_shots: int = Field(
        ...,
        description="Total shots for the profiled team")
    opponent_shots: int = Field(
        ...,
        description="Total shots for the opponent")
    total_shots: int = Field(
        ...,
        description="Combined shots in the match")
    team_shots_on_target: int = Field(
        ...,
        description="Shots on target for the profiled team")
    opponent_shots_on_target: int = Field(
        ...,
        description="Shots on target for the opponent")
    total_shots_on_target: int = Field(
        ...,
        description="Combined shots on target in the match")
    team_fouls: int = Field(
        ...,
        description="Fouls committed by the profiled team")
    opponent_fouls: int = Field(
        ...,
        description="Fouls committed by the opponent")
    total_fouls: int = Field(
        ...,
        description="Combined fouls in the match")
    team_penalty_minutes: int = Field(
        0,
        description="Penalty minutes for the profiled team")
    opponent_penalty_minutes: int = Field(
        0,
        description="Penalty minutes for the opponent")
    total_penalty_minutes: int = Field(
        0,
        description="Combined penalty minutes in the match")
    team_penalties: int = Field(
        0,
        description="Penalties count for the profiled team")
    opponent_penalties: int = Field(
        0,
        description="Penalties count for the opponent")
    total_penalties: int = Field(
        0,
        description="Combined penalties count in the match")
    first_period_goals: int | None = Field(
        None,
        description="Goals scored in the first period")


class HeadToHeadSummary(BaseModel):
    """Aggregated head-to-head statistics between two teams."""

    team_id: int = Field(..., description="Primary team ID")
    opponent_id: int = Field(..., description="Opponent team ID")
    played: int = Field(..., description="Head-to-head matches played")
    wins: int = Field(..., description="Wins for the primary team")
    draws: int = Field(..., description="Draws")
    losses: int = Field(..., description="Losses for the primary team")
    goals_for: int = Field(..., description="Goals scored by primary team")
    goals_conceded: int = Field(
        ...,
        description="Goals conceded by primary team")
    btts_count: int = Field(..., description="BTTS matches count")
    btts_percentage: float = Field(
        ...,
        description="BTTS occurrence percentage")
    avg_goals_per_match: float = Field(
        ...,
        description="Average total goals per H2H match")
    meetings: list[MatchSummary] = Field(
        ...,
        description="Recent head-to-head meetings")


class MatchPlayerStat(BaseModel):
    """Single player row in a football match boxscore."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    goals: int | None = Field(None, description="Goals scored")
    assists: int | None = Field(None, description="Assists")
    red_cards: int | None = Field(None, description="Red cards")
    yellow_cards: int | None = Field(None, description="Yellow cards")
    corners_won: int | None = Field(None, description="Corners won")
    shots: int | None = Field(None, description="Total shots")
    shots_on_target: int | None = Field(None, description="Shots on target")
    blocked_shots: int | None = Field(None, description="Blocked shots")
    passes: int | None = Field(None, description="Passes")
    crosses: int | None = Field(None, description="Crosses")
    tackles: int | None = Field(None, description="Tackles")
    offsides: int | None = Field(None, description="Offsides")
    fouls_conceded: int | None = Field(None, description="Fouls conceded")
    fouls_won: int | None = Field(None, description="Fouls won")
    saves: int | None = Field(None, description="Goalkeeper saves")


class HockeyGoalieBoxscoreRow(BaseModel):
    """Goalie row in a hockey match boxscore."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    points: int | None = Field(None, description="Points")
    penalty_minutes: int | None = Field(None, description="Penalty minutes")
    time_on_ice: str | None = Field(None, description="Time on ice")
    shots_against: int | None = Field(None, description="Shots against")
    shots_saved: int | None = Field(None, description="Saves")
    saves_accuracy: float | None = Field(None, description="Save percentage")


class HockeySkaterBoxscoreRow(BaseModel):
    """Skater row in a hockey match boxscore."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    goals: int | None = Field(None, description="Goals")
    assists: int | None = Field(None, description="Assists")
    points: int | None = Field(None, description="Points")
    plus_minus: int | None = Field(None, description="Plus/minus")
    penalty_minutes: int | None = Field(None, description="Penalty minutes")
    shots_on_goal: int | None = Field(None, description="Shots on goal")
    time_on_ice: str | None = Field(None, description="Time on ice")


class HockeyMatchBoxscore(BaseModel):
    """Hockey player stats grouped by goalies and skaters."""

    goalies: list[HockeyGoalieBoxscoreRow] = Field(
        default_factory=list,
        description="Goalie stats")
    skaters: list[HockeySkaterBoxscoreRow] = Field(
        default_factory=list,
        description="Skater stats")


class HockeyLineupPlayer(BaseModel):
    """Single player in a hockey match lineup."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID")
    position: str = Field(
        ...,
        description="Raw position code (C/LW/RW/D/G/NN)")
    number: int | None = Field(None, description="Jersey number")
    line: int = Field(..., description="Line number from 1 to 4")
    start_probability: float | None = Field(
        None,
        description=(
            "Probability from 0 to 1 that this goalie starts. "
            "Null for skaters and for official box-score lineups"))


class HockeyLineupLine(BaseModel):
    """Players assigned to one hockey line."""

    line: int = Field(..., description="Line number (1, 2, 3 or 4)")
    players: list[HockeyLineupPlayer] = Field(
        ...,
        description="Players on this line")


class HockeyTeamLineup(BaseModel):
    """Hockey lineup for one team, always four lines."""

    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    lines: list[HockeyLineupLine] = Field(
        ...,
        description="Four lineup lines (line=1..4)")
    lineup_status: HockeyLineupStatus | None = Field(
        None,
        description=(
            "confirmed for an official sheet, probable for a "
            "projected one. Null for a played box-score lineup"))
    source: str | None = Field(
        None,
        description=(
            "Stored lineup source: CONFIRMED, EXTERNAL or MODEL"))


class HockeyMatchLineups(BaseModel):
    """Hockey match lineups for home and away teams."""

    home: HockeyTeamLineup = Field(..., description="Home team lineup")
    away: HockeyTeamLineup = Field(..., description="Away team lineup")


class HockeyMatchEvent(BaseModel):
    """Single hockey play-by-play event on the match timeline."""

    id: int = Field(..., description="Hockey match event ID")
    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    event_id: int = Field(..., description="Event type ID from events")
    event_name: str = Field(..., description="Event type name")
    period: int = Field(
        ...,
        description="Period 1-3, overtime=4, shootout=5")
    event_time: str = Field(..., description="Time inside the period")
    description: str | None = Field(
        None,
        description="Assist, penalty reason or extra note")
    is_power_play: bool = Field(
        ...,
        description="Whether the event happened on a power play")
    is_empty_net: bool = Field(
        ...,
        description="Whether a goal was scored into an empty net")
    side: Literal["home", "away"] = Field(
        ...,
        description="Home or away column on the timeline")


class BasketballLineupPlayer(BaseModel):
    """Single player in a basketball match lineup."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID")
    number: int | None = Field(
        None,
        description="Jersey number; 0 is valid, missing maps to null")
    starter: bool = Field(
        ...,
        description="Whether the player started the match")


class BasketballTeamLineup(BaseModel):
    """Basketball roster for one team."""

    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    players: list[BasketballLineupPlayer] = Field(
        ...,
        description="Roster players ordered by starter then number")


class BasketballMatchLineups(BaseModel):
    """Basketball match lineups for home and away teams."""

    home: BasketballTeamLineup = Field(..., description="Home team lineup")
    away: BasketballTeamLineup = Field(..., description="Away team lineup")


class FootballLineupPlayer(BaseModel):
    """Single player in a stored football match lineup."""

    player_id: int | None = Field(
        None,
        description="Matched player ID, or null when unmatched")
    player_name: str = Field(..., description="Player display name")
    flash_id: str | None = Field(
        None,
        description="Flashscore player ID from the stored lineup")
    shirt_number: int | None = Field(None, description="Shirt number")
    is_starter: bool = Field(
        ...,
        description="Whether the player started the match")
    line_index: int | None = Field(
        None,
        description="Pitch row index, 0 is the goalkeeper")
    slot_index: int | None = Field(
        None,
        description="Slot index inside the pitch row")
    came_on: bool = Field(
        ...,
        description="Whether a bench player entered the match")
    minute_on: int | None = Field(
        None,
        description="Minute the player came on")
    minute_off: int | None = Field(
        None,
        description="Minute the player went off")
    replaced_player_id: int | None = Field(
        None,
        description="Player replaced when this player came on")
    replaced_flash_id: str | None = Field(
        None,
        description="Flashscore ID of the player replaced on entry")
    position: str | None = Field(
        None,
        description="Boxscore position code copied onto the lineup")
    minutes_played: int | None = Field(
        None,
        description="Minutes played copied from the boxscore")


class FootballTeamLineup(BaseModel):
    """Football lineup for one team."""

    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    formation: str | None = Field(
        None,
        description="Stored formation such as 4-4-2")
    starters: list[FootballLineupPlayer] = Field(
        ...,
        description="Starting eleven ordered by pitch row and slot")
    bench: list[FootballLineupPlayer] = Field(
        ...,
        description="Bench players ordered by shirt number")


class FootballMatchLineups(BaseModel):
    """Football match lineups for home and away teams."""

    home: FootballTeamLineup = Field(..., description="Home team lineup")
    away: FootballTeamLineup = Field(..., description="Away team lineup")


PlayedBetterFinalAssessment = Literal[
    "HOME_PLAYED_BETTER",
    "DRAW",
    "AWAY_PLAYED_BETTER"]


class MatchModelAssessment(BaseModel):
    """Post-match quality assessment from an ML assessment model."""

    model_id: int = Field(..., description="Model ID")
    model_name: str = Field(..., description="Model name from models table")
    model_version: str = Field(..., description="Artifact / config version")
    assessment_type: str = Field(
        ...,
        description="Assessment family, e.g. PLAYED_BETTER")
    home_played_better_probability: float = Field(
        ...,
        description="Probability that the home team played better")
    draw_probability: float = Field(
        ...,
        description="Probability of quality draw")
    away_played_better_probability: float = Field(
        ...,
        description="Probability that the away team played better")
    final_assessment: PlayedBetterFinalAssessment = Field(
        ...,
        description="Chosen final assessment label")
    confidence: float | None = Field(
        None,
        description="Gap between top and second probability")
    dominance_score: float | None = Field(
        None,
        description="Raw home dominance score from the labeler")
    feature_snapshot: dict[str, float] | None = Field(
        None,
        description="Feature values used for the assessment")
    updated_at: datetime | None = Field(
        None,
        description="Last upsert timestamp")


class HockeyScheduleSide(BaseModel):
    """Rest and recent workload for one club before a match."""

    rest_days: int = Field(
        ...,
        description="Days since the previous completed game, or 0")
    is_b2b: bool = Field(
        ...,
        description="Whether the previous game was exactly one day earlier")
    games_last_7_days: int = Field(
        ...,
        description="Completed games in the last 7 days, including this match")


class HockeyScheduleContext(BaseModel):
    """Prematch schedule context for both clubs."""

    home: HockeyScheduleSide = Field(..., description="Home club")
    away: HockeyScheduleSide = Field(..., description="Away club")


class HockeyPlayerPredictionLine(BaseModel):
    """One beta over-probability for a skater."""

    event_id: int = Field(..., description="Player prop event id")
    line: float = Field(..., description="Half-point line")
    expected_value: float = Field(
        ...,
        description="Poisson mean for this counting stat")
    probability: float = Field(
        ...,
        description="P(stat > line) in percent, from 0 to 100")


class HockeyPlayerPrediction(BaseModel):
    """Beta prop lines for one skater."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    team_id: int = Field(..., description="Team ID")
    lines: list[HockeyPlayerPredictionLine] = Field(
        ...,
        description="Prop lines for this skater")


class HockeyPlayerPredictions(BaseModel):
    """Beta skater props grouped by club."""

    home: list[HockeyPlayerPrediction] = Field(
        ...,
        description="Home skaters")
    away: list[HockeyPlayerPrediction] = Field(
        ...,
        description="Away skaters")


class HockeyGoalBucket(BaseModel):
    """One bar on a home, away or match goal chart."""

    label: str = Field(..., description="Bucket label, such as 5+ or ≤3")
    probability: float = Field(
        ...,
        description="Bucket probability from 0 to 1")


class HockeyExactScoreChance(BaseModel):
    """One of the five likeliest final scores."""

    score: str = Field(..., description="Final score, such as 3:2")
    probability: float = Field(
        ...,
        description="Score probability from 0 to 1")


class HockeyScoreChartResponse(BaseModel):
    """Goal buckets and top scores for one NHL team model."""

    model_id: int = Field(..., description="Model ID")
    model_name: str = Field(..., description="Model name")
    home_goals: list[HockeyGoalBucket] = Field(
        ...,
        description="Home goal buckets from 0 through 5+")
    away_goals: list[HockeyGoalBucket] = Field(
        ...,
        description="Away goal buckets from 0 through 5+")
    total_goals: list[HockeyGoalBucket] = Field(
        ...,
        description="Match total buckets from ≤3 through 8+")
    exact_scores: list[HockeyExactScoreChance] = Field(
        ...,
        description="Up to five likeliest final scores")


class HockeyRatingParts(BaseModel):
    """Nine rounded leaves of one hockey game rating."""

    production: float = Field(..., description="Goals and assists")
    empty_net: float = Field(..., description="Empty-net goal adjustment")
    shots: float = Field(..., description="Unconverted shots")
    teammate_goals: float = Field(
        ...,
        description="Even-strength goals by teammates")
    faceoffs: float = Field(..., description="Faceoff differential")
    goals_against: float = Field(
        ...,
        description="Even-strength goals against")
    penalties: float = Field(..., description="Minor and major penalties")
    blocks: float = Field(..., description="Blocks versus position average")
    goaltending: float = Field(
        ...,
        description="Saves above the season rate")


class HockeyRatedPlayer(BaseModel):
    """One player's game rating on the protocol-point scale."""

    player_id: int = Field(..., description="Player ID")
    player_name: str = Field(..., description="Player display name")
    group: Literal["forward", "defense", "goalie"] = Field(
        ...,
        description="Chart group: forward, defense or goalie")
    offense: float = Field(..., description="Offensive part of the rating")
    defense: float = Field(..., description="Defensive part of the rating")
    total: float = Field(..., description="Offense plus defense")
    parts: HockeyRatingParts = Field(
        ...,
        description="Rounded rating leaves")


class HockeyRatedTeam(BaseModel):
    """Rated players of one club. Order is not the chart order."""

    team_id: int = Field(..., description="Team ID")
    team_name: str = Field(..., description="Team name")
    players: list[HockeyRatedPlayer] = Field(
        ...,
        description="Rated players, possibly empty")


class HockeyGameRating(BaseModel):
    """Home and away game ratings for a played hockey match."""

    teams: list[HockeyRatedTeam] = Field(
        ...,
        description="Home team first, then the away team")


class MatchDetails(BaseModel):
    """Full match payload for the match detail page."""

    id: int = Field(..., description="Match ID")
    league_id: int = Field(..., description="League ID")
    season_id: int = Field(..., description="Season ID")
    sport_id: int | None = Field(None, description="Sport ID")
    round: int | None = Field(None, description="Round number")
    round_label: str | None = Field(
        None,
        description="User-facing round label with special round names resolved")
    game_date: datetime | date = Field(..., description="Match kick-off date")
    home_team: TeamInMatch = Field(..., description="Home team")
    away_team: TeamInMatch = Field(..., description="Away team")
    home_goals: int | None = Field(None, description="Home team goals")
    away_goals: int | None = Field(None, description="Away team goals")
    result: str = Field(..., description="Match result code")
    is_played: bool = Field(
        ...,
        description="Whether the match has been played")
    score_resolution: MatchScoreResolution | None = Field(
        None,
        description="Extra time and penalty metadata for cup matches")
    final_predictions: list[MatchPredictionItem] = Field(
        ...,
        description="Final model predictions")
    hockey_score_charts: list[HockeyScoreChartResponse] = Field(
        default_factory=list,
        description=(
            "NHL goal buckets and top scores. Empty for other sports"))
    prediction_analysis: PredictionPreviewResponse | None = Field(
        None,
        description=(
            "Full market analysis reconstructed from stored predictions "
            "for chart rendering"))
    odds: list[OddsItem] = Field(..., description="Bookmaker odds")
    stats: MatchBasicStats | None = Field(
        None,
        description="Football match statistics when available")
    stats_by_period: FootballMatchStatsByPeriod | None = Field(
        None,
        description=(
            "Football statistics by period. Null for other sports"))
    analysis_period: FootballMatchPeriodValue = Field(
        "full",
        description=(
            "Period used to build home and away prematch histories"))
    hockey_stats: HockeyMatchStats | None = Field(
        None,
        description="Hockey match statistics when available")
    has_player_stats: bool = Field(
        ...,
        description="Whether the league exposes player boxscore data")
    head_to_head: HeadToHeadSummary = Field(
        ...,
        description="Head-to-head summary from the home team perspective")
    home_team_history: list[TeamSeasonMatchPoint] = Field(
        ...,
        description="Home team matches before this kick-off")
    away_team_history: list[TeamSeasonMatchPoint] = Field(
        ...,
        description="Away team matches before this kick-off")
    boxscore: list[MatchPlayerStat] | None = Field(
        None,
        description="Player stats when available for a played match")
    hockey_boxscore: HockeyMatchBoxscore | None = Field(
        None,
        description="Hockey player stats when available for a played match")
    hockey_game_rating: HockeyGameRating | None = Field(
        None,
        description=(
            "Hockey player ratings for a played match with a box score"))
    hockey_lineups: HockeyMatchLineups | None = Field(
        None,
        description="Hockey match lineups grouped by team and line")
    hockey_prediction_stage: HockeyPredictionStage | None = Field(
        None,
        description=(
            "Latest hockey team-model stage: initial or final"))
    hockey_schedule_context: HockeyScheduleContext | None = Field(
        None,
        description="Rest, back-to-back and games in 7 days")
    hockey_player_predictions: HockeyPlayerPredictions | None = Field(
        None,
        description="Beta skater probabilities grouped by team")
    hockey_events: list[HockeyMatchEvent] | None = Field(
        None,
        description="Hockey play-by-play events for a played match")
    basketball_lineups: BasketballMatchLineups | None = Field(
        None,
        description="Basketball match lineups grouped by team")
    football_lineups: FootballMatchLineups | None = Field(
        None,
        description="Football match lineups grouped by team")
    model_assessments: list[MatchModelAssessment] = Field(
        default_factory=list,
        description="Post-match model assessments (e.g. PLAYED_BETTER)")
