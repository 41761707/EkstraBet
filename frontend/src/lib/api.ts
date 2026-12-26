import "server-only";

/**
 * Server-only FastAPI client for RSC / route handlers.
 * Browser code must use `@/lib/apiClient` (BFF paths only).
 */

import { cache } from "react";
import { redirect } from "next/navigation";

import { decodeRouteParam } from "@/lib/leaguePaths";
import {
  ApiError,
  applySearchParams,
  normalizeMatchDetails,
  parseErrorMessage,
  type SearchParams,
} from "@/lib/apiShared";
import { getServerAuthHeaders } from "@/lib/auth";
import {
  compareBetEventOptions,
  mergeEventFilterOption,
  type EventFilterOption,
} from "@/lib/betEventOptions";
import { FIRST_LOGIN_PATH, isFirstLoginRequiredError } from "@/lib/firstLogin";
import {
  loadModelsGroupedByFamily,
  type ModelsByFamily,
} from "@/lib/modelsByFamily";
import type { PlayerProfileQuery } from "@/lib/playerProfileParams";
import { getApiBaseUrl } from "@/lib/runtimeConfig";
import { FOOTBALL_SPORT_ID } from "@/types/api";
import type {
  AdminCountry,
  AdminLeague,
  AdminSeason,
  AdminSport,
  AdminUser,
  AnalyticsAggregationMetric,
  AnalyticsGroupBy,
  AnalyticsStatType,
  BankrollSettings,
  BetRecommendationsResponse,
  BetSortBy,
  BetSortOrder,
  PlayerPropRecommendationsResponse,
  CatalogMatchesResponse,
  CouponPage,
  DailyMatchesResponse,
  EventFamilyEventsResponse,
  EventFamilyListResponse,
  FavoriteLeagueIdsResponse,
  FootballMatchPeriod,
  LeagueDetails,
  LeagueCharacteristics,
  LeagueComparisonsResponse,
  LeagueMatchesListResponse,
  LeagueBracketResponse,
  LeagueRoundsListResponse,
  LeagueTournamentsResponse,
  LeagueTournamentKey,
  LeaguesListResponse,
  LeagueStandingsResponse,
  LeaderboardResponse,
  MatchDetails,
  ModelAnalyticsResponse,
  ModelDetailsResponse,
  ModelListResponse,
  SettlementStatus,
  SportLeagueStatsResponse,
  SportMatchesListResponse,
  SportStandingScope,
  SportStandingsResponse,
  SportTeamHistoryResponse,
  PerformanceBreakdown,
  SportTeamsListResponse,
  StandingScope,
  TeamProfile,
  HockeyTeamRoster,
  HockeyPlayerEventRankingsResponse,
  FilterOption,
  PlayerSportsListResponse,
  PlayerCountriesResponse,
  PlayerTeamsResponse,
  PlayerSeasonsResponse,
  FootballPlayersListResponse,
  PlayerMatchStatsResponse,
  PlayerProfileResponse,
  PredictionPreviewRequest,
  PredictionPreviewResponse,
  RatingMetric,
  RatingProgressResponse,
  TeamsListResponse,
  TyperAdminCandidatesResponse,
  TyperDashboardResponse,
  TyperLeaderboardRow,
  LongTermAutoResultResponse,
  LongTermDashboardResponse,
  TipsterCatalogQuery,
  TipsterCouponsQuery,
  TipsterLeaderboardQuery,
  TipsterProfileQuery,
  TipsterProfileResponse,
  UserPublic,
} from "@/types/api";

export { ApiError, normalizeMatchDetails } from "@/lib/apiShared";

function buildUrl(path: string, params?: SearchParams): string {
  const url = new URL(path, getApiBaseUrl());
  applySearchParams(url, params);
  return url.toString();
}

