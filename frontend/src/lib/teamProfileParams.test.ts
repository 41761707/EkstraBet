import { describe, expect, it } from "vitest";

import {
  buildTeamPageHref,
  buildTeamQuery,
  parseFootballMatchPeriod,
} from "@/lib/teamProfileParams";

describe("parseFootballMatchPeriod", () => {
  it("reads each known period", () => {
    expect(parseFootballMatchPeriod("full")).toBe("full");
    expect(parseFootballMatchPeriod("first_half")).toBe("first_half");
    expect(parseFootballMatchPeriod("second_half")).toBe("second_half");
    expect(parseFootballMatchPeriod("extra_time")).toBe("extra_time");
  });

  it("falls back to full for a missing or unknown value", () => {
    expect(parseFootballMatchPeriod(undefined)).toBe("full");
    expect(parseFootballMatchPeriod("")).toBe("full");
    expect(parseFootballMatchPeriod("half_time")).toBe("full");
  });
});

describe("buildTeamQuery", () => {
  it("keeps season and league when the period changes", () => {
    expect(
      buildTeamQuery({
        seasonId: 12,
        leagueId: 3,
        matchPeriod: "first_half",
      }),
    ).toBe("season_id=12&league_id=3&match_period=first_half");
  });

  it("serializes each analysis period and omits the default full match", () => {
    expect(buildTeamQuery({ seasonId: 12, leagueId: 3 })).toBe(
      "season_id=12&league_id=3",
    );
    expect(
      buildTeamQuery({
        seasonId: 12,
        leagueId: 3,
        matchPeriod: "full",
      }),
    ).toBe("season_id=12&league_id=3");
    expect(
      buildTeamQuery({
        seasonId: 12,
        leagueId: 3,
        matchPeriod: "second_half",
      }),
    ).toBe("season_id=12&league_id=3&match_period=second_half");
    expect(
      buildTeamQuery({
        seasonId: 12,
        leagueId: 3,
        matchPeriod: "extra_time",
      }),
    ).toBe("season_id=12&league_id=3&match_period=extra_time");
  });

  it("keeps opponent and H2H limit together with the period", () => {
    expect(
      buildTeamQuery({
        seasonId: 12,
        leagueId: 3,
        opponentId: 44,
        limit: 5,
        matchPeriod: "first_half",
      }),
    ).toBe(
      "season_id=12&league_id=3&opponent_id=44&limit=5&match_period=first_half",
    );
  });
});

describe("buildTeamPageHref", () => {
  it("builds a team URL that preserves season, league and period", () => {
    expect(
      buildTeamPageHref(18, {
        seasonId: 12,
        leagueId: 3,
        matchPeriod: "extra_time",
      }),
    ).toBe("/teams/18?season_id=12&league_id=3&match_period=extra_time");
  });
});
