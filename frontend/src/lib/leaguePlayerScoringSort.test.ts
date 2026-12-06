import { describe, expect, it } from "vitest";

import {
  leaguePlayerScoringRank,
  shouldFetchLeaguePlayerScoring,
  sortLeaguePlayerScoring,
} from "@/lib/leaguePlayerScoringSort";
import type { LeaguePlayerScoringRow } from "@/types/api";

function row(
  playerId: number,
  playerName: string,
  goals: number,
  assists: number,
): LeaguePlayerScoringRow {
  return {
    player_id: playerId,
    player_name: playerName,
    team_id: 1,
    team_name: "Klub",
    goals,
    assists,
    points: goals + assists,
  };
}

describe("shouldFetchLeaguePlayerScoring", () => {
  it("is true only for an open expander that has not loaded", () => {
    expect(shouldFetchLeaguePlayerScoring(true, "idle")).toBe(true);
    expect(shouldFetchLeaguePlayerScoring(false, "idle")).toBe(false);
    expect(shouldFetchLeaguePlayerScoring(true, "loading")).toBe(false);
    expect(shouldFetchLeaguePlayerScoring(true, "success")).toBe(false);
    expect(shouldFetchLeaguePlayerScoring(true, "error")).toBe(false);
  });
});

describe("sortLeaguePlayerScoring", () => {
  const source = [
    row(4, "Backi", 5, 1),
    row(2, "Zbigniew", 5, 1),
    row(1, "Ącki", 5, 1),
    row(3, "Łukasz", 5, 1),
  ];

  it("sorts scorers by goals, then assists, then Polish name", () => {
    const sorted = sortLeaguePlayerScoring(source, "goals");
    expect(sorted.map((item) => item.player_name)).toEqual([
      "Ącki",
      "Backi",
      "Łukasz",
      "Zbigniew",
    ]);
    expect(source.map((item) => item.player_id)).toEqual([4, 2, 1, 3]);
  });

  it("sorts assistants by assists before goals", () => {
    const rows = [row(1, "Strzelec", 9, 0), row(2, "Asystent", 1, 4)];
    const sorted = sortLeaguePlayerScoring(rows, "assists");
    expect(sorted.map((item) => item.player_name)).toEqual([
      "Asystent",
      "Strzelec",
    ]);
  });

  it("sorts Canadian points, then goals", () => {
    const tied = [row(2, "Bora", 1, 3), row(1, "Ala", 3, 1)];
    const sorted = sortLeaguePlayerScoring(tied, "points");
    expect(sorted.map((item) => item.player_name)).toEqual(["Ala", "Bora"]);
  });
});

describe("leaguePlayerScoringRank", () => {
  it("starts places at 1", () => {
    expect(leaguePlayerScoringRank(0)).toBe(1);
  });
});
