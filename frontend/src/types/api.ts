/** TypeScript types mirroring FastAPI league and match schemas. */

/** Public user profile from GET /auth/me (no internal numeric id). */
export interface UserPublic {
  uuid: string;
  username: string;
  display_name: string | null;
  first_login: boolean;
  is_admin: boolean;
  is_system: boolean;
}

/** Favorite league IDs from GET /users/me/favorite-leagues. */
export interface FavoriteLeagueIdsResponse {
  league_ids: number[];
}

/** Result of PUT/DELETE /users/me/favorite-leagues/{league_id}. */
export interface FavoriteLeagueMutationResponse {
  league_id: number;
  is_favorite: boolean;
}

/** Account color-scheme preference from GET/PUT /users/me/preferences. */
export type UserThemePreference = "system" | "dark" | "light";

/** Account team-label preference from GET/PUT /users/me/preferences. */
export type UserTeamNameDisplayPreference = "full" | "shortcut";

/** Full document from GET /users/me/preferences. */
export interface UserPreferencesResponse {
  theme: UserThemePreference;
  team_name_display: UserTeamNameDisplayPreference;
}

/** Partial body for PUT /users/me/preferences; at least one field required. */
export interface UserPreferencesUpdate {
  theme?: UserThemePreference;
  team_name_display?: UserTeamNameDisplayPreference;
}

export interface LeagueSummary {
  id: number;
  name: string;
  country_id: number | null;
  country_name: string | null;
  country_emoji: string | null;
  sport_id: number | null;
  sport_name: string | null;
  active: boolean;
  last_update: string | null;
  slug: string;
}

export interface LeaguesListResponse {
  leagues: LeagueSummary[];
  total_count: number;
}

export interface LeagueSeason {
  season_id: number;
  years: string;
  match_count: number;
}

export interface LeagueDetails extends LeagueSummary {
  current_season_id: number | null;
  tier: number | null;
  has_player_stats: boolean;
  match_count: number;
  seasons: LeagueSeason[];
}

export interface TeamInMatch {
  id: number;
  name: string;
  shortcut: string | null;
}

export interface MatchScoreResolution {
  has_extra_time: boolean;
  has_penalties: boolean;
  post_ot_home_goals: number | null;
  post_ot_away_goals: number | null;
  penalties_home_goals: number | null;
  penalties_away_goals: number | null;
  overtime_winner?: number | null;
  shootout_winner?: number | null;
}

export interface MatchSummary {
  id: number;
  league_id: number;
  season_id: number;
  round: number | null;
  round_label: string | null;
  game_date: string;
  home_team: TeamInMatch;
  away_team: TeamInMatch;
  home_goals: number | null;
  away_goals: number | null;
  result: string;
  is_played: boolean;
  score_resolution: MatchScoreResolution | null;
}

/** Match summary enriched with league and sport context for daily views. */
export interface DailyMatchSummary extends MatchSummary {
  league_name: string;
  sport_id: number;
  sport_name: string;
}

/** Response model for GET /matches/daily. */
export interface DailyMatchesResponse {
  match_date: string;
  matches: DailyMatchSummary[];
  total_count: number;
}

export interface LeagueMatchesListResponse {
  matches: MatchSummary[];
  total_count: number;
  league_id: number;
  season_id: number;
}

export interface MatchSearchFiltersApplied {
  team_a_id?: number | null;
  team_b_id?: number | null;
  team_a_query?: string | null;
  team_b_query?: string | null;
  team_a_name?: string | null;
  team_b_name?: string | null;
  sport_id?: number | null;
  date_from?: string | null;
  date_to?: string | null;
  from_now?: boolean | null;
  played?: boolean | null;
  page_size?: number | null;
  warnings?: string[];
}

export interface MatchSearchResponse {
  matches: MatchSummary[];
  total_count: number;
  filters_applied: MatchSearchFiltersApplied;
}

export type StandingScope = "overall" | "home" | "away" | "ou_btts";

export interface TraditionalStandingRow {
  position: number;
  team_id: number;
  team_name: string;
  played: number;
  wins: number;
  draws: number;
  losses: number;
  goals_for: number;
  goals_against: number;
  goal_difference: number;
  points: number;
  points_adjustment: number;
  adjustment_reason: string | null;
  zone_kind: string | null;
  zone_stage: string | null;
}

export interface StandingZone {
  position_from: number;
  position_to: number;
  zone_kind: string;
  stage: string | null;
  band: string;
  label: string;
  sort_order: number;
}

export interface OuBttsStandingRow {
  position: number;
  team_id: number;
  team_name: string;
  played: number;
  btts_count: number;
  btts_percentage: number;
  over_1_5_count: number;
  over_1_5_percentage: number;
  over_2_5_count: number;
  over_2_5_percentage: number;
  over_3_5_count: number;
  over_3_5_percentage: number;
}

export interface LeagueRound {
  round_number: number;
  round_label: string;
  game_date: string;
}

export interface LeagueRoundsListResponse {
  rounds: LeagueRound[];
  total_count: number;
}

export type LeagueTournamentKey = "apertura" | "clausura";

export interface LeagueTournament {
  key: LeagueTournamentKey;
  label: string;
}

export interface LeagueTournamentsResponse {
  league_id: number;
  season_id: number;
  tournaments: LeagueTournament[];
  default_tournament: LeagueTournamentKey | null;
}

/** One side of a knockout tie. */
export interface BracketTeamResponse {
  team_id: number;
  name: string;
  shortcut: string | null;
}

/**
 * One match on a tie card.
 * Extra-time fields are the full score after extra time, not the added goals.
 */
export interface BracketMatchResponse {
  match_id: number;
  game_date: string | null;
  home_team_id: number;
  away_team_id: number;
  home_goals: number | null;
  away_goals: number | null;
  home_extra_time_goals: number | null;
  away_extra_time_goals: number | null;
  home_penalty_goals: number | null;
  away_penalty_goals: number | null;
  is_played: boolean;
  decided_by: string | null;
}

/** One pair, bye, or opponent that is not drawn yet. */
export interface BracketTieResponse {
  tie_id: string;
  teams: BracketTeamResponse[];
  is_bye: boolean;
  pending_opponent_label: string | null;
  seed_position: number | null;
  advanced_team_id: number | null;
  on_champion_path: boolean;
  feeder_tie_ids: string[];
  aggregate: number[] | null;
  series_wins: number[] | null;
  matches: BracketMatchResponse[];
}

/** One phase column. The earliest phase is first. */
export interface BracketColumnResponse {
  depth: number;
  stage_label: string;
  ties: BracketTieResponse[];
}

/** One drawn bracket, cup or relegation. */
export interface KnockoutBracketResponse {
  bracket_id: string;
  title: string;
  columns: BracketColumnResponse[];
  third_place: BracketTieResponse | null;
}

/** Response model for GET /leagues/{league_id}/bracket. */
export interface LeagueBracketResponse {
  league_id: number;
  season_id: number;
  consumed_round_numbers: number[];
  brackets: KnockoutBracketResponse[];
}

export interface LeagueStandingsResponse {
  league_id: number;
  season_id: number;
  scope: StandingScope;
  standings: TraditionalStandingRow[] | OuBttsStandingRow[];
  zones: StandingZone[];
  total_count: number;
}

export interface LeaguePlayerScoringRow {
  player_id: number;
  player_name: string;
  team_id: number;
  team_name: string;
  goals: number;
  assists: number;
  points: number;
}

export interface LeaguePlayerScoringResponse {
  league_id: number;
  season_id: number;
  sport_id: number;
  rows: LeaguePlayerScoringRow[];
  total_count: number;
}

export const FOOTBALL_SPORT_ID = 1;
export const HOCKEY_SPORT_ID = 2;
export const BASKETBALL_SPORT_ID = 3;
export const SPORT_REGULAR_SEASON_PHASE = 100;
export const SPORT_PLAYOFFS_PHASE = 200;

export interface SportTeamSummary {
  team_id: number;
  team_name: string;
  team_shortcut: string | null;
}

export interface SportTeamsListResponse {
  teams: SportTeamSummary[];
  total_count: number;
}

export interface SportMatchesListResponse {
  matches: MatchSummary[];
  total_count: number;
  league_id: number;
  season_id: number;
}

export interface HockeyStandingRow {
  position: number;
  team_id: number;
  team_name: string;
  played: number;
  wins: number;
  losses: number;
  goals_for: number;
  goals_against: number;
  goal_difference: number;
  points: number;
  overtime_wins: number;
  overtime_losses: number;
}

