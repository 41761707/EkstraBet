import { describe, expect, it } from "vitest";

import {
  filterBoxscoreByTeam,
  footballBoxscoreSortValue,
  isFootballGoalkeeper,
  positiveCountingClass,
  splitFootballBoxscore,
} from "@/components/matches/footballBoxscoreModel";
import {
  nextBoxscoreSort,
  sortBoxscoreRows,
} from "@/components/matches/hockeyBoxscoreSort";
import type { MatchPlayerStat } from "@/types/api";

function player(
  overrides: Partial<MatchPlayerStat> & Pick<MatchPlayerStat, "player_id">,
): MatchPlayerStat {
  return {
    player_name: "Player A.",
    team_id: 1,
    team_name: "Home FC",
    goals: 0,
    assists: 0,
    red_cards: 0,
    yellow_cards: 0,
    corners_won: 0,
    shots: 0,
    shots_on_target: 0,
    blocked_shots: 0,
    passes: 0,
    crosses: 0,
    tackles: 0,
    offsides: 0,
    fouls_conceded: 0,
    fouls_won: 0,
    saves: 0,
    ...overrides,
  };
}

describe("splitFootballBoxscore", () => {
  it("keeps a positive save total with goalkeepers and a scorer with the outfield", () => {
    const rows = [
      player({ player_id: 1, player_name: "Keeper A.", saves: 4, passes: 28 }),
      player({ player_id: 2, player_name: "Scorer B.", goals: 1, shots: 3, saves: 0 }),
      player({ player_id: 3, player_name: "Quiet C.", saves: 0 }),
      player({ player_id: 4, player_name: "Unknown D.", saves: null, passes: 12 }),
    ];

    const split = splitFootballBoxscore(rows);

    expect(split.goalkeepers.map((row) => row.player_id)).toEqual([1]);
    expect(split.outfield.map((row) => row.player_id)).toEqual([2, 4]);
    expect(isFootballGoalkeeper(rows[0])).toBe(true);
    expect(isFootballGoalkeeper(rows[2])).toBe(false);
  });

  it("filters either club without dropping the other group's rows first", () => {
    const rows = [
      player({ player_id: 1, team_id: 10, saves: 2 }),
      player({ player_id: 2, team_id: 20, goals: 1, shots: 2 }),
    ];

    const home = splitFootballBoxscore(filterBoxscoreByTeam(rows, "home", 10, 20));
    const away = splitFootballBoxscore(filterBoxscoreByTeam(rows, "away", 10, 20));

    expect(home.goalkeepers.map((row) => row.player_id)).toEqual([1]);
    expect(home.outfield).toEqual([]);
    expect(away.goalkeepers).toEqual([]);
    expect(away.outfield.map((row) => row.player_id)).toEqual([2]);
  });
});

describe("football boxscore sort", () => {
  it("orders goals from the highest value and leaves a missing total last", () => {
    const rows = [
      player({ player_id: 1, goals: null }),
      player({ player_id: 2, goals: 0 }),
      player({ player_id: 3, goals: 2 }),
    ];
    const sort = nextBoxscoreSort(null, "goals");

    expect(sort.direction).toBe("desc");
    expect(
      sortBoxscoreRows(rows, sort, footballBoxscoreSortValue).map((row) => row.player_id),
    ).toEqual([3, 2, 1]);
  });

  it("orders goalkeeper names from A to Z on the first click", () => {
    const rows = [
      player({ player_id: 2, player_name: "Łukasz L.", saves: 3 }),
      player({ player_id: 1, player_name: "Adam A.", saves: 1 }),
    ];
    const sort = nextBoxscoreSort(null, "player_name");

    expect(sort.direction).toBe("asc");
    expect(
      sortBoxscoreRows(rows, sort, footballBoxscoreSortValue).map((row) => row.player_name),
    ).toEqual(["Adam A.", "Łukasz L."]);
  });
});

describe("positiveCountingClass", () => {
  it("paints only a positive count", () => {
    expect(positiveCountingClass(2)).toContain("bg-success-bg");
    expect(positiveCountingClass(0)).toBeUndefined();
    expect(positiveCountingClass(null)).toBeUndefined();
  });
});
