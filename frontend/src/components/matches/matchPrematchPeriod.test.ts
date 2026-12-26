import { describe, expect, it } from "vitest";

import {
  matchPrematchChartTitle,
  matchPrematchEmptyCopy,
  showsFootballPrematchPeriodSelector,
  withMatchPrematchPeriodTitles,
} from "@/components/matches/matchPrematchPeriod";
import { TEAM_MATCH_STAT_CHARTS } from "@/components/teams/teamMatchStatsConfig";
import {
  BASKETBALL_SPORT_ID,
  FOOTBALL_SPORT_ID,
  HOCKEY_SPORT_ID,
} from "@/types/api";

describe("showsFootballPrematchPeriodSelector", () => {
  it("is true only for football", () => {
    expect(showsFootballPrematchPeriodSelector(FOOTBALL_SPORT_ID)).toBe(true);
    expect(showsFootballPrematchPeriodSelector(HOCKEY_SPORT_ID)).toBe(false);
    expect(showsFootballPrematchPeriodSelector(BASKETBALL_SPORT_ID)).toBe(
      false,
    );
    expect(showsFootballPrematchPeriodSelector(null)).toBe(false);
  });
});

describe("matchPrematchChartTitle", () => {
  it("keeps the original title for the full match", () => {
    expect(matchPrematchChartTitle("Bramki w meczach", "full")).toBe(
      "Bramki w meczach",
    );
  });

  it("marks first half, second half and extra time", () => {
    expect(matchPrematchChartTitle("Bramki w meczach", "first_half")).toBe(
      "Bramki w meczach — 1. połowa",
    );
    expect(matchPrematchChartTitle("BTTS w meczach", "second_half")).toBe(
      "BTTS w meczach — 2. połowa",
    );
    expect(matchPrematchChartTitle("Forma", "extra_time")).toBe(
      "Forma — Dogrywka",
    );
  });
});

describe("withMatchPrematchPeriodTitles", () => {
  it("leaves chart definition titles unchanged for the full match", () => {
    const definition = TEAM_MATCH_STAT_CHARTS[0];
    expect(withMatchPrematchPeriodTitles(definition, "full")).toBe(definition);
  });

  it("marks every chart title of a period definition", () => {
    const titled = withMatchPrematchPeriodTitles(
      TEAM_MATCH_STAT_CHARTS[0],
      "first_half",
    );
    expect(titled.expanderTitle).toBe("Kartki w meczach — 1. połowa");
    expect(titled.teamChartTitle).toBe("Kartki w meczach — 1. połowa");
    expect(titled.opponentChartTitle).toBe(
      "Kartki przeciwnika w meczach — 1. połowa",
    );
    expect(titled.totalChartTitle).toBe("Kartki łącznie w meczach — 1. połowa");
  });
});

describe("matchPrematchEmptyCopy", () => {
  it("keeps the full-match empty copy", () => {
    expect(matchPrematchEmptyCopy("Legia", "full")).toEqual({
      title: "Brak historii meczów",
      message:
        "Nie znaleziono rozegranych meczów przed datą spotkania dla Legia.",
    });
  });

  it("uses a dedicated empty copy when the period has no sample", () => {
    expect(matchPrematchEmptyCopy("Legia", "extra_time").title).toBe(
      "Brak dogrywek",
    );
    expect(matchPrematchEmptyCopy("Legia", "first_half").title).toBe(
      "Brak statystyk 1. połowy",
    );
    expect(matchPrematchEmptyCopy("Legia", "second_half").title).toBe(
      "Brak statystyk 2. połowy",
    );
  });
});