export interface BasketballStandingRow {
  position: number;
  team_id: number;
  team_name: string;
  played: number;
  wins: number;
  losses: number;
  points_for: number;
  points_against: number;
  point_difference: number;
  win_percentage: number;
}

export type SportStandingScope = "overall" | "home" | "away";

export interface SportStandingsResponse {
  league_id: number;
  season_id: number;
  scope: SportStandingScope;
  sport_id: number;
  hockey_standings: HockeyStandingRow[] | null;
  basketball_standings: BasketballStandingRow[] | null;
  total_count: number;
}

export interface HockeyTeamHistoryPoint {
  match_id: number;
  match_date: string;
  opponent_shortcut: string;
  opponent_name: string;
  team_goals: number;
  opponent_goals: number;
  total_goals: number;
  first_period_goals?: number | null;
  team_shots_on_goal: number | null;
  opponent_shots_on_goal: number | null;
  result: string;
  home_team_name: string;
  away_team_name: string;
  home_goals: number;
  away_goals: number;
}

export interface BasketballTeamHistoryPoint {
  match_id: number;
  match_date: string;
  opponent_shortcut: string;
  opponent_name: string;
  team_points: number;
  opponent_points: number;
  total_points: number;
  result: string;
  home_team_name: string;
  away_team_name: string;
  home_points: number;
  away_points: number;
}

export interface SportTeamHistoryResponse {
  team_id: number;
  sport_id: number;
  hockey_history: HockeyTeamHistoryPoint[] | null;
  basketball_history: BasketballTeamHistoryPoint[] | null;
  total_count: number;
}

export interface SportLeagueStatRow {
  team_name: string;
  team_shortcut: string;
  matches_played?: number | null;
  avg_for?: number | null;
  avg_against?: number | null;
  field_goal_pct?: number | null;
  three_point_pct?: number | null;
  over_4_5_pct?: number | null;
  over_5_5_pct?: number | null;
  over_6_5_pct?: number | null;
  over_7_5_pct?: number | null;
  over_210_5_pct?: number | null;
  over_220_5_pct?: number | null;
  over_230_5_pct?: number | null;
  pp_goals?: number | null;
  pp_opportunities?: number | null;
  pp_pct?: number | null;
  pk_kills?: number | null;
  pk_opportunities?: number | null;
  pk_pct?: number | null;
  hitchcock?: number | null;
}

export interface SportPointsDistributionSummary {
  average_total: number;
  median_total: number;
  min_total: number;
  max_total: number;
  average_home: number;
  average_away: number;
}

export interface HockeyGoalsDistribution {
  total_matches: number;
  under_5: number;
  exactly_5: number;
  exactly_6: number;
  exactly_7: number;
  over_7: number;
}

export interface SportLeagueStatsResponse {
  league_id: number;
  season_id: number;
  sport_id: number;
  category: string;
  rows: SportLeagueStatRow[];
  distribution: SportPointsDistributionSummary | null;
  goals_distribution?: HockeyGoalsDistribution | null;
}

export interface ApiErrorBody {
  detail?: string | { msg: string }[];
}

export type FormResult = "W" | "D" | "L";
export type HockeyFormResult = "W" | "D" | "L" | "WPD" | "PPD";
export type TeamFormResult = FormResult | HockeyFormResult;

export interface TeamSummary {
  id: number;
  name: string;
  shortcut: string | null;
  country_id: number | null;
  country_name: string | null;
  country_emoji: string | null;
  sport_id: number | null;
  sport_name: string | null;
}

export interface TeamsListResponse {
  teams: TeamSummary[];
  total_count: number;
  page: number;
  page_size: number;
}

export interface PredictionPreviewRequest {
  home_team_id: number;
  away_team_id: number;
  league_id?: number;
  as_of_date?: string;
}

export interface ResultPredictionPreview {
  p_home: number;
  p_draw: number;
  p_away: number;
}

export interface BttsPredictionPreview {
  p_yes: number;
  p_no: number;
}

export interface ExactScorePredictionPreview {
  score: string;
  probability: number;
}

export interface GoalsPredictionPreview {
  lambda_home: number;
  lambda_away: number;
  total_buckets: Record<string, number>;
  over_25: number;
  under_25: number;
  top_exact_scores: ExactScorePredictionPreview[];
}

export interface PredictionPreviewResponse {
  result: ResultPredictionPreview;
  btts: BttsPredictionPreview;
  goals: GoalsPredictionPreview;
}

export interface TeamSplitStats {
  played: number;
  wins: number;
  draws: number;
  losses: number;
  overtime_losses?: number;
  goals_for: number;
  goals_conceded: number;
  goal_difference: number;
  points: number;
}

export interface HeadToHeadSummary {
  team_id: number;
  opponent_id: number;
  played: number;
  wins: number;
  draws: number;
  losses: number;
  goals_for: number;
  goals_conceded: number;
  btts_count: number;
  btts_percentage: number;
  avg_goals_per_match: number;
  meetings: MatchSummary[];
}

export interface TeamSeasonMatchPoint {
  match_id: number;
  match_date: string;
  opponent_shortcut: string;
  opponent_name: string;
  total_goals: number;
  btts: boolean;
  result: TeamFormResult;
  home_team_name: string;
  away_team_name: string;
  home_goals: number;
  away_goals: number;
  is_home: boolean;
  team_cards: number;
  opponent_cards: number;
  total_cards: number;
  team_offsides: number;
  opponent_offsides: number;
  total_offsides: number;
  team_corners: number;
  opponent_corners: number;
  total_corners: number;
  team_shots: number;
  opponent_shots: number;
  total_shots: number;
  team_shots_on_target: number;
  opponent_shots_on_target: number;
  total_shots_on_target: number;
  team_fouls: number;
  opponent_fouls: number;
  total_fouls: number;
  team_penalty_minutes?: number;
  opponent_penalty_minutes?: number;
  total_penalty_minutes?: number;
  team_penalties?: number;
  opponent_penalties?: number;
  total_penalties?: number;
  first_period_goals?: number | null;
}

export interface TeamProfile {
  team: TeamSummary;
  season_id: number | null;
  league_id: number | null;
  form: FormResult[];
  recent_matches: MatchSummary[];
  overall_stats: TeamSplitStats;
  home_stats: TeamSplitStats;
  away_stats: TeamSplitStats;
  season_matches: TeamSeasonMatchPoint[];
  head_to_head: HeadToHeadSummary | null;
  analysis_period?: FootballMatchPeriod;
}

/** Counting stats for one player in one sample of games. */
export interface HockeyPlayerCountingStats {
  games_played: number;
  goals: number;
  assists: number;
  points: number;
  shots_on_goal: number;
  shots_per_game: number | null;
  average_toi: string | null;
  save_percentage: number | null;
  goals_against_average: number | null;
}

/** Season totals and the player's own recent regular-season games. */
export interface HockeyPlayerStatWindows {
  season: HockeyPlayerCountingStats;
  last_5: HockeyPlayerCountingStats;
  last_10: HockeyPlayerCountingStats;
}

/** One player on the current NHL roster, with season counting stats. */
export interface HockeyRosterPlayer {
  player_id: number;
  first_name: string;
  last_name: string;
  common_name: string;
  country: string;
  position: string;
  number: number | null;
  /** Skater line, or goalie depth: 1 primary, 2 backup. */
  line: number | null;
  /** Power-play unit 1 or 2. Null when the player is not on a unit. */
  pp_unit: number | null;
  is_injured: boolean;
  injury_status: string | null;
  injury_note: string | null;
  games_played: number;
  goals: number;
  assists: number;
  points: number;
  shots_on_goal: number;
  shots_per_game: number | null;
  average_toi: string | null;
  save_percentage: number | null;
  goals_against_average: number | null;
  stat_windows: HockeyPlayerStatWindows;
  in_last_lineup: boolean;
}

/** Players sharing one section of the team roster. */
export interface HockeyRosterGroup {
  group_id: string;
  players: HockeyRosterPlayer[];
}

/** One dressed player who changed line, pair or goalie role. */
export interface HockeyLineupMove {
  player_id: number;
  common_name: string;
  previous_position: string;
  previous_line: number;
  position: string;
  line: number;
}

/** Seat changes versus the previous played match. */
export interface HockeyLineupChanges {
  match_date: string | null;
  moves: HockeyLineupMove[];
}

