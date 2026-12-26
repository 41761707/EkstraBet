import type { FootballMatchPeriod } from "@/types/api";

export const FOOTBALL_MATCH_PERIODS: FootballMatchPeriod[] = [
  "full",
  "first_half",
  "second_half",
  "extra_time",
];

export interface TeamPageQuery {
  seasonId: number;
  leagueId?: number;
  opponentId?: number;
  limit?: number;
  matchPeriod?: FootballMatchPeriod;
}

/** Unknown or empty query values fall back to the full match. */
export function parseFootballMatchPeriod(
  value: string | undefined,
): FootballMatchPeriod {
  switch (value) {
    case "full":
    case "first_half":
    case "second_half":
    case "extra_time":
      return value;
    default:
      return "full";
  }
}

/** Query string for `/teams/{teamId}`. Default full period is omitted. */
export function buildTeamQuery(params: TeamPageQuery): string {
  const search = new URLSearchParams();
  search.set("season_id", String(params.seasonId));
  if (params.leagueId) {
    search.set("league_id", String(params.leagueId));
  }
  if (params.opponentId) {
    search.set("opponent_id", String(params.opponentId));
  }
  if (params.limit) {
    search.set("limit", String(params.limit));
  }
  if (params.matchPeriod && params.matchPeriod !== "full") {
    search.set("match_period", params.matchPeriod);
  }
  return search.toString();
}

export function buildTeamPageHref(
  teamId: number,
  params: TeamPageQuery,
): string {
  return `/teams/${teamId}?${buildTeamQuery(params)}`;
}
