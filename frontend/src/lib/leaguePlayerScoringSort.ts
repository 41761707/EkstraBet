import type { LeaguePlayerScoringRow } from "@/types/api";

export type LeaguePlayerScoringSort = "goals" | "assists" | "points";

export type LeaguePlayerScoringLoadStatus =
  | "idle"
  | "loading"
  | "success"
  | "error";

/** Fetch only the first time an open expander has nothing loaded yet. */
export function shouldFetchLeaguePlayerScoring(
  isOpen: boolean,
  status: LeaguePlayerScoringLoadStatus,
): boolean {
  return isOpen && status === "idle";
}

/** 1-based place after the active sort. Ties get the next number. */
export function leaguePlayerScoringRank(index: number): number {
  return index + 1;
}

/** Return a new array. The active pill chooses the first key. */
export function sortLeaguePlayerScoring(
  rows: readonly LeaguePlayerScoringRow[],
  sort: LeaguePlayerScoringSort,
): LeaguePlayerScoringRow[] {
  const copy = [...rows];
  copy.sort((left, right) => compareRows(left, right, sort));
  return copy;
}

function compareRows(
  left: LeaguePlayerScoringRow,
  right: LeaguePlayerScoringRow,
  sort: LeaguePlayerScoringSort,
): number {
  for (const key of sortKeys(sort)) {
    const difference = right[key] - left[key];
    if (difference !== 0) {
      return difference;
    }
  }
  const byName = left.player_name.localeCompare(right.player_name, "pl");
  if (byName !== 0) {
    return byName;
  }
  return left.player_id - right.player_id;
}

function sortKeys(
  sort: LeaguePlayerScoringSort,
): Array<"goals" | "assists" | "points"> {
  if (sort === "goals") {
    return ["goals", "assists"];
  }
  if (sort === "assists") {
    return ["assists", "goals"];
  }
  return ["points", "goals", "assists"];
}