/** Current hockey roster from GET /teams/{id}/roster. */
export interface HockeyTeamRoster {
  team_id: number;
  team_name: string;
  goalkeepers: HockeyRosterPlayer[];
  defensemen: HockeyRosterPlayer[];
  forwards: HockeyRosterPlayer[];
  injured_players: number;
  groups: HockeyRosterGroup[];
  lineup_changes: HockeyLineupChanges;
}

export interface EventFamilyRef {
  id: number;
  name: string;
}

export interface MatchPredictionItem {
  prediction_id: number;
  event_id: number;
  event_name: string;
  event_family: EventFamilyRef | null;
  model_id: number;
  model_name: string | null;
  value: number | null;
  outcome: number | null;
}

export interface OddsItem {
  id: number;
  match_id: number;
  bookmaker_id: number;
  bookmaker_name: string;
  event_id: number;
  event_name: string;
  event_family: EventFamilyRef | null;
  odds: number;
}

export interface HockeyMatchStats {
  home_goals: number | null;
  away_goals: number | null;
  home_shots_on_goal: number | null;
  away_shots_on_goal: number | null;
  home_penalty_minutes: number | null;
  away_penalty_minutes: number | null;
  home_penalties: number | null;
  away_penalties: number | null;
  home_pp_goals: number | null;
  away_pp_goals: number | null;
  home_sh_goals: number | null;
  away_sh_goals: number | null;
  home_shots_accuracy: number | null;
  away_shots_accuracy: number | null;
  home_saves: number | null;
  away_saves: number | null;
  home_saves_accuracy: number | null;
  away_saves_accuracy: number | null;
  home_pp_accuracy: number | null;
  away_pp_accuracy: number | null;
  home_pk_accuracy: number | null;
  away_pk_accuracy: number | null;
  home_faceoffs_won: number | null;
  away_faceoffs_won: number | null;
  home_faceoffs_accuracy: number | null;
  away_faceoffs_accuracy: number | null;
  home_hits: number | null;
  away_hits: number | null;
  home_turnovers: number | null;
  away_turnovers: number | null;
  home_empty_net_goals: number | null;
  away_empty_net_goals: number | null;
}

export interface MatchBasicStats {
  home_goals: number | null;
  away_goals: number | null;
  home_xg: number | null;
  away_xg: number | null;
  home_possession: number | null;
  away_possession: number | null;
  home_shots: number | null;
  away_shots: number | null;
  home_shots_on_goal: number | null;
  away_shots_on_goal: number | null;
  home_free_kicks: number | null;
  away_free_kicks: number | null;
  home_corners: number | null;
  away_corners: number | null;
  home_offsides: number | null;
  away_offsides: number | null;
  home_fouls: number | null;
  away_fouls: number | null;
  home_yellow_cards: number | null;
  away_yellow_cards: number | null;
  home_red_cards: number | null;
  away_red_cards: number | null;
}

export type FootballMatchPeriod =
  | "full"
  | "first_half"
  | "second_half"
  | "extra_time";

export interface FootballMatchStatsByPeriod {
  full: MatchBasicStats | null;
  first_half: MatchBasicStats | null;
  second_half: MatchBasicStats | null;
  extra_time: MatchBasicStats | null;
}

export interface MatchPlayerStat {
  player_id: number;
  player_name: string;
  team_id: number;
  team_name: string;
  goals: number | null;
  assists: number | null;
  red_cards: number | null;
  yellow_cards: number | null;
  corners_won: number | null;
  shots: number | null;
  shots_on_target: number | null;
  blocked_shots: number | null;
  passes: number | null;
  crosses: number | null;
  tackles: number | null;
  offsides: number | null;
  fouls_conceded: number | null;
  fouls_won: number | null;
  saves: number | null;
}

export interface HockeyGoalieBoxscoreRow {
  player_id: number;
  player_name: string;
  team_id: number;
  team_name: string;
  points: number | null;
  penalty_minutes: number | null;
  time_on_ice: string | null;
  shots_against: number | null;
  shots_saved: number | null;
  saves_accuracy: number | null;
}

export interface HockeySkaterBoxscoreRow {
  player_id: number;
  player_name: string;
  team_id: number;
  team_name: string;
  goals: number | null;
  assists: number | null;
  points: number | null;
  plus_minus: number | null;
  penalty_minutes: number | null;
  shots_on_goal: number | null;
  time_on_ice: string | null;
}

export interface HockeyMatchBoxscore {
  goalies: HockeyGoalieBoxscoreRow[];
  skaters: HockeySkaterBoxscoreRow[];
}

export interface HockeyRatingParts {
  production: number;
  empty_net: number;
  shots: number;
  teammate_goals: number;
  faceoffs: number;
  goals_against: number;
  penalties: number;
  blocks: number;
  goaltending: number;
}

export interface HockeyRatedPlayer {
  player_id: number;
  player_name: string;
  group: "forward" | "defense" | "goalie";
  offense: number;
  defense: number;
  total: number;
  parts: HockeyRatingParts;
}

export interface HockeyRatedTeam {
  team_id: number;
  team_name: string;
  players: HockeyRatedPlayer[];
}

export interface HockeyGameRating {
  teams: HockeyRatedTeam[];
}

export type HockeyLineupStatus = "confirmed" | "probable";

export type HockeyPredictionStage = "initial" | "final";

export interface HockeyLineupPlayer {
  player_id: number;
  player_name: string;
  team_id: number;
  position: string;
  number: number | null;
  line: number;
  start_probability?: number | null;
}

export interface HockeyLineupLine {
  line: number;
  players: HockeyLineupPlayer[];
}

export interface HockeyTeamLineup {
  team_id: number;
  team_name: string;
  lines: HockeyLineupLine[];
  lineup_status?: HockeyLineupStatus | null;
  source?: string | null;
}

export interface HockeyScheduleSide {
  rest_days: number;
  is_b2b: boolean;
  games_last_7_days: number;
}

export interface HockeyScheduleContext {
  home: HockeyScheduleSide;
  away: HockeyScheduleSide;
}

export interface HockeyPlayerPredictionLine {
  event_id: number;
  line: number;
  expected_value: number;
  probability: number;
}

export interface HockeyPlayerPrediction {
  player_id: number;
  player_name: string;
  team_id: number;
  lines: HockeyPlayerPredictionLine[];
}

export interface HockeyPlayerPredictions {
  home: HockeyPlayerPrediction[];
  away: HockeyPlayerPrediction[];
}

export type HockeyPlayerEventMetric = "point" | "goal" | "assist" | "shot";

export interface HockeyPlayerEventRankingRow {
  rank: number;
  player_id: number;
  player_name: string;
  team_id: number;
  team_name: string;
  team_shortcut: string | null;
  match_id: number;
  game_date: string;
  opponent_name: string;
  opponent_shortcut: string | null;
  is_home: boolean;
  probability: number;
  expected_shots: number | null;
}

export interface HockeyPlayerEventRanking {
  metric: HockeyPlayerEventMetric;
  label: string;
  hint: string;
  rows: HockeyPlayerEventRankingRow[];
}

export interface HockeyPlayerEventRankingsResponse {
  match_count: number;
  rankings: HockeyPlayerEventRanking[];
}

export interface HockeyMatchLineups {
  home: HockeyTeamLineup;
  away: HockeyTeamLineup;
}

export type HockeyEventSide = "home" | "away";

export interface HockeyMatchEvent {
  id: number;
  team_id: number;
  team_name: string;
  player_id: number;
  player_name: string;
  event_id: number;
  event_name: string;
  period: number;
  event_time: string;
  description: string | null;
  is_power_play: boolean;
  is_empty_net: boolean;
  side: HockeyEventSide;
}

export interface BasketballLineupPlayer {
  player_id: number;
  player_name: string;
  team_id: number;
  number: number | null;
  starter: boolean;
}

export interface BasketballTeamLineup {
  team_id: number;
  team_name: string;
  players: BasketballLineupPlayer[];
}

export interface BasketballMatchLineups {
  home: BasketballTeamLineup;
  away: BasketballTeamLineup;
}

export interface FootballLineupPlayer {
  player_id: number | null;
  player_name: string;
  flash_id: string | null;
  shirt_number: number | null;
  is_starter: boolean;
  line_index: number | null;
  slot_index: number | null;
  came_on: boolean;
  minute_on: number | null;
  minute_off: number | null;
  replaced_player_id: number | null;
  replaced_flash_id: string | null;
  position: string | null;
  minutes_played: number | null;
}

export interface FootballTeamLineup {
  team_id: number;
  team_name: string;
  formation: string | null;
  starters: FootballLineupPlayer[];
  bench: FootballLineupPlayer[];
}

