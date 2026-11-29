import { describe, expect, it } from "vitest";

import {
  bracketCardHeight,
  layoutBracket,
  type BracketCardBox,
  type BracketLayoutColumn,
  type BracketLayoutTie,
} from "@/lib/knockoutBracketLayout";

function tie(
  tieId: string,
  options: {
    matchCount?: number;
    isBye?: boolean;
    feeders?: string[];
    onPath?: boolean;
  } = {},
): BracketLayoutTie {
  return {
    tie_id: tieId,
    is_bye: options.isBye ?? false,
    on_champion_path: options.onPath ?? false,
    feeder_tie_ids: options.feeders ?? [],
    matches: Array.from({ length: options.matchCount ?? 1 }, () => ({})),
  };
}

function card(columns: readonly BracketLayoutColumn[], tieId: string): BracketCardBox {
  const found = layoutBracket(columns).cards.find((item) => item.tieId === tieId);
  if (!found) {
    throw new Error(`Missing card ${tieId}`);
  }
  return found;
}

describe("layoutBracket", () => {
  const semis: BracketLayoutColumn = {
    ties: [
      tie("semi-top", { onPath: true }),
      tie("semi-bottom"),
    ],
  };
  const finalColumn: BracketLayoutColumn = {
    ties: [
      tie("final", { feeders: ["semi-top", "semi-bottom"], onPath: true }),
    ],
  };

  it("places the final between two semifinals and accents the champion elbow", () => {
    const layout = layoutBracket([semis, finalColumn]);

    expect(card([semis, finalColumn], "semi-top")).toEqual({
      tieId: "semi-top",
      x: 0,
      y: 0,
      width: 220,
      height: 72,
    });
    expect(card([semis, finalColumn], "semi-bottom")).toEqual({
      tieId: "semi-bottom",
      x: 0,
      y: 88,
      width: 220,
      height: 72,
    });
    expect(card([semis, finalColumn], "final")).toEqual({
      tieId: "final",
      x: 268,
      y: 44,
      width: 220,
      height: 72,
    });

    expect(layout.paths).toEqual([
      {
        d: "M 220 36 H 244 V 80 H 268",
        onChampionPath: true,
      },
      {
        d: "M 220 124 H 244 V 80 H 268",
        onChampionPath: false,
      },
    ]);
  });

  it("keeps the final y when feeder ids are reversed", () => {
    const reversed: BracketLayoutColumn = {
      ties: [
        tie("final", { feeders: ["semi-bottom", "semi-top"], onPath: true }),
      ],
    };
    expect(card([semis, reversed], "final").y).toBe(44);
  });

  it("draws no connector for a placeholder without feeders", () => {
    const layout = layoutBracket([
      { ties: [tie("playoff"), tie("other")] },
      { ties: [tie("placeholder", { matchCount: 0 })] },
    ]);

    expect(layout.paths).toEqual([]);
    expect(layout.cards.find((item) => item.tieId === "placeholder")?.height).toBe(72);
  });

  it("stacks a tie without a feeder under cards already aligned", () => {
    const layout = layoutBracket([
      semis,
      {
        ties: [
          tie("orphan"),
          tie("final", { feeders: ["semi-top", "semi-bottom"], onPath: true }),
        ],
      },
    ]);

    expect(layout.cards.find((item) => item.tieId === "final")?.y).toBe(44);
    expect(layout.cards.find((item) => item.tieId === "orphan")).toEqual({
      tieId: "orphan",
      x: 268,
      y: 132,
      width: 220,
      height: 72,
    });
    expect(layout.paths).toHaveLength(2);
  });

  it("aligns one feeder even when the card starts above the column", () => {
    const layout = layoutBracket([
      { ties: [tie("bye", { isBye: true, matchCount: 2 })] },
      { ties: [tie("next", { matchCount: 2, feeders: ["bye"] })] },
    ]);

    expect(layout.cards[0]).toMatchObject({ tieId: "bye", y: 0, height: 72 });
    expect(layout.cards[1]).toMatchObject({ tieId: "next", x: 268, y: -16, height: 104 });
    expect(layout.paths).toEqual([
      { d: "M 220 36 H 244 V 36 H 268", onChampionPath: false },
    ]);
  });
});

describe("bracketCardHeight", () => {
  it("uses the short card, the two-match card, then the series formula", () => {
    expect(bracketCardHeight(0, false)).toBe(72);
    expect(bracketCardHeight(1, false)).toBe(72);
    expect(bracketCardHeight(2, true)).toBe(72);
    expect(bracketCardHeight(2, false)).toBe(104);
    expect(bracketCardHeight(3, false)).toBe(108);
    expect(bracketCardHeight(6, false)).toBe(168);
  });
});
