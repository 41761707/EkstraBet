import { describe, expect, it } from "vitest";

import {
  teamSeasonChartsEmptyCopy,
  teamSeasonChartsPeriodCaption,
} from "@/components/teams/teamSeasonChartsPeriod";

describe("teamSeasonChartsEmptyCopy", () => {
  it("keeps the full-match empty copy", () => {
    expect(teamSeasonChartsEmptyCopy("full")).toEqual({
      title: "Brak meczów do wykresów",
      message: "Nie znaleziono rozegranych meczów w wybranym sezonie.",
    });
  });

  it("uses a dedicated empty copy for extra time", () => {
    expect(teamSeasonChartsEmptyCopy("extra_time")).toEqual({
      title: "Brak dogrywek",
      message: "Nie znaleziono meczów z dogrywką w wybranym sezonie.",
    });
  });

  it("names the half when that period has no sample", () => {
    expect(teamSeasonChartsEmptyCopy("first_half").title).toBe(
      "Brak statystyk 1. połowy",
    );
    expect(teamSeasonChartsEmptyCopy("second_half").title).toBe(
      "Brak statystyk 2. połowy",
    );
  });
});

describe("teamSeasonChartsPeriodCaption", () => {
  it("shows the active period name", () => {
    expect(teamSeasonChartsPeriodCaption("full")).toBe(
      "Okres analizy: Cały mecz",
    );
    expect(teamSeasonChartsPeriodCaption("first_half")).toBe(
      "Okres analizy: 1. połowa",
    );
    expect(teamSeasonChartsPeriodCaption("extra_time")).toBe(
      "Okres analizy: Dogrywka",
    );
  });
});