export interface FootballMatchLineups {
  home: FootballTeamLineup;
  away: FootballTeamLineup;
}

export type PlayedBetterFinalAssessment =
  | "HOME_PLAYED_BETTER"
  | "DRAW"
  | "AWAY_PLAYED_BETTER";

export interface MatchModelAssessment {
  model_id: number;
  model_name: string;
  model_version: string;
  assessment_type: string;
  home_played_better_probability: number;
  draw_probability: number;
  away_played_better_probability: number;
  final_assessment: PlayedBetterFinalAssessment;
  confidence: number | null;
  dominance_score: number | null;
  feature_snapshot: Record<string, number> | null;
  updated_at: string | null;
}

export interface HockeyGoalBucket {
  label: string;
  probability: number;
}

export interface HockeyExactScoreChance {
  score: string;
  probability: number;
}

export interface HockeyScoreChart {
  model_id: number;
  model_name: string;
  home_goals: HockeyGoalBucket[];
  away_goals: HockeyGoalBucket[];
  total_goals: HockeyGoalBucket[];
  exact_scores: HockeyExactScoreChance[];
}

export interface MatchDetails {
  id: number;
  league_id: number;
  season_id: number;
  sport_id: number | null;
  round: number | null;
  round_label: string | null;
  game_date: string;
  home_team: TeamInMatch;
  away_team: TeamInMatch;
  home_goals: number | null;
  away_goals: number | null;
  result: string;
  is_played: boolean;
  score_resolution: MatchScoreResolution | null;
  final_predictions: MatchPredictionItem[];
  hockey_score_charts: HockeyScoreChart[];
  prediction_analysis: PredictionPreviewResponse | null;
  odds: OddsItem[];
  stats: MatchBasicStats | null;
  stats_by_period: FootballMatchStatsByPeriod | null;
  analysis_period?: FootballMatchPeriod;
  hockey_stats: HockeyMatchStats | null;
  has_player_stats: boolean;
  head_to_head: HeadToHeadSummary;
  home_team_history: TeamSeasonMatchPoint[];
  away_team_history: TeamSeasonMatchPoint[];
  boxscore: MatchPlayerStat[] | null;
  hockey_boxscore: HockeyMatchBoxscore | null;
  hockey_game_rating: HockeyGameRating | null;
  hockey_lineups: HockeyMatchLineups | null;
  hockey_prediction_stage: HockeyPredictionStage | null;
  hockey_schedule_context: HockeyScheduleContext | null;
  hockey_player_predictions: HockeyPlayerPredictions | null;
  hockey_events: HockeyMatchEvent[] | null;
  basketball_lineups: BasketballMatchLineups | null;
  football_lineups: FootballMatchLineups | null;
  model_assessments: MatchModelAssessment[];
}

export type SettlementStatus = "pending" | "won" | "lost";
export type BetSortBy = "ev" | "probability" | "game_date" | "history";
export type BetSortOrder = "asc" | "desc";

export interface BetRecommendation {
  bet_id: number;
  match_id: number;
  league_id: number;
  league_name: string;
  season_id: number;
  game_date: string;
  home_team: TeamInMatch;
  away_team: TeamInMatch;
  event_id: number;
  event_name: string;
  event_family: EventFamilyRef | null;
  odds: number;
  probability: number;
  probability_pct: number;
  ev: number;
  ev_after_tax: number | null;
  bookmaker_id: number | null;
  bookmaker_name: string | null;
  model_id: number;
  model_name: string;
  settlement_status: SettlementStatus;
  custom_bet: boolean;
  history: TeamBetHistory | null;
}

export interface TeamBetHistoryPoint {
  value: number;
}

export interface TeamBetHistorySeries {
  sample: "home" | "away";
  played: number;
  hits: number;
  points: TeamBetHistoryPoint[];
  subject_name: string | null;
  subject_shortcut: string | null;
}

export interface TeamBetHistory {
  window: number;
  line: number;
  side: "over" | "under";
  series: TeamBetHistorySeries[];
}

export interface BetRecommendationsResponse {
  recommendations: BetRecommendation[];
  total_count: number;
  filters_applied: Record<string, unknown>;
}

export interface PlayerPropHistoryPoint {
  value: number;
}

export interface PlayerPropHistory {
  window: number;
  played: number;
  hits: number;
  points: PlayerPropHistoryPoint[];
}

export interface PlayerPropRecommendation {
  line_id: number;
  player_id: number;
  player_name: string;
  line: number;
  match_id: number;
  league_id: number;
  league_name: string;
  season_id: number;
  game_date: string;
  home_team: TeamInMatch;
  away_team: TeamInMatch;
  event_id: number;
  event_name: string;
  odds: number;
  probability: number;
  probability_pct: number;
  ev: number;
  ev_after_tax: number | null;
  bookmaker_id: number | null;
  bookmaker_name: string | null;
  model_id: number;
  model_name: string;
  settlement_status: SettlementStatus;
  history: PlayerPropHistory;
}

export interface PlayerPropRecommendationsResponse {
  recommendations: PlayerPropRecommendation[];
  total_count: number;
  filters_applied: Record<string, unknown>;
}

export type OpportunitySource = "bet" | "prediction";
export type OpportunityRankingBasis = "ev_after_tax" | "ev" | "probability";

export interface MarketOpportunity {
  match_id: number;
  sport_id: number;
  league_id: number;
  league_name: string;
  game_date: string;
  home_team: string;
  away_team: string;
  event_id: number;
  event_name: string;
  model_id: number | null;
  model_name: string | null;
  probability: number | null;
  probability_pct: number | null;
  odds: number | null;
  bookmaker_id: number | null;
  bookmaker_name: string | null;
  implied_probability: number | null;
  ev: number | null;
  ev_after_tax: number | null;
  source: OpportunitySource;
  ranking_basis: OpportunityRankingBasis;
}

export interface MarketOpportunitiesResponse {
  opportunities: MarketOpportunity[];
  total_count: number;
  filters_applied: Record<string, unknown>;
  source_counts: Record<string, number>;
  warnings: string[];
}

export type AnalyticsStatType = "ou" | "btts" | "result" | "all";
export type AnalyticsGroupBy = "none" | "team" | "league";
export type AnalyticsAggregationMetric = "accuracy" | "profit";

export interface ChartDistribution {
  labels: string[];
  values: number[];
  percentages: number[];
}

export interface ChartComparison {
  labels: string[];
  correct: number[];
  incorrect: number[];
}

export interface ChartData {
  distribution: ChartDistribution;
  comparison: ChartComparison;
}

export interface TypeBreakdownRow {
  key: string;
  total: number;
  correct: number;
  accuracy_pct: number | null;
  share_pct: number | null;
  profit: number | null;
}

export interface PredictionBetBreakdown {
  total: number;
  correct: number;
  accuracy_pct: number | null;
  profit_total: number | null;
  by_type: TypeBreakdownRow[];
  charts: ChartData;
}

export interface ModelCategoryRow {
  model_id: number;
  model_name: string;
  prediction_total: number;
  prediction_correct: number;
  prediction_accuracy_pct: number | null;
  bet_total: number;
  bet_correct: number;
  bet_accuracy_pct: number | null;
  profit_total: number;
}

export interface CategoryStatistics {
  predictions: PredictionBetBreakdown;
  bets: PredictionBetBreakdown;
  models?: ModelCategoryRow[];
}

export interface DistributionBucket {
  count: number;
  percentage: number;
}

export interface LeagueCharacteristics {
  played_matches: number;
  avg_goals_per_match: number;
  ou: Record<string, DistributionBucket>;
  btts: Record<string, DistributionBucket>;
  result: Record<string, DistributionBucket>;
}

export interface LeagueComparisonRow {
  league_id: number;
  league_name: string;
  played_matches: number;
  btts_yes_pct: number;
  over_2_5_pct: number;
  home_win_pct: number;
  away_win_pct: number;
}

export interface LeagueComparisonAverages {
  btts_yes_pct: number;
  over_2_5_pct: number;
  home_win_pct: number;
  away_win_pct: number;
}

export interface LeagueComparisons {
  leagues: LeagueComparisonRow[];
  averages: LeagueComparisonAverages;
}

export interface LeagueComparisonsResponse {
  comparisons: LeagueComparisons | null;
}

export interface ModelPredictionLeagueRow {
  league_id: number;
  league_name: string;
  total: number;
  correct: number;
  accuracy_pct: number;
}

export interface ModelPredictionLeagueComparison {
  model_id: number;
  model_name: string;
  leagues: ModelPredictionLeagueRow[];
  average_accuracy_pct: number;
}

