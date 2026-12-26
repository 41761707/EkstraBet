import { describe, expect, it } from "vitest";

import {
  footballMatchPeriodOptions,
  hasFootballHalfPeriodStats,
  resolveFootballMatchPeriod,
  statsForFootballMatchPeriod,
} from "@/components/matches/footballMatchPeriodStats";
import type {
  FootballMatchStatsByPeriod,
  MatchBasicStats,
} from "@/types/api";

function sampleStats(
  overrides: Partial<MatchBasicStats> = {},
): MatchBasicStats {
  return {
    home_goals: 1,
    away_goals: 0,
    home_xg: 0.8,
    away_xg: 0.4,
    home_possession: 55,
    away_possession: 45,
    home_shots: 10,
    away_shots: 6,
    home_shots_on_goal: 4,
    away_shots_on_goal: 2,
    home_free_kicks: 8,
    away_free_kicks: 7,
    home_corners: 3,
    away_corners: 2,
    home_offsides: 1,
    away_offsides: 0,
    home_fouls: 9,
    away_fouls: 11,
    home_yellow_cards: 1,
    away_yellow_cards: 2,
    home_red_cards: 0,
    away_red_cards: 0,
    ...overrides,
  };
}

function samplePeriods(
  overrides: Partial<FootballMatchStatsByPeriod> = {},
): FootballMatchStatsByPeriod {
  return {
    full: sampleStats({ home_goals: 2, away_goals: 1 }),
    first_half: sampleStats({ home_goals: 1, away_goals: 0 }),
    second_half: sampleStats({ home_goals: 1, away_goals: 1 }),
    extra_time: null,
    ...overrides,
  };
}

describe("hasFootballHalfPeriodStats", () => {
  it("is false when period map is missing or halves are empty", () => {
    expect(hasFootballHalfPeriodStats(null)).toBe(false);
    expect(
      hasFootballHalfPeriodStats(
        samplePeriods({
          first_half: null,
          second_half: null,
          extra_time: null,
        }),
      ),
    ).toBe(false);
  });

  it("is true when any half or extra time is present", () => {
    expect(hasFootballHalfPeriodStats(samplePeriods())).toBe(true);
    expect(
      hasFootballHalfPeriodStats(
        samplePeriods({
          first_half: null,
          second_half: null,
          extra_time: sampleStats({ home_goals: 0, away_goals: 0 }),
        }),
      ),
    ).toBe(true);
  });
});

describe("footballMatchPeriodOptions", () => {
  it("returns no pills for an old match without half records", () => {
    expect(footballMatchPeriodOptions(null, sampleStats())).toEqual([]);
    expect(
      footballMatchPeriodOptions(
        samplePeriods({
          first_half: null,
          second_half: null,
          extra_time: null,
        }),
        sampleStats(),
      ),
    ).toEqual([]);
  });

  it("lists full, first half and second half without extra time", () => {
    const options = footballMatchPeriodOptions(samplePeriods(), sampleStats());
    expect(options.map((option) => option.id)).toEqual([
      "full",
      "first_half",
      "second_half",
    ]);
    expect(options.every((option) => option.isAvailable)).toBe(true);
  });

  it("adds extra time only when that period exists", () => {
    const options = footballMatchPeriodOptions(
      samplePeriods({
        extra_time: sampleStats({ home_goals: 0, away_goals: 1 }),
      }),
      sampleStats(),
    );
    expect(options.map((option) => option.id)).toEqual([
      "full",
      "first_half",
      "second_half",
      "extra_time",
    ]);
  });

  it("keeps a missing half visible and unavailable", () => {
    const options = footballMatchPeriodOptions(
      samplePeriods({ second_half: null }),
      sampleStats(),
    );
    expect(options).toEqual([
      { id: "full", label: "Cały mecz", isAvailable: true },
      { id: "first_half", label: "1. połowa", isAvailable: true },
      { id: "second_half", label: "2. połowa", isAvailable: false },
    ]);
  });
});

describe("statsForFootballMatchPeriod", () => {
  it("returns full-match stats by default and period stats after a switch", () => {
    const periods = samplePeriods();
    const fallback = sampleStats({ home_goals: 9, away_goals: 9 });

    expect(
      statsForFootballMatchPeriod(periods, fallback, "full")?.home_goals,
    ).toBe(2);
    expect(
      statsForFootballMatchPeriod(periods, fallback, "first_half")?.home_goals,
    ).toBe(1);
    expect(
      statsForFootballMatchPeriod(periods, fallback, "second_half")?.away_goals,
    ).toBe(1);
  });

  it("returns extra-time stats without using full-match numbers", () => {
    const extraTime = sampleStats({ home_goals: 0, away_goals: 1 });
    const periods = samplePeriods({ extra_time: extraTime });

    expect(
      statsForFootballMatchPeriod(periods, sampleStats(), "extra_time"),
    ).toEqual(extraTime);
  });

  it("falls back to match.stats when the period map is missing", () => {
    const fallback = sampleStats({ home_corners: 7 });
    expect(statsForFootballMatchPeriod(null, fallback, "full")).toEqual(
      fallback,
    );
    expect(statsForFootballMatchPeriod(null, fallback, "first_half")).toBeNull();
  });
});

describe("resolveFootballMatchPeriod", () => {
  it("keeps an available period and falls back to full otherwise", () => {
    const periods = samplePeriods({ second_half: null });
    expect(
      resolveFootballMatchPeriod("first_half", periods, sampleStats()),
    ).toBe("first_half");
    expect(
      resolveFootballMatchPeriod("second_half", periods, sampleStats()),
    ).toBe("full");
    expect(resolveFootballMatchPeriod("extra_time", periods, sampleStats())).toBe(
      "full",
    );
  });
});