async function fetchApi<T>(
  path: string,
  params?: SearchParams,
  init?: RequestInit,
): Promise<T> {
  const authHeaders = await getServerAuthHeaders();
  const response = await fetch(buildUrl(path, params), {
    ...init,
    headers: {
      Accept: "application/json",
      ...authHeaders,
      ...init?.headers,
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const message = await parseErrorMessage(response);
    if (isFirstLoginRequiredError(response.status, message)) {
      redirect(FIRST_LOGIN_PATH);
    }
    throw new ApiError(response.status, message);
  }

  return response.json() as Promise<T>;
}

/** Current authenticated user; never cached across requests so first_login stays fresh. */
export const getCurrentUser = cache(async (): Promise<UserPublic> => {
  const authHeaders = await getServerAuthHeaders();
  const response = await fetch(buildUrl("/auth/me"), {
    headers: {
      Accept: "application/json",
      ...authHeaders,
    },
    cache: "no-store",
  });

  if (!response.ok) {
    const message = await parseErrorMessage(response);
    throw new ApiError(response.status, message);
  }

  return response.json() as Promise<UserPublic>;
});

/** Favorite league IDs for the current user; never cached across requests. */
export async function getFavoriteLeagueIds(): Promise<FavoriteLeagueIdsResponse> {
  return fetchApi<FavoriteLeagueIdsResponse>("/users/me/favorite-leagues");
}

export async function getLeagues(options?: {
  active?: boolean;
  sportId?: number;
}): Promise<LeaguesListResponse> {
  return fetchApi<LeaguesListResponse>("/leagues", {
    active: options?.active ?? true,
    sport_id: options?.sportId,
  });
}

export async function getLeagueDetails(
  leagueId: number,
): Promise<LeagueDetails> {
  return fetchApi<LeagueDetails>(`/leagues/${leagueId}`);
}

export async function resolveLeagueId(
  leagueIdOrSlug: string,
): Promise<number | null> {
  const normalizedSlug = decodeRouteParam(leagueIdOrSlug);
  const numericId = Number(normalizedSlug);
  if (
    Number.isInteger(numericId) &&
    numericId > 0 &&
    String(numericId) === normalizedSlug
  ) {
    return numericId;
  }

  const { leagues } = await getLeagues({ active: undefined });
  const match = leagues.find((league) => league.slug === normalizedSlug);
  return match?.id ?? null;
}

export async function getLeagueMatches(
  leagueId: number,
  seasonId: number,
  round?: number,
  tournament?: LeagueTournamentKey,
): Promise<LeagueMatchesListResponse> {
  return fetchApi<LeagueMatchesListResponse>(`/leagues/${leagueId}/matches`, {
    season_id: seasonId,
    round,
    tournament,
  });
}

export async function getLeagueRounds(
  leagueId: number,
  seasonId: number,
  tournament?: LeagueTournamentKey,
): Promise<LeagueRoundsListResponse> {
  return fetchApi<LeagueRoundsListResponse>(
    `/leagues/${leagueId}/rounds/${seasonId}`,
    { tournament },
  );
}

export async function getLeagueTournaments(
  leagueId: number,
  seasonId: number,
): Promise<LeagueTournamentsResponse> {
  return fetchApi<LeagueTournamentsResponse>(
    `/leagues/${leagueId}/tournaments`,
    { season_id: seasonId },
  );
}

export async function getLeagueBracket(
  leagueId: number,
  seasonId: number,
  tournament?: LeagueTournamentKey,
): Promise<LeagueBracketResponse> {
  return fetchApi<LeagueBracketResponse>(`/leagues/${leagueId}/bracket`, {
    season_id: seasonId,
    tournament,
  });
}

export async function getLeagueCharacteristics(
  leagueId: number,
  seasonId: number,
  tournament?: LeagueTournamentKey,
): Promise<LeagueCharacteristics> {
  return fetchApi<LeagueCharacteristics>(
    `/leagues/${leagueId}/characteristics`,
    { season_id: seasonId, tournament },
  );
}

export async function getLeagueRatingProgress(
  leagueId: number,
  seasonId: number,
  metric: RatingMetric = "elo",
): Promise<RatingProgressResponse> {
  return fetchApi<RatingProgressResponse>(
    `/leagues/${leagueId}/rating-progress`,
    { season_id: seasonId, metric },
  );
}

export async function getLeagueStandings(
  leagueId: number,
  seasonId: number,
  scope: StandingScope = "overall",
  tournament?: LeagueTournamentKey,
): Promise<LeagueStandingsResponse> {
  return fetchApi<LeagueStandingsResponse>(
    `/leagues/${leagueId}/standings`,
    {
      season_id: seasonId,
      scope,
      tournament,
    },
  );
}

export async function getSportLeagueMatches(
  leagueId: number,
  seasonId: number,
  options?: {
    phase?: number;
    dateFrom?: string;
    dateTo?: string;
  },
): Promise<SportMatchesListResponse> {
  return fetchApi<SportMatchesListResponse>(
    `/leagues/${leagueId}/sport/matches`,
    {
      season_id: seasonId,
      phase: options?.phase,
      date_from: options?.dateFrom,
      date_to: options?.dateTo,
    },
  );
}

export async function getSportLeagueTeams(
  leagueId: number,
  seasonId: number,
): Promise<SportTeamsListResponse> {
  return fetchApi<SportTeamsListResponse>(`/leagues/${leagueId}/sport/teams`, {
    season_id: seasonId,
  });
}

export async function getSportLeagueStandings(
  leagueId: number,
  seasonId: number,
  scope: SportStandingScope = "overall",
): Promise<SportStandingsResponse> {
  return fetchApi<SportStandingsResponse>(
    `/leagues/${leagueId}/sport/standings`,
    {
      season_id: seasonId,
      scope,
    },
  );
}

export async function getSportTeamHistory(
  leagueId: number,
  teamId: number,
  seasonId: number,
  options?: {
    phase?: number;
    lookback?: number;
  },
): Promise<SportTeamHistoryResponse> {
  return fetchApi<SportTeamHistoryResponse>(
    `/leagues/${leagueId}/sport/teams/${teamId}/history`,
    {
      season_id: seasonId,
      phase: options?.phase,
      lookback: options?.lookback,
    },
  );
}

export async function getSportLeagueStats(
  leagueId: number,
  seasonId: number,
  category: string,
  phase?: number,
): Promise<SportLeagueStatsResponse> {
  return fetchApi<SportLeagueStatsResponse>(
    `/leagues/${leagueId}/sport/stats/${category}`,
    {
      season_id: seasonId,
      phase,
    },
  );
}

export async function getTeamProfile(
  teamId: number,
  options: {
    seasonId: number;
    leagueId?: number;
    limit?: number;
    opponentId?: number;
    matchPeriod?: FootballMatchPeriod;
  },
): Promise<TeamProfile> {
  return fetchApi<TeamProfile>(`/teams/${teamId}/profile`, {
    season_id: options.seasonId,
    league_id: options.leagueId,
    limit: options.limit,
    opponent_id: options.opponentId,
    match_period:
      options.matchPeriod && options.matchPeriod !== "full"
        ? options.matchPeriod
        : undefined,
  });
}

/** Current NHL roster from GET /teams/{id}/roster. */
export async function getHockeyTeamRoster(
  teamId: number,
  seasonId: number,
): Promise<HockeyTeamRoster> {
  return fetchApi<HockeyTeamRoster>(`/teams/${teamId}/roster`, {
    season_id: seasonId,
  });
}

export async function getFootballTeams(): Promise<TeamsListResponse> {
  const pageSize = 500;
  const firstPage = await fetchApi<TeamsListResponse>("/teams/search", {
    sport_id: FOOTBALL_SPORT_ID,
    page: 1,
    page_size: pageSize,
  });
  const pageCount = Math.ceil(firstPage.total_count / pageSize);
  if (pageCount <= 1) {
    return firstPage;
  }

  const remainingPages = await Promise.all(
    Array.from({ length: pageCount - 1 }, (_, index) =>
      fetchApi<TeamsListResponse>("/teams/search", {
        sport_id: FOOTBALL_SPORT_ID,
        page: index + 2,
        page_size: pageSize,
      }),
    ),
  );
  return {
    ...firstPage,
    teams: [
      ...firstPage.teams,
      ...remainingPages.flatMap((page) => page.teams),
    ],
  };
}

export async function previewPrediction(
  request: PredictionPreviewRequest,
): Promise<PredictionPreviewResponse> {
  return fetchApi<PredictionPreviewResponse>(
    "/predictions/preview",
    undefined,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
      cache: "no-store",
    },
  );
}

export async function getMatchDetails(
  matchId: number,
  modelIds?: number[],
  matchPeriod?: FootballMatchPeriod,
): Promise<MatchDetails> {
  const modelIdsParam =
    modelIds && modelIds.length > 0 ? modelIds.join(",") : undefined;
  const payload = await fetchApi<MatchDetails>(`/matches/${matchId}/details`, {
    model_ids: modelIdsParam,
    match_period:
      matchPeriod && matchPeriod !== "full" ? matchPeriod : undefined,
  });
  return normalizeMatchDetails(payload);
}

/** Daily matches from all active leagues for a calendar date (YYYY-MM-DD). */
export async function getDailyMatches(
  matchDate: string,
): Promise<DailyMatchesResponse> {
  return fetchApi<DailyMatchesResponse>("/matches/daily", {
    match_date: matchDate,
  });
}

/** Upcoming NHL skater rankings. Omit limit for the full boards. */
export async function getHockeyPlayerEventRankings(
  limit?: number,
): Promise<HockeyPlayerEventRankingsResponse> {
  return fetchApi<HockeyPlayerEventRankingsResponse>(
    "/predictions/hockey/player-events",
    { limit },
  );
}

export async function getBetRecommendations(options?: {
  leagueIds?: number[];
  seasonId?: number;
  eventIds?: number[];
  modelIds?: number[];
  bookmakerIds?: number[];
  matchDate?: string;
  dateFrom?: string;
  dateTo?: string;
  fromNow?: boolean;
  minOdds?: number;
  positiveEvOnly?: boolean;
  applyTax?: boolean;
  settlementStatus?: SettlementStatus;
  sortBy?: BetSortBy;
  sortOrder?: BetSortOrder;
  page?: number;
  pageSize?: number;
  historyWindow?: number;
}): Promise<BetRecommendationsResponse> {
  return fetchApi<BetRecommendationsResponse>("/bets/recommendations", {
    league_ids:
      options?.leagueIds && options.leagueIds.length > 0
        ? options.leagueIds.join(",")
        : undefined,
    season_id: options?.seasonId,
    event_ids:
      options?.eventIds && options.eventIds.length > 0
        ? options.eventIds.join(",")
        : undefined,
    model_ids:
      options?.modelIds && options.modelIds.length > 0
        ? options.modelIds.join(",")
        : undefined,
    bookmaker_ids:
      options?.bookmakerIds && options.bookmakerIds.length > 0
        ? options.bookmakerIds.join(",")
        : undefined,
    match_date: options?.matchDate,
    date_from: options?.dateFrom,
    date_to: options?.dateTo,
    from_now: options?.fromNow,
    min_odds: options?.minOdds,
    positive_ev_only: options?.positiveEvOnly,
    apply_tax: options?.applyTax,
    settlement_status: options?.settlementStatus,
    sort_by: options?.sortBy,
    sort_order: options?.sortOrder,
    page: options?.page,
    page_size: options?.pageSize,
    history_window: options?.historyWindow,
  });
}

/** Hockey player-prop recommendations for the bookmaking corner. */
export async function getPlayerBetRecommendations(options?: {
  leagueIds?: number[];
  eventIds?: number[];
  modelIds?: number[];
  matchDate?: string;
  dateFrom?: string;
  dateTo?: string;
  fromNow?: boolean;
  minOdds?: number;
  positiveEvOnly?: boolean;
  applyTax?: boolean;
  settlementStatus?: SettlementStatus;
  sortBy?: BetSortBy;
  sortOrder?: BetSortOrder;
  historyWindow?: 5 | 10;
  page?: number;
  pageSize?: number;
}): Promise<PlayerPropRecommendationsResponse> {
  return fetchApi<PlayerPropRecommendationsResponse>(
    "/bets/player-recommendations",
    {
      league_ids:
        options?.leagueIds && options.leagueIds.length > 0
          ? options.leagueIds.join(",")
          : undefined,
      event_ids:
        options?.eventIds && options.eventIds.length > 0
          ? options.eventIds.join(",")
          : undefined,
      model_ids:
        options?.modelIds && options.modelIds.length > 0
          ? options.modelIds.join(",")
          : undefined,
      match_date: options?.matchDate,
      date_from: options?.dateFrom,
      date_to: options?.dateTo,
      from_now: options?.fromNow,
      min_odds: options?.minOdds,
      positive_ev_only: options?.positiveEvOnly,
      apply_tax: options?.applyTax,
      settlement_status: options?.settlementStatus,
      sort_by: options?.sortBy,
      sort_order: options?.sortOrder,
      history_window: options?.historyWindow,
      page: options?.page,
      page_size: options?.pageSize,
    },
  );
}

export async function getModelAnalytics(options?: {
  statType?: AnalyticsStatType;
  sportId?: number;
  modelIds?: number[];
  modelResultIds?: number[];
  modelOuIds?: number[];
  modelBttsIds?: number[];
  leagueIds?: number[];
  seasonId?: number;
  dateFrom?: string;
  dateTo?: string;
  roundFrom?: number;
  roundTo?: number;
  teamId?: number;
  settledOnly?: boolean;
  positiveEvOnly?: boolean;
  applyTax?: boolean;
  groupBy?: AnalyticsGroupBy;
  aggregationMetric?: AnalyticsAggregationMetric;
}): Promise<ModelAnalyticsResponse> {
  return fetchApi<ModelAnalyticsResponse>("/analytics/models", {
    stat_type: options?.statType,
    sport_id: options?.sportId,
    model_ids:
      options?.modelIds && options.modelIds.length > 0
        ? options.modelIds.join(",")
        : undefined,
    model_result_ids:
      options?.modelResultIds && options.modelResultIds.length > 0
        ? options.modelResultIds.join(",")
        : undefined,
    model_ou_ids:
      options?.modelOuIds && options.modelOuIds.length > 0
        ? options.modelOuIds.join(",")
        : undefined,
    model_btts_ids:
      options?.modelBttsIds && options.modelBttsIds.length > 0
        ? options.modelBttsIds.join(",")
        : undefined,
    league_ids:
      options?.leagueIds && options.leagueIds.length > 0
        ? options.leagueIds.join(",")
        : undefined,
    season_id: options?.seasonId,
    date_from: options?.dateFrom,
    date_to: options?.dateTo,
    round_from: options?.roundFrom,
    round_to: options?.roundTo,
    team_id: options?.teamId,
    settled_only: options?.settledOnly,
    positive_ev_only: options?.positiveEvOnly,
    apply_tax: options?.applyTax,
    group_by: options?.groupBy,
    aggregation_metric: options?.aggregationMetric,
  });
}

export async function getLeagueComparisons(options?: {
  leagueIds?: number[];
  seasonId?: number;
}): Promise<LeagueComparisonsResponse> {
  return fetchApi<LeagueComparisonsResponse>(
    "/analytics/league-comparisons",
    {
      league_ids:
        options?.leagueIds && options.leagueIds.length > 0
          ? options.leagueIds.join(",")
          : undefined,
      season_id: options?.seasonId,
    },
  );
}

export async function getModels(): Promise<ModelListResponse> {
  return fetchApi<ModelListResponse>("/models/models");
}

export async function getModelDetails(
  modelId: number,
): Promise<ModelDetailsResponse> {
  return fetchApi<ModelDetailsResponse>(`/models/models/${modelId}/details`);
}

export type { ModelsByFamily };

export async function getModelsGroupedByFamily(
  sportId = FOOTBALL_SPORT_ID,
): Promise<ModelsByFamily> {
  return loadModelsGroupedByFamily(sportId, {
    getModels,
    getModelDetails,
  });
}

export async function getSeasonOptions(
  sportId?: number,
): Promise<FilterOption[]> {
  const { leagues } = await getLeagues({
    active: true,
    sportId,
  });
  const seasons = new Map<number, string>();

  await Promise.all(
    leagues.slice(0, 12).map(async (league) => {
      try {
        const details = await getLeagueDetails(league.id);
        for (const season of details.seasons) {
          seasons.set(season.season_id, season.years);
        }
      } catch {
        // pomijamy ligi bez dostępnych sezonów
      }
    }),
  );

  return Array.from(seasons.entries())
    .map(([id, label]) => ({ id, label }))
    .sort((left, right) => right.id - left.id);
}

export async function getEventFamilies(
  sportId?: number,
): Promise<EventFamilyListResponse> {
  return fetchApi<EventFamilyListResponse>("/models/event-families", {
    sport_id: sportId,
  });
}

export async function getFamilyEvents(
  familyId: number,
): Promise<EventFamilyEventsResponse> {
  return fetchApi<EventFamilyEventsResponse>(
    `/models/event-family-mappings/${familyId}`,
  );
}

export async function getAllEventOptions(
  sportId = FOOTBALL_SPORT_ID,
): Promise<EventFilterOption[]> {
  const families = await getEventFamilies(sportId);
  const eventsById = new Map<number, EventFilterOption>();

  const familyResults = await Promise.all(
    families.event_families.map(async (family) => {
      const response = await getFamilyEvents(family.id);
      return { familyName: family.name, mappings: response.family_events };
    }),
  );

  for (const { familyName, mappings } of familyResults) {
    for (const mapping of mappings) {
      if (!mapping.event_name) {
        continue;
      }
      const nextOption: EventFilterOption = {
        id: mapping.event_id,
        label: mapping.event_name,
        familyName: mapping.family_name ?? familyName,
      };
      eventsById.set(
        mapping.event_id,
        mergeEventFilterOption(eventsById.get(mapping.event_id), nextOption),
      );
    }
  }

  return Array.from(eventsById.values()).sort(compareBetEventOptions);
}

export async function getPlayerSports(): Promise<PlayerSportsListResponse> {
  return fetchApi<PlayerSportsListResponse>("/players/sports");
}

export async function getPlayerCountries(
  sportId: number,
): Promise<PlayerCountriesResponse> {
  return fetchApi<PlayerCountriesResponse>(
    `/players/${sportId}/filters/countries`,
  );
}

export async function getPlayerTeams(
  sportId: number,
  countryId?: number,
): Promise<PlayerTeamsResponse> {
  return fetchApi<PlayerTeamsResponse>(
    `/players/${sportId}/filters/teams`,
    { country_id: countryId },
  );
}

export async function getPlayerSeasons(
  sportId: number,
): Promise<PlayerSeasonsResponse> {
  return fetchApi<PlayerSeasonsResponse>(
    `/players/${sportId}/filters/seasons`,
  );
}

export async function getPlayers(options: {
  sportId: number;
  seasonId: number;
  teamId?: number;
  search?: string;
}): Promise<FootballPlayersListResponse> {
  return fetchApi<FootballPlayersListResponse>(
    `/players/${options.sportId}`,
    {
      season_id: options.seasonId,
      team_id: options.teamId,
      search: options.search,
    },
  );
}

export async function getPlayerMatchStats(
  sportId: number,
  playerId: number,
  options: { seasonId: number; limit?: number },
): Promise<PlayerMatchStatsResponse> {
  return fetchApi<PlayerMatchStatsResponse>(
    `/players/${sportId}/${playerId}/match-stats`,
    {
      season_id: options.seasonId,
      limit: options.limit ?? 50,
    },
  );
}

export async function getPlayerProfile(
  playerId: number,
  params: PlayerProfileQuery,
): Promise<PlayerProfileResponse> {
  return fetchApi<PlayerProfileResponse>(`/players/${playerId}/profile`, {
    season_id: params.seasonId,
    opponent_team_id: params.opponentTeamId,
    teammate_id: params.teammateId,
    match_limit: params.matchLimit,
  });
}

export async function getTyperDashboard(
  seasonId?: number,
): Promise<TyperDashboardResponse> {
  return fetchApi<TyperDashboardResponse>("/typer-lm/dashboard", {
    season_id: seasonId,
  });
}

export async function getTyperLeaderboard(
  seasonId?: number,
): Promise<TyperLeaderboardRow[]> {
  return fetchApi<TyperLeaderboardRow[]>("/typer-lm/leaderboard", {
    season_id: seasonId,
  });
}

export async function getTyperAdminCandidates(
  seasonId: number,
  roundNumber: number,
): Promise<TyperAdminCandidatesResponse> {
  return fetchApi<TyperAdminCandidatesResponse>("/typer-lm/admin/candidates", {
    season_id: seasonId,
    round_number: roundNumber,
  });
}

export async function getTyperLongTermDashboard(
  seasonId?: number,
): Promise<LongTermDashboardResponse> {
  return fetchApi<LongTermDashboardResponse>("/typer-lm/long-term", {
    season_id: seasonId,
  });
}

export async function getTyperLongTermAutoResult(
  marketId: number,
): Promise<LongTermAutoResultResponse> {
  return fetchApi<LongTermAutoResultResponse>(
    `/typer-lm/long-term/admin/markets/${marketId}/auto-result`,
  );
}

/** All user accounts for the admin panel; never includes password hashes. */
export async function getAdminUsers(): Promise<AdminUser[]> {
  return fetchApi<AdminUser[]>("/admin/users");
}

/** All leagues for the admin panel, including inactive rows. */
export async function getAdminLeagues(): Promise<AdminLeague[]> {
  return fetchApi<AdminLeague[]>("/admin/leagues");
}

/** Country dropdown rows for the admin league form. */
export async function getAdminCountries(): Promise<AdminCountry[]> {
  return fetchApi<AdminCountry[]>("/admin/countries");
}

/** Sport dropdown rows for the admin league form. */
export async function getAdminSports(): Promise<AdminSport[]> {
  return fetchApi<AdminSport[]>("/admin/sports");
}

/** Season dropdown rows for the admin league form. */
export async function getAdminSeasons(): Promise<AdminSeason[]> {
  return fetchApi<AdminSeason[]>("/admin/seasons");
}

function joinTipsterIdList(ids: number[] | undefined): string | undefined {
  if (!ids || ids.length === 0) {
    return undefined;
  }
  return ids.join(",");
}

/** Owner bankroll from GET /tipsters/me/bankroll. */
export async function getMyBankroll(options?: {
  applyTax?: boolean;
}): Promise<BankrollSettings> {
  return fetchApi<BankrollSettings>("/tipsters/me/bankroll", {
    apply_tax: options?.applyTax ? true : undefined,
  });
}

/** Owner coupon page from GET /tipsters/me/coupons. */
export async function getMyCoupons(
  options?: TipsterCouponsQuery,
): Promise<CouponPage> {
  return fetchApi<CouponPage>("/tipsters/me/coupons", {
    settled: options?.settled,
    page: options?.page,
    page_size: options?.pageSize,
    apply_tax: options?.applyTax ? true : undefined,
  });
}

/** Owner analytics from GET /tipsters/me/performance. */
export async function getMyPerformance(options?: {
  applyTax?: boolean;
}): Promise<PerformanceBreakdown> {
  return fetchApi<PerformanceBreakdown>("/tipsters/me/performance", {
    apply_tax: options?.applyTax ? true : undefined,
  });
}

/** Ranking page from GET /tipsters/leaderboard. */
export async function getTipsterLeaderboard(
  options?: TipsterLeaderboardQuery,
): Promise<LeaderboardResponse> {
  return fetchApi<LeaderboardResponse>("/tipsters/leaderboard", {
    is_system: options?.isSystem,
    league_ids: joinTipsterIdList(options?.leagueIds),
    tier: options?.tier,
    event_ids: joinTipsterIdList(options?.eventIds),
    event_family:
      options?.eventFamily === undefined
        ? undefined
        : String(options.eventFamily),
    date_from: options?.dateFrom,
    date_to: options?.dateTo,
    sort_by: options?.sortBy,
    sort_order: options?.sortOrder,
    page: options?.page,
    page_size: options?.pageSize,
    apply_tax: options?.applyTax ? true : undefined,
  });
}

/** Public tipster profile from GET /tipsters/profile/{username}. */
export async function getTipsterProfile(
  username: string,
  options?: TipsterProfileQuery,
): Promise<TipsterProfileResponse> {
  return fetchApi<TipsterProfileResponse>(
    `/tipsters/profile/${encodeURIComponent(username)}`,
    {
      page: options?.page,
      page_size: options?.pageSize,
      apply_tax: options?.applyTax ? true : undefined,
    },
  );
}

/** Picker catalog from GET /tipsters/catalog/matches. */
export async function getTipsterCatalog(
  options?: TipsterCatalogQuery,
): Promise<CatalogMatchesResponse> {
  return fetchApi<CatalogMatchesResponse>("/tipsters/catalog/matches", {
    date_from: options?.dateFrom,
    date_to: options?.dateTo,
    league_ids: joinTipsterIdList(options?.leagueIds),
  });
}