export interface ModelBetProfitLeagueRow {
  league_id: number;
  league_name: string;
  total_bets: number;
  profit: number;
}

export interface ModelBetProfitLeagueComparison {
  model_id: number;
  model_name: string;
  leagues: ModelBetProfitLeagueRow[];
  total_profit: number;
}

export interface ModelPredictionLeagueFamilies {
  ou: ModelPredictionLeagueComparison[];
  btts: ModelPredictionLeagueComparison[];
  result: ModelPredictionLeagueComparison[];
}

export interface ModelBetProfitLeagueFamilies {
  ou: ModelBetProfitLeagueComparison[];
  btts: ModelBetProfitLeagueComparison[];
  result: ModelBetProfitLeagueComparison[];
}

export interface ModelLeagueComparisons {
  predictions: ModelPredictionLeagueFamilies;
  bet_profits: ModelBetProfitLeagueFamilies;
}

export interface EntityAggregationRow {
  entity_id: number | null;
  entity_name: string;
  total_predictions: number | null;
  correct_predictions: number | null;
  accuracy_pct: number | null;
  profit: number | null;
}

export interface AccuracyAggregation {
  metric: "accuracy";
  ou: EntityAggregationRow[] | null;
  btts: EntityAggregationRow[] | null;
  result: EntityAggregationRow[] | null;
}

export interface ProfitAggregation {
  metric: "profit";
  ou: EntityAggregationRow[] | null;
  btts: EntityAggregationRow[] | null;
  result: EntityAggregationRow[] | null;
}

export interface AnalyticsAggregations {
  by_team: AccuracyAggregation | null;
  by_league: AccuracyAggregation | ProfitAggregation | null;
}

export interface ModelAnalyticsResponse {
  categories: Record<string, CategoryStatistics>;
  aggregations: AnalyticsAggregations;
  league_comparisons: LeagueComparisons | null;
  model_league_comparisons: ModelLeagueComparisons | null;
  filters_applied: Record<string, unknown>;
}

export interface ModelSummary {
  id: number;
  name: string;
  active: number;
  sport_id: number;
  sport_name: string | null;
}

export interface ModelListResponse {
  models: ModelSummary[];
  total_models: number;
}

export interface ModelEventFamily {
  id: number;
  sport_id: number;
  name: string;
}

export interface ModelSupportedEvent {
  id: number;
  name: string;
  family_id: number;
  family_name: string;
}

export interface ModelDetailsResponse {
  id: number;
  name: string;
  active: number;
  sport_id: number;
  sport_name: string | null;
  event_families: ModelEventFamily[];
  supported_events: ModelSupportedEvent[];
  total_events: number;
}

export interface EventFamilySummary {
  id: number;
  sport_id: number;
  name: string;
  sport_name: string | null;
  description: string | null;
}

export interface EventFamilyListResponse {
  event_families: EventFamilySummary[];
  total_families: number;
}

export interface EventFamilyMappingItem {
  id: number;
  event_id: number;
  event_family_id: number;
  event_name: string | null;
  family_name: string | null;
}

export interface EventFamilyEventsResponse {
  family_events: EventFamilyMappingItem[];
  total_events: number;
}

export interface FilterOption {
  id: number;
  label: string;
}

export interface PlayerSport {
  sport_id: number;
  label: string;
  emoji: string;
  available: boolean;
}

export interface PlayerSportsListResponse {
  sports: PlayerSport[];
  total_count: number;
}

export interface PlayerCountryOption {
  id: number;
  name: string;
  emoji: string | null;
}

export interface PlayerCountriesResponse {
  countries: PlayerCountryOption[];
  total_count: number;
}

export interface PlayerTeamOption {
  id: number;
  name: string;
  country_id: number | null;
}

export interface PlayerTeamsResponse {
  teams: PlayerTeamOption[];
  total_count: number;
}

export interface PlayerSeasonOption {
  season_id: number;
  years: string;
}

export interface PlayerSeasonsResponse {
  seasons: PlayerSeasonOption[];
  total_count: number;
}

export interface FootballPlayerSummary {
  id: number;
  common_name: string;
  current_team_id: number;
  position: string | null;
}

export interface FootballPlayersListResponse {
  players: FootballPlayerSummary[];
  total_count: number;
  season_id: number;
}

export interface FootballPlayerStatsSummary {
  goals: number;
  assists: number;
  shots: number;
  shots_on_target: number;
  fouls_conceded: number;
  yellow_cards: number;
}

export interface FootballPlayerMatchStat {
  match_id: number;
  home_team: string;
  away_team: string;
  match_date: string;
  opponent_shortcut: string;
  opponent_name: string;
  goals: number;
  assists: number;
  shots: number;
  shots_on_target: number;
  fouls_conceded: number;
  yellow_cards: number;
}

export interface FootballPlayerMatchStatsResponse {
  player_id: number;
  season_id: number;
  match_count: number;
  summary: FootballPlayerStatsSummary;
  matches: FootballPlayerMatchStat[];
}

export interface HockeyPlayerStatsSummary {
  is_goalie: boolean;
  points: number | null;
  goals: number | null;
  assists: number | null;
  plus_minus: number | null;
  penalty_minutes: number | null;
  average_penalty_minutes: number | null;
  average_sog: number | null;
  average_toi: string | null;
  shots_against: number | null;
  shots_saved: number | null;
  saves_acc: number | null;
}

export interface HockeyPlayerMatchStat {
  match_id: number;
  home_team: string;
  away_team: string;
  match_date: string;
  opponent_shortcut: string;
  opponent_name: string;
  toi: string;
  toi_minutes: number;
  points: number | null;
  goals: number | null;
  assists: number | null;
  plus_minus: number | null;
  penalty_minutes: number | null;
  sog: number | null;
  shots_against: number | null;
  shots_saved: number | null;
  saves_acc: number | null;
  rating: number | null;
}

export interface HockeyPlayerMatchStatsResponse {
  player_id: number;
  season_id: number;
  match_count: number;
  player_role: "skater" | "goalie";
  summary: HockeyPlayerStatsSummary;
  matches: HockeyPlayerMatchStat[];
}

export interface PlayerProfileFilters {
  player_id: number;
  season_id: number | null;
  opponent_team_id: number | null;
  own_team_id: number | null;
  teammate_id: number | null;
}

export interface HockeyPlayerEventSplit {
  goals: number;
  power_play_goals: number;
  empty_net_goals: number;
  goals_period_1: number;
  goals_period_2: number;
  goals_period_3: number;
  goals_overtime: number;
  shootout_goals: number;
  minor_penalties: number;
  major_penalties: number;
  misconduct_penalties: number;
  unsportsmanlike_penalties: number;
  disallowed_goals: number;
}

export interface HockeyPlayerSliceMatch {
  match_id: number;
  game_date: string;
  season_id: number;
  season_years: string;
  own_team_id: number;
  own_team_name: string;
  opponent_team_id: number;
  opponent_name: string;
  opponent_shortcut: string;
  venue: "home" | "away";
  home_goals: number | null;
  away_goals: number | null;
  result: string | null;
  toi: string;
  toi_minutes: number;
  points: number | null;
  goals: number | null;
  assists: number | null;
  plus_minus: number | null;
  penalty_minutes: number | null;
  sog: number | null;
  shots_against: number | null;
  shots_saved: number | null;
  saves_acc: number | null;
  power_play_goals: number;
  empty_net_goals: number;
  rating: number | null;
}

export interface HockeyPlayerProfileBody {
  sport_id: typeof HOCKEY_SPORT_ID;
  player_role: "skater" | "goalie";
  summary: HockeyPlayerStatsSummary;
  event_split: HockeyPlayerEventSplit;
  matches: HockeyPlayerSliceMatch[];
}

export interface PlayerProfileResponse {
  player_id: number;
  player_name: string;
  sport_id: number;
  filters: PlayerProfileFilters;
  match_count: number;
  truncated: boolean;
  // Kolejny sport zamienia to pole na unię rozróżnianą po sport_id.
  body: HockeyPlayerProfileBody;
}

export interface PlayerSearchHit {
  player_id: number;
  player_name: string;
  position: string | null;
  current_team_name: string | null;
}

export interface PlayerSearchResponse {
  players: PlayerSearchHit[];
  total_count: number;
}

export interface HockeyRatingAverage {
  player_id: number;
  player_name: string;
  team_name: string;
  games: number;
  average: number;
}

