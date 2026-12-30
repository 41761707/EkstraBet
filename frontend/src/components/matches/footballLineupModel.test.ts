import { describe, expect, it } from "vitest";

import {
  FORMATION_SLOTS,
  pitchMarkersForTeam,
} from "@/components/matches/footballLineupModel";
import type { FootballLineupPlayer, FootballTeamLineup } from "@/types/api";

const LISTED_FORMATIONS = [
  "4-4-2",
  "4-3-3",
  "4-2-3-1",
  "3-5-2",
  "3-4-3",
  "5-3-2",
  "5-4-1",
] as const;

function player(
  overrides: Partial<FootballLineupPlayer> &
    Pick<FootballLineupPlayer, "player_name">,
): FootballLineupPlayer {
  return {
    player_id: 1,
    flash_id: "flash-1",
    shirt_number: 1,
    is_starter: true,
    line_index: 0,
    slot_index: 0,
    came_on: false,
    minute_on: null,
    minute_off: null,
    replaced_player_id: null,
    replaced_flash_id: null,
    position: null,
    minutes_played: null,
    ...overrides,
  };
}

function startersForFormation(formation: string): FootballLineupPlayer[] {
  const slots = FORMATION_SLOTS[formation];
  return slots.map((slot, index) =>
    player({
      player_id: index + 1,
      player_name: `P${index + 1}`,
      shirt_number: index + 1,
      line_index: slot.line,
      slot_index: slots
        .filter((item) => item.line === slot.line)
        .findIndex((item) => item.slot_id === slot.slot_id),
    }),
  );
}

function team(
  formation: string | null,
  starters: FootballLineupPlayer[],
  bench: FootballLineupPlayer[] = [],
): FootballTeamLineup {
  return {
    team_id: 9,
    team_name: "Piast Gliwice",
    formation,
    starters,
    bench,
  };
}

describe("FORMATION_SLOTS", () => {
  it("gives every listed formation 11 slots and one goalkeeper", () => {
    expect(Object.keys(FORMATION_SLOTS).sort()).toEqual(
      [...LISTED_FORMATIONS].sort(),
    );
    for (const formation of LISTED_FORMATIONS) {
      const slots = FORMATION_SLOTS[formation];
      expect(slots).toHaveLength(11);
      expect(slots.filter((slot) => slot.line === 0)).toHaveLength(1);
      expect(slots.filter((slot) => slot.slot_id === "gk")).toHaveLength(1);
    }
  });
});

describe("pitchMarkersForTeam", () => {
  it("places listed-formation starters on template slots from line and slot", () => {
    const starters = startersForFormation("4-4-2");
    const markers = pitchMarkersForTeam(team("4-4-2", starters));
    const slots = FORMATION_SLOTS["4-4-2"];

    expect(markers).toHaveLength(11);
    expect(markers.map((marker) => [marker.x, marker.y])).toEqual(
      slots.map((slot) => [slot.x, slot.y]),
    );
    expect(markers[0].number).toBe(1);
    expect(markers[0].y).toBe(slots[0].y);
  });

  it("places 4-2-3-1 rows on five template lines", () => {
    const markers = pitchMarkersForTeam(
      team("4-2-3-1", startersForFormation("4-2-3-1")),
    );
    const slots = FORMATION_SLOTS["4-2-3-1"];

    expect(markers.map((marker) => marker.y)).toEqual(slots.map((slot) => slot.y));
  });

  it("spreads an unlisted formation evenly from stored pitch rows", () => {
    const starters = [
      player({
        player_id: 1,
        player_name: "GK",
        shirt_number: 1,
        line_index: 0,
        slot_index: 0,
      }),
      player({
        player_id: 2,
        player_name: "D1",
        shirt_number: 2,
        line_index: 1,
        slot_index: 0,
      }),
      player({
        player_id: 3,
        player_name: "D2",
        shirt_number: 3,
        line_index: 1,
        slot_index: 1,
      }),
      player({
        player_id: 4,
        player_name: "D3",
        shirt_number: 4,
        line_index: 1,
        slot_index: 2,
      }),
      player({
        player_id: 5,
        player_name: "D4",
        shirt_number: 5,
        line_index: 1,
        slot_index: 3,
      }),
      player({
        player_id: 6,
        player_name: "M1",
        shirt_number: 6,
        line_index: 2,
        slot_index: 0,
      }),
    ];
    const markers = pitchMarkersForTeam(team("4-1-4-1", starters));
    const defense = markers.filter((marker) => marker.name.startsWith("D"));

    expect(markers).toHaveLength(6);
    expect(markers[0].x).toBe(34);
    expect(defense.map((marker) => marker.x)).toEqual([
      8,
      25.333333333333332,
      42.666666666666664,
      60,
    ]);
    expect(defense.every((marker) => marker.y === defense[0].y)).toBe(true);
    expect(markers[0].y).toBeGreaterThan(defense[0].y);
  });

  it("does not place bench players on the pitch", () => {
    const starters = startersForFormation("5-4-1");
    const bench = [
      player({
        player_id: 99,
        player_name: "Bench",
        shirt_number: 99,
        is_starter: false,
        line_index: null,
        slot_index: null,
        came_on: true,
        minute_on: 76,
      }),
    ];
    const markers = pitchMarkersForTeam(team("5-4-1", starters, bench));

    expect(markers).toHaveLength(11);
    expect(markers.map((marker) => marker.name)).not.toContain("Bench");
  });
});
