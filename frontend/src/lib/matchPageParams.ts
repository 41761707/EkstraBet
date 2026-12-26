import { parseFootballMatchPeriod } from "@/lib/teamProfileParams";
import type { FootballMatchPeriod } from "@/types/api";

export { parseFootballMatchPeriod };

export interface MatchPageQuery {
  modelIds?: string;
  matchPeriod?: FootballMatchPeriod;
}

/** Query string for `/matches/{matchId}`. Default full period is omitted. */
export function buildMatchPageQuery(params: MatchPageQuery): string {
  const search = new URLSearchParams();
  if (params.modelIds) {
    search.set("model_ids", params.modelIds);
  }
  if (params.matchPeriod && params.matchPeriod !== "full") {
    search.set("match_period", params.matchPeriod);
  }
  return search.toString();
}

export function buildMatchPageHref(
  matchId: number,
  params: MatchPageQuery = {},
): string {
  const query = buildMatchPageQuery(params);
  if (!query) {
    return `/matches/${matchId}`;
  }
  return `/matches/${matchId}?${query}`;
}