export interface HockeyRatingGame {
  player_id: number;
  player_name: string;
  match_id: number;
  match_date: string;
  opponent_name: string;
  total: number;
}

export interface HockeyRatingPositionGames {
  best_games: HockeyRatingGame[];
  worst_games: HockeyRatingGame[];
}

export interface HockeyRatingBoard {
  season_id: number;
  window: number;
  averages: HockeyRatingAverage[];
  worst_averages: HockeyRatingAverage[];
  forward: HockeyRatingPositionGames;
  defense: HockeyRatingPositionGames;
  goalie: HockeyRatingPositionGames;
}

export type PlayerMatchStatsResponse =
  | FootballPlayerMatchStatsResponse
  | HockeyPlayerMatchStatsResponse;

export type FootballPlayerStatKey =
  | "goals"
  | "assists"
  | "shots"
  | "shots_on_target"
  | "fouls_conceded"
  | "yellow_cards";

export type HockeySkaterStatKey =
  | "points"
  | "goals"
  | "assists"
  | "sog"
  | "plus_minus"
  | "penalty_minutes"
  | "toi_minutes"
  | "rating";

export type HockeyGoalieStatKey =
  | "shots_against"
  | "shots_saved"
  | "saves_acc"
  | "toi_minutes"
  | "rating";

export type PlayerStatKey =
  | FootballPlayerStatKey
  | HockeySkaterStatKey
  | HockeyGoalieStatKey;

export type ChatMessageRole = "user" | "assistant";

export interface ChatSportContext {
  sport_id: number;
  label: string;
}

export interface ChatMessage {
  id: string;
  role: ChatMessageRole;
  content: string;
  answer?: ChatAnswer;
}

export type ChatChartType = "bar" | "line";

export interface ChatChartPoint {
  label: string;
  value: number;
  secondaryValue?: number | null;
  metadata?: Record<string, string | number | boolean | null>;
}

export interface ChatChartSpec {
  type: ChatChartType;
  title: string;
  xLabel?: string;
  yLabel?: string;
  seriesLabel?: string;
  secondarySeriesLabel?: string;
  points: ChatChartPoint[];
}

export interface ChatTableSpec {
  title: string;
  columns: string[];
  rows: (string | number | null)[][];
}

export interface ChatDataSource {
  label: string;
  endpoint: string;
  params?: Record<string, string | number | boolean | null>;
}

export interface ChatAnswer {
  answerText: string;
  chart?: ChatChartSpec | null;
  table?: ChatTableSpec | null;
  dataSources: ChatDataSource[];
  warnings: string[];
}

export type ChatProvider = "cursor" | "openrouter";

export interface ChatRequest {
  messages: Pick<ChatMessage, "role" | "content">[];
  sport: ChatSportContext;
  provider?: ChatProvider;
}

export interface ChatResponse {
  answer: ChatAnswer;
  provider: ChatProvider;
}

export type RatingMetric = "elo";

export interface RatingPoint {
  match_id: number;
  round_number: number | null;
  played_at: string;
  rating: number;
}

export interface TeamRatingProgress {
  team_id: number;
  team_name: string;
  team_shortcut: string | null;
  start_rating: number;
  current_rating: number;
  change: number;
  current_rank: number;
  points: RatingPoint[];
}

export interface RatingProgressResponse {
  league_id: number;
  league_name: string;
  season_id: number;
  season_years: string;
  metric: RatingMetric;
  last_played_match_id: number | null;
  last_played_at: string | null;
  teams: TeamRatingProgress[];
  biggest_rise: TeamRatingProgress | null;
  biggest_fall: TeamRatingProgress | null;
}

export type SeasonProjectionMode = "from_now" | "from_season_start";

export interface SeasonProjectionModeFlags {
  league_id: number;
  season_id: number;
  from_now: boolean;
  from_season_start: boolean;
}

export interface SeasonProjectionSpecialSlots {
  top_slots: number;
  bot_slots: number;
}

export interface SeasonProjectionStandingRow {
  team_id: number;
  team_name: string;
  current_position: number;
  current_points: number;
  expected_position: number;
  most_likely_position: number;
  position_min: number;
  position_max: number;
  expected_points: number;
  points_variance: number;
  points_stddev: number;
  points_p05: number;
  points_p50: number;
  points_p95: number;
  points_min: number;
  points_max: number;
  expected_goal_difference: number;
  position_probabilities: number[];
  champion_probability: number;
  top_probability: number | null;
  bot_probability: number | null;
}

export interface SeasonProjectionResponse {
  league_id: number;
  season_id: number;
  mode: SeasonProjectionMode;
  generated_at: string;
  model_name: string;
  model_version: string;
  n_trials: number;
  fixed_matches: number;
  simulated_matches: number;
  is_stale: boolean;
  special_slots: SeasonProjectionSpecialSlots | null;
  standings: SeasonProjectionStandingRow[];
}

/** 1X2 pick stored by Champions League Typer. */
export type TyperOutcome = "1" | "X" | "2";

/** Team embedded in a Typer match card. */
export interface TyperTeam {
  id: number;
  name: string;
  shortcut: string;
}

/** One append-only audit row for the current user's 1X2 pick. */
export interface TyperPredictionChange {
  match_id: number;
  user_uuid: string;
  display_name: string;
  previous_outcome: TyperOutcome | null;
  new_outcome: TyperOutcome;
  changed_at: string;
}

/** Published Typer match with private pick, odds and own audit. */
export interface TyperMatch {
  match_id: number;
  season_id: number;
  round_number: number;
  game_date: string;
  published_at: string;
  is_locked: boolean;
  result: string | null;
  home_team: TyperTeam;
  away_team: TyperTeam;
  odds_home: number | null;
  odds_draw: number | null;
  odds_away: number | null;
  outcome: TyperOutcome | null;
  points: number | null;
  changes: TyperPredictionChange[];
}

/** Published matches grouped by round. */
export interface TyperRound {
  round_number: number;
  round_label: string;
  matches: TyperMatch[];
}

/** Response model for GET /typer-lm/dashboard. */
export interface TyperDashboardResponse {
  season_id: number;
  rounds: TyperRound[];
}

/** Contestant who has at least one pick among revealed matches. */
export interface TyperRevealedParticipant {
  user_uuid: string;
  display_name: string;
}

/** One revealed 1X2 pick for a started published match. */
export interface TyperRevealedPick {
  user_uuid: string;
  outcome: TyperOutcome;
}

/** Started published match with revealed picks for the matrix. */
export interface TyperRevealedMatch {
  match_id: number;
  game_date: string;
  result: TyperOutcome | null;
  home_team: TyperTeam;
  away_team: TyperTeam;
  picks: TyperRevealedPick[];
}

/** Response model for GET /typer-lm/revealed-predictions. */
export interface TyperRevealedPredictionsResponse {
  season_id: number;
  round_number: number;
  round_label: string;
  participants: TyperRevealedParticipant[];
  matches: TyperRevealedMatch[];
}

/** Body for PUT /typer-lm/predictions/{match_id}. */
export interface SaveTyperPredictionRequest {
  outcome: TyperOutcome;
}

/** Result of creating or updating a 1X2 pick. */
export interface SaveTyperPredictionResponse {
  match_id: number;
  outcome: TyperOutcome;
  previous_outcome: TyperOutcome | null;
  audit_written: boolean;
  created_at: string;
  updated_at: string;
}

/** Ranking row with aggregates only — no other users' picks. */
export interface TyperLeaderboardRow {
  place: number;
  user_uuid: string;
  display_name: string;
  match_points: number;
  long_term_points: number;
  total_points: number;
  correct_predictions: number;
  settled_predictions: number;
}

/** Champions League match offered for Typer publication. */
export interface TyperAdminCandidate {
  match_id: number;
  season_id: number;
  round_number: number;
  game_date: string;
  home_team: TyperTeam;
  away_team: TyperTeam;
  is_published: boolean;
  has_complete_superbet_odds: boolean;
}

/** Response model for GET /typer-lm/admin/candidates. */
export interface TyperAdminCandidatesResponse {
  season_id: number;
  round_number: number;
  candidates: TyperAdminCandidate[];
  total_count: number;
  group_match_count: number;
}

/** Body for POST /typer-lm/admin/publications. */
export interface PublishTyperMatchesRequest {
  season_id: number;
  round_number: number;
  match_ids: number[];
}

/** One published Typer match. */
export interface TyperPublication {
  match_id: number;
  season_id: number;
  round_number: number;
  published_at: string;
}

