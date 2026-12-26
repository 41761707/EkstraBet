import { describe, expect, it } from "vitest";

import {
  buildMatchPageHref,
  buildMatchPageQuery,
  parseFootballMatchPeriod,
} from "@/lib/matchPageParams";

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

describe("buildMatchPageQuery", () => {
  it("keeps model_ids when the period changes", () => {
    expect(
      buildMatchPageQuery({
        modelIds: "4,9",
        matchPeriod: "first_half",
      }),
    ).toBe("model_ids=4%2C9&match_period=first_half");
  });

  it("serializes each analysis period and omits the default full match", () => {
    expect(buildMatchPageQuery({})).toBe("");
    expect(buildMatchPageQuery({ matchPeriod: "full" })).toBe("");
    expect(buildMatchPageQuery({ matchPeriod: "second_half" })).toBe(
      "match_period=second_half",
    );
    expect(buildMatchPageQuery({ matchPeriod: "extra_time" })).toBe(
      "match_period=extra_time",
    );
  });

  it("keeps model_ids together with extra time", () => {
    expect(
      buildMatchPageQuery({
        modelIds: "12",
        matchPeriod: "extra_time",
      }),
    ).toBe("model_ids=12&match_period=extra_time");
  });
});

describe("buildMatchPageHref", () => {
  it("builds a match URL that preserves model_ids and period", () => {
    expect(
      buildMatchPageHref(128877, {
        modelIds: "4,9",
        matchPeriod: "first_half",
      }),
    ).toBe("/matches/128877?model_ids=4%2C9&match_period=first_half");
  });

  it("omits the query string for the default full match", () => {
    expect(buildMatchPageHref(128877)).toBe("/matches/128877");
    expect(
      buildMatchPageHref(128877, { matchPeriod: "full" }),
    ).toBe("/matches/128877");
  });
});