/** Response model for POST /typer-lm/admin/publications. */
export interface PublishTyperMatchesResponse {
  publications: TyperPublication[];
  total_count: number;
}

/** League-phase participant offered as a long-term pick. */
export interface LongTermTeam {
  team_id: number;
  team_name: string;
  team_shortcut: string;
}

/** League-phase table row used in the admin ranked-table proposal. */
export interface LongTermStandingTeam extends LongTermTeam {
  played: number;
  points: number;
  goal_difference: number;
  goals_for: number;
}

/** One append-only audit snapshot of a full long-term pick set. */
export interface LongTermPickChange {
  id: number;
  market_id: number;
  user_uuid: string;
  display_name: string;
  previous_team_ids: number[] | null;
  new_team_ids: number[];
  previous_subject_text: string | null;
  new_subject_text: string | null;
  previous_is_text_correct: boolean | null;
  new_is_text_correct: boolean | null;
  changed_at: string;
}

/** One long-term market with private picks and own audit. */
export interface LongTermMarketCard {
  market_id: number;
  league_id: number;
  season_id: number;
  market_key: string;
  title: string;
  description: string | null;
  selection_size: number;
  points_per_correct: number;
  points_per_exact_position: number;
  market_kind: string;
  scoring_kind: string;
  top_zone_size: number;
  bot_zone_size: number;
  settled_at: string | null;
  deadline_at: string | null;
  is_locked: boolean;
  candidates: LongTermTeam[];
  picked_team_ids: number[];
  result_team_ids: number[];
  picked_subject_text: string | null;
  result_subject_texts: string[];
  picked_is_text_correct: boolean | null;
  result_is_text_correct: boolean | null;
  points: number | null;
  changes: LongTermPickChange[];
}

/** Response model for GET /typer-lm/long-term. */
export interface LongTermDashboardResponse {
  season_id: number;
  markets: LongTermMarketCard[];
}

/**
 * Client payload for PUT picks / POST settle.
 * Ranked table still sends only teamIds.
 */
export interface LongTermPicksPayload {
  teamIds?: number[];
  subjectTexts?: string[];
  isTextCorrect?: boolean;
}

/** Result of creating or replacing a long-term pick set. */
export interface SaveLongTermPicksResponse {
  market_id: number;
  team_ids: number[];
  previous_team_ids: number[] | null;
  subject_texts: string[];
  previous_subject_text: string | null;
  is_text_correct: boolean | null;
  previous_is_text_correct: boolean | null;
  audit_written: boolean;
}

/** Admin ranked-table proposal; never awards points by itself. */
export interface LongTermAutoResultResponse {
  market_id: number;
  league_id: number;
  season_id: number;
  market_key: string;
  selection_size: number;
  points_per_correct: number;
  points_per_exact_position: number;
  top_zone_size: number;
  bot_zone_size: number;
  settled_at: string | null;
  settled_by_uuid: string | null;
  settled_by_display_name: string | null;
  is_complete: boolean;
  is_proposal: boolean;
  participant_count: number;
  settled_match_count: number;
  min_matches_per_team: number;
  max_matches_per_team: number;
  required_participant_count: number;
  required_matches_per_team: number;
  required_settled_match_count: number;
  proposed_team_ids: number[];
  proposed_top_team_ids: number[];
  proposed_bot_team_ids: number[];
  proposed_teams: LongTermStandingTeam[];
  result_team_ids: number[];
  standings: LongTermStandingTeam[];
}

/** Approved or corrected long-term result set. */
export interface SettleLongTermResponse {
  market_id: number;
  team_ids: number[];
  subject_texts: string[];
  is_text_correct: boolean | null;
  settled_by_uuid: string | null;
  settled_by_display_name: string | null;
  settled_at: string;
  result_team_ids: number[];
}

/** Public admin view of a user account from GET/POST/PUT /admin/users. */
export interface AdminUser {
  uuid: string;
  username: string;
  display_name: string | null;
  is_active: boolean;
  is_admin: boolean;
  is_system: boolean;
  first_login: boolean;
  created_at: string | null;
  updated_at: string | null;
}

/** Payload for POST /admin/users. Temporary password is input-only. */
export interface CreateUserRequest {
  username: string;
  temporary_password: string;
  display_name: string | null;
  is_admin: boolean;
}

/** Payload for PUT /admin/users/{uuid}/active. */
export interface UserActiveUpdate {
  is_active: boolean;
}

/** Payload for PUT /admin/users/{uuid}/admin. */
export interface UserAdminUpdate {
  is_admin: boolean;
}

/** Admin view of a league from GET/POST/PUT /admin/leagues, including inactive rows. */
export interface AdminLeague {
  id: number;
  name: string | null;
  country_id: number | null;
  country_name: string | null;
  country_emoji: string | null;
  sport_id: number | null;
  sport_name: string | null;
  active: boolean;
  last_update: string | null;
  current_season_id: number | null;
  tier: number | null;
  has_player_stats: boolean;
}

/** Payload for POST /admin/leagues. Name must be non-empty. */
export interface CreateLeagueRequest {
  name: string;
  country_id: number;
  sport_id: number;
  current_season_id: number | null;
  tier: number | null;
  has_player_stats: boolean;
}

/** Payload for PUT /admin/leagues/{id}/active. */
export interface LeagueActiveUpdate {
  active: boolean;
}

/** Country dropdown row from GET /admin/countries. */
export interface AdminCountry {
  id: number;
  name: string | null;
  short_name: string | null;
  emoji: string | null;
}

/** Sport dropdown row from GET /admin/sports. */
export interface AdminSport {
  id: number;
  name: string;
}

/** Season dropdown row from GET /admin/seasons (`years`, not `name`). */
export interface AdminSeason {
  id: number;
  years: string;
}

/** Stake entry mode for POST /tipsters/me/coupons. */
export type StakeInputMode = "money" | "units";

/** How the leg odds were sourced. */
export type LegSource = "catalog" | "custom_odds";

/** Bankroll currency codes accepted by /tipsters. */
export type CurrencyCode = "PLN" | "EUR" | "USD";

/** Ranking sort fields for GET /tipsters/leaderboard. */
export type LeaderboardSortBy =
  | "profit_total"
  | "roi_pct"
  | "accuracy_pct"
  | "avg_odds"
  | "avg_profit"
  | "bets_count"
  | "current_balance";

/** Ranking sort direction for GET /tipsters/leaderboard. */
export type LeaderboardSortOrder = "asc" | "desc";

/**
 * Event-family ranking filter. OTHER and 0 are unmapped markets;
 * a positive id is a catalog family.
 */
export type TipsterEventFamilyFilter = "OTHER" | 0 | number;

/** Full bankroll document returned to the owner. */
export interface BankrollSettings {
  user_id: number;
  currency: CurrencyCode;
  initial_capital: number;
  unit_size: number;
  current_balance: number;
  open_stake: number;
  realized_pnl: number;
}

/** Bankroll fields visible to a non-owner. */
export interface PublicBankroll {
  currency: CurrencyCode;
  current_balance: number;
}

/** Onboarding or settings update for PUT /tipsters/me/bankroll. */
export interface BankrollConfigureRequest {
  currency: CurrencyCode;
  initial_capital: number;
  unit_size: number;
}

/** Body for POST /tipsters/me/top-up. */
export interface TopUpRequest {
  amount: number;
}

/** One coupon leg with a single bookmaker price. */
export interface CouponLegCreate {
  match_id: number;
  event_ids: number[];
  odds: number;
  source: LegSource;
  bookmaker_id: number | null;
}

/** Payload for POST /tipsters/me/coupons. */
export interface CouponCreateRequest {
  stake_input_mode: StakeInputMode;
  stake_amount: number | null;
  stake_units: number | null;
  legs: CouponLegCreate[];
}

/** Body for POST /tipsters/me/advise-stake. Same legs as coupon create. */
export interface AdviseStakeRequest {
  confidence: number;
  legs: CouponLegCreate[];
}

/** One blended leg. Probabilities stay on the 0-1 scale. */
export interface LegAdvice {
  match_id: number;
  event_ids: number[];
  model_probability: number | null;
  implied_probability: number;
  agent_liked: boolean;
  p_used: number;
}

/** Stake suggestion. A zero stake with no_bet is a valid answer. */
export interface StakeAdvice {
  suggested_stake: number;
  suggested_units: number;
  kelly_fraction: number;
  p_blend: number;
  combined_odds: number;
  no_bet: boolean;
  reason: string;
  legs: LegAdvice[];
  limits_applied: string[];
}

/** Advice plus bankroll context. The endpoint does not write a coupon. */
export interface AdviseStakeResponse {
  advice: StakeAdvice;
  currency: CurrencyCode;
  current_balance: number;
  unit_size: number;
}

/** Closed suggestion floors. Weaker candidates are omitted by the API. */
export type EventSuggestionTier = "S" | "A" | "B";

/** One draft leg sent to the event advisor. Odds stay off this body. */
export interface SuggestEventLeg {
  match_id: number;
  event_ids: number[];
}

/** Body for POST /tipsters/me/suggest-events. An empty list is valid. */
export interface SuggestEventsRequest {
  legs: SuggestEventLeg[];
}

/** One suggested event. It is not a placed bet. */
export interface EventSuggestion {
  tier: EventSuggestionTier;
  match_id: number;
  event_id: number;
  event_name: string;
  league_id: number;
  league_name: string;
  home_name: string;
  away_name: string;
  game_date: string;
  odds: number;
  bookmaker_id: number;
  score: number;
  reasons: string[];
}

/** The three floors. Empty lists are a valid answer. */
export interface EventSuggestionTiers {
  S: EventSuggestion[];
  A: EventSuggestion[];
  B: EventSuggestion[];
}

/** Suggestions for one click. The endpoint does not store them. */
export interface SuggestEventsResponse {
  cold_start: boolean;
  history_events: number;
  odds_low: number | null;
  odds_high: number | null;
  tiers: EventSuggestionTiers;
}

/** Persisted coupon leg with nested catalog event IDs. */
export interface CouponLegSummary {
  id: number;
  match_id: number;
  home_name: string | null;
  away_name: string | null;
  match_result: string | null;
  home_goals: number | null;
  away_goals: number | null;
  event_ids: number[];
  event_names: string[];
  odds: number;
  bookmaker_id: number | null;
  source: LegSource;
  outcome: number | null;
}

/** Coupon row with nested legs; combined_odds comes from the API. */
export interface CouponSummary {
  id: number;
  user_id: number;
  stake_amount: number;
  stake_units: number | null;
  stake_input_mode: StakeInputMode;
  combined_odds: number;
  settled: number;
  outcome: number | null;
  profit: number | null;
  created_at: string | null;
  legs: CouponLegSummary[];
}

/** Paginated coupon history. */
export interface CouponPage {
  items: CouponSummary[];
  total: number;
  page: number;
  page_size: number;
}

/**
 * One breakdown bucket.
 * Coupon lens: count and profit describe whole coupons.
 * Single lens: each leg at the coupon stake (odds × stake − stake).
 */
export interface PerformanceItem {
  event_family_id: number | null;
  event_family_name: string | null;
  league_id: number | null;
  league_name: string | null;
  league_tier: number | null;
  country_id: number | null;
  country_name: string | null;
  country_emoji: string | null;
  count: number;
  won: number;
  accuracy: number | null;
  legs_count: number;
  legs_won: number;
  legs_accuracy: number | null;
  legs_won_on_lost_coupons: number;
  stake_total: number;
  profit_total: number;
  avg_profit: number | null;
  avg_odds: number | null;
  roi_pct: number | null;
}

/** Legs recounted as singles at the coupon stake. Each leg once in the total. */
export interface PerformanceSingles {
  by_event_family: PerformanceItem[];
  by_league: PerformanceItem[];
  by_country: PerformanceItem[];
  best_event_family: PerformanceItem | null;
  worst_event_family: PerformanceItem | null;
  best_league: PerformanceItem | null;
  worst_league: PerformanceItem | null;
  best_country: PerformanceItem | null;
  worst_country: PerformanceItem | null;
  count: number;
  stake_total: number;
  profit_total: number;
}

/**
 * Coupon lens plus a single-bet lens.
 * Bucket profits overlap; settled_profit counts each coupon once.
 */
export interface PerformanceBreakdown {
  by_event_family: PerformanceItem[];
  by_league: PerformanceItem[];
  by_country: PerformanceItem[];
  best_event_family: PerformanceItem | null;
  worst_event_family: PerformanceItem | null;
  best_league: PerformanceItem | null;
  worst_league: PerformanceItem | null;
  best_country: PerformanceItem | null;
  worst_country: PerformanceItem | null;
  settled_count: number;
  settled_stake: number;
  settled_profit: number;
  open_stake: number;
  unit_size: number | null;
  singles: PerformanceSingles;
}

/** Coupon counts the coupon once; single counts one settled leg. */
export type ResultCalendarLens = "coupon" | "single";

/** Bucket size for the result calendar. */
export type ResultCalendarGrain = "day" | "week" | "month" | "year";

/** One non-empty day, week, month or year of settled results. */
export interface ResultCalendarBucket {
  start: string;
  end: string;
  profit: number;
  stake: number;
  count: number;
}

/**
 * Settled results for one lens and grain.
 * Totals sum `buckets` for the viewed period. Grain `year` spans the
 * whole history plus the current year. Dates are `YYYY-MM-DD`.
 */
export interface ResultCalendar {
  lens: ResultCalendarLens;
  grain: ResultCalendarGrain;
  anchor: string;
  period_start: string;
  period_end: string;
  profit_total: number;
  stake_total: number;
  count: number;
  unit_size: number | null;
  buckets: ResultCalendarBucket[];
}

/** One ranking row; coupon lists are never included. */
export interface LeaderboardRow {
  user_id: number;
  username: string;
  display_name: string | null;
  is_system: boolean;
  currency: CurrencyCode;
  bets_count: number;
  won_count: number;
  accuracy_pct: number | null;
  legs_count: number;
  legs_won: number;
  legs_won_on_lost_coupons: number;
  stake_total: number;
  profit_total: number;
  avg_profit: number | null;
  avg_odds: number | null;
  roi_pct: number | null;
  current_balance: number;
}

/** Paginated ranking of users who have a bankroll row. */
export interface LeaderboardResponse {
  items: LeaderboardRow[];
  total: number;
}

/** Public identity; coupons only for the owner or a system target. */
export interface TipsterProfileResponse {
  user_id: number;
  username: string;
  display_name: string | null;
  is_system: boolean;
  bankroll: BankrollSettings | PublicBankroll | null;
  coupons: CouponPage | null;
  performance: PerformanceBreakdown | null;
}

/** Upcoming unfinished football match for the coupon picker. */
export interface CatalogMatch {
  id: number;
  league_id: number;
  league_name: string | null;
  league_tier: number | null;
  game_date: string | null;
  result: string | null;
  home_id: number;
  home_name: string;
  home_shortcut: string | null;
  away_id: number;
  away_name: string;
  away_shortcut: string | null;
}

/** Settleable catalog event shown in the picker. */
export interface CatalogEvent {
  id: number;
  name: string;
}

/** Default price for one catalog event; null when the database has none. */
export interface SuggestedCatalogOdds {
  odds: number | null;
  bookmaker_id: number | null;
}

/** Matches and settleable events as separate lists. */
export interface CatalogMatchesResponse {
  matches: CatalogMatch[];
  events: CatalogEvent[];
}

/** Counters from an admin-triggered settlement cycle. */
export interface SettlementResult {
  legs_settled: number;
  coupons_settled: number;
  legs_skipped: number;
}

/** Query for GET /tipsters/me/coupons. */
export interface TipsterCouponsQuery {
  settled?: 0 | 1;
  page?: number;
  pageSize?: number;
  applyTax?: boolean;
}

/** Query for GET /tipsters/leaderboard. */
export interface TipsterLeaderboardQuery {
  isSystem?: 0 | 1;
  leagueIds?: number[];
  tier?: number;
  eventIds?: number[];
  eventFamily?: TipsterEventFamilyFilter;
  dateFrom?: string;
  dateTo?: string;
  sortBy?: LeaderboardSortBy;
  sortOrder?: LeaderboardSortOrder;
  page?: number;
  pageSize?: number;
  applyTax?: boolean;
}

/** Query for GET /tipsters/catalog/matches. */
export interface TipsterCatalogQuery {
  dateFrom?: string;
  dateTo?: string;
  leagueIds?: number[];
}

/** Coupon pager for GET /tipsters/profile/{username}. */
export interface TipsterProfileQuery {
  page?: number;
  pageSize?: number;
  applyTax?: boolean;
}

/** Query for both result-calendar GET endpoints. `anchor` is `YYYY-MM-DD`. */
export interface ResultCalendarQuery {
  lens: ResultCalendarLens;
  grain: ResultCalendarGrain;
  anchor: string;
  applyTax?: boolean;
}
