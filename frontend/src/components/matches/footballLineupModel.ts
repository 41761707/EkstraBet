import type { FootballLineupPlayer, FootballTeamLineup } from "@/types/api";

export interface FootballFormationSlot {
  slot_id: string;
  x: number;
  y: number;
  line: number;
}

export interface FootballPitchMarker {
  playerKey: string;
  name: string;
  number: number | null;
  x: number;
  y: number;
}

export interface FootballSubstitutionRow {
  playerKey: string;
  minute: number | null;
  playerOnName: string;
  playerOffName: string | null;
}

export const PITCH_WIDTH = 68;
export const PITCH_HEIGHT = 100;
export const GOAL_BOX_WIDTH = 18;

const PITCH_CENTER_X = 34;
const PITCH_LEFT_X = 8;
const PITCH_RIGHT_X = 60;
// podpis wisi 4,6 pod kółkiem; przy 88 wchodził w pole bramkowe od ~93
const GOALKEEPER_Y = 84;
const ATTACK_Y = 16;
const DOUBLE_PIVOT_LEFT_X = 22;
const DOUBLE_PIVOT_RIGHT_X = 46;
// dwójka napastników na szerokości pola bramkowego, nie przy liniach bocznych
const GOAL_BOX_LEFT_X = (PITCH_WIDTH - GOAL_BOX_WIDTH) / 2;
const GOAL_BOX_RIGHT_X = GOAL_BOX_LEFT_X + GOAL_BOX_WIDTH;
const GOALKEEPER_LINE = 0;

function evenX(
  count: number,
  index: number,
  left = PITCH_LEFT_X,
  right = PITCH_RIGHT_X,
): number {
  if (count <= 1) {
    return PITCH_CENTER_X;
  }
  return left + ((right - left) * index) / (count - 1);
}

function rowSlots(
  line: number,
  y: number,
  count: number,
  prefix: string,
  left?: number,
  right?: number,
): FootballFormationSlot[] {
  return Array.from({ length: count }, (_, index) => ({
    slot_id: `${prefix}${index}`,
    x: evenX(count, index, left, right),
    y,
    line,
  }));
}

function goalkeeperSlot(): FootballFormationSlot {
  return {
    slot_id: "gk",
    x: PITCH_CENTER_X,
    y: GOALKEEPER_Y,
    line: GOALKEEPER_LINE,
  };
}

/** Closed formation list from the lineup-aware plan, 11 slots each. */
export const FORMATION_SLOTS: Readonly<
  Record<string, readonly FootballFormationSlot[]>
> = {
  "4-4-2": [
    goalkeeperSlot(),
    ...rowSlots(1, 70, 4, "d"),
    ...rowSlots(2, 48, 4, "m"),
    ...rowSlots(3, 22, 2, "f", GOAL_BOX_LEFT_X, GOAL_BOX_RIGHT_X),
  ],
  "4-3-3": [
    goalkeeperSlot(),
    ...rowSlots(1, 70, 4, "d"),
    ...rowSlots(2, 48, 3, "m"),
    ...rowSlots(3, 22, 3, "f"),
  ],
  "4-2-3-1": [
    goalkeeperSlot(),
    ...rowSlots(1, 72, 4, "d"),
    ...rowSlots(2, 56, 2, "dm", DOUBLE_PIVOT_LEFT_X, DOUBLE_PIVOT_RIGHT_X),
    ...rowSlots(3, 36, 3, "am"),
    ...rowSlots(4, 16, 1, "st"),
  ],
  "3-5-2": [
    goalkeeperSlot(),
    ...rowSlots(1, 70, 3, "d"),
    ...rowSlots(2, 46, 5, "m"),
    ...rowSlots(3, 22, 2, "f", GOAL_BOX_LEFT_X, GOAL_BOX_RIGHT_X),
  ],
  "3-4-3": [
    goalkeeperSlot(),
    ...rowSlots(1, 70, 3, "d"),
    ...rowSlots(2, 48, 4, "m"),
    ...rowSlots(3, 22, 3, "f"),
  ],
  "5-3-2": [
    goalkeeperSlot(),
    ...rowSlots(1, 70, 5, "d"),
    ...rowSlots(2, 46, 3, "m"),
    ...rowSlots(3, 22, 2, "f", GOAL_BOX_LEFT_X, GOAL_BOX_RIGHT_X),
  ],
  "5-4-1": [
    goalkeeperSlot(),
    ...rowSlots(1, 70, 5, "d"),
    ...rowSlots(2, 46, 4, "m"),
    ...rowSlots(3, 22, 1, "f"),
  ],
};

export function footballPlayerKey(player: FootballLineupPlayer): string {
  if (player.player_id !== null) {
    return `id-${player.player_id}`;
  }
  return `name-${player.player_name}-${player.shirt_number ?? "x"}`;
}

const PITCH_NAME_MAX_LENGTH = 12;

/** Short label for a crowded pitch row; full name stays on the bench. */
export function pitchDisplayName(name: string): string {
  const parts = name.trim().split(/\s+/).filter((part) => part.length > 0);
  if (parts.length === 0) {
    return name;
  }
  const last = parts[parts.length - 1];
  const core =
    last.endsWith(".") && parts.length >= 2 ? parts[parts.length - 2] : last;
  if (core.length <= PITCH_NAME_MAX_LENGTH) {
    return core;
  }
  return `${core.slice(0, PITCH_NAME_MAX_LENGTH - 1)}…`;
}

function toMarker(
  player: FootballLineupPlayer,
  x: number,
  y: number,
): FootballPitchMarker {
  return {
    playerKey: footballPlayerKey(player),
    name: pitchDisplayName(player.player_name),
    number: player.shirt_number,
    x,
    y,
  };
}

function startersByLine(
  starters: FootballLineupPlayer[],
): Map<number, FootballLineupPlayer[]> | null {
  const grouped = new Map<number, FootballLineupPlayer[]>();
  for (const player of starters) {
    if (player.line_index === null || player.slot_index === null) {
      return null;
    }
    const linePlayers = grouped.get(player.line_index) ?? [];
    linePlayers.push(player);
    grouped.set(player.line_index, linePlayers);
  }
  for (const linePlayers of grouped.values()) {
    linePlayers.sort(
      (left, right) => (left.slot_index ?? 0) - (right.slot_index ?? 0),
    );
  }
  return grouped;
}

function templateSlotsByLine(
  slots: readonly FootballFormationSlot[],
): Map<number, FootballFormationSlot[]> {
  const grouped = new Map<number, FootballFormationSlot[]>();
  for (const slot of slots) {
    const lineSlots = grouped.get(slot.line) ?? [];
    lineSlots.push(slot);
    grouped.set(slot.line, lineSlots);
  }
  return grouped;
}

function canMapStartersToTemplate(
  starters: FootballLineupPlayer[],
  slots: readonly FootballFormationSlot[],
): boolean {
  const byLine = startersByLine(starters);
  if (byLine === null) {
    return false;
  }
  const templateLines = templateSlotsByLine(slots);
  if (byLine.size !== templateLines.size) {
    return false;
  }
  for (const [line, lineSlots] of templateLines) {
    const linePlayers = byLine.get(line);
    if (linePlayers === undefined || linePlayers.length !== lineSlots.length) {
      return false;
    }
  }
  return true;
}

function markersFromTemplate(
  starters: FootballLineupPlayer[],
  slots: readonly FootballFormationSlot[],
): FootballPitchMarker[] {
  const byLine = startersByLine(starters);
  if (byLine === null) {
    return [];
  }
  const templateLines = templateSlotsByLine(slots);
  const markers: FootballPitchMarker[] = [];
  for (const [line, lineSlots] of templateLines) {
    const linePlayers = byLine.get(line) ?? [];
    linePlayers.forEach((player, index) => {
      const slot = lineSlots[index];
      markers.push(toMarker(player, slot.x, slot.y));
    });
  }
  return markers;
}

function lineY(lineIndex: number, maxLine: number): number {
  if (maxLine <= 0) {
    return GOALKEEPER_Y;
  }
  return GOALKEEPER_Y - (lineIndex / maxLine) * (GOALKEEPER_Y - ATTACK_Y);
}

function markersFromPitchRows(
  starters: FootballLineupPlayer[],
): FootballPitchMarker[] {
  const byLine = startersByLine(starters);
  if (byLine === null || byLine.size === 0) {
    return [];
  }
  const maxLine = Math.max(...byLine.keys());
  const markers: FootballPitchMarker[] = [];
  const lines = [...byLine.keys()].sort((left, right) => left - right);
  for (const line of lines) {
    const linePlayers = byLine.get(line) ?? [];
    const y = lineY(line, maxLine);
    linePlayers.forEach((player, index) => {
      markers.push(toMarker(player, evenX(linePlayers.length, index), y));
    });
  }
  return markers;
}

/**
 * Place starters on the pitch. Known formations use FORMATION_SLOTS when
 * stored rows match the template; otherwise rows come from line_index.
 */
export function pitchMarkersForTeam(
  team: FootballTeamLineup,
): FootballPitchMarker[] {
  const starters = team.starters;
  if (starters.length === 0) {
    return [];
  }
  const template =
    team.formation === null ? undefined : FORMATION_SLOTS[team.formation];
  if (template !== undefined && canMapStartersToTemplate(starters, template)) {
    return markersFromTemplate(starters, template);
  }
  // gdy parser nie zapisał rzędów, szablon i tak ustawia 11 slotów po kolei
  if (
    template !== undefined &&
    starters.length === template.length &&
    startersByLine(starters) === null
  ) {
    return starters.map((player, index) =>
      toMarker(player, template[index].x, template[index].y),
    );
  }
  return markersFromPitchRows(starters);
}

function rosterOf(team: FootballTeamLineup): FootballLineupPlayer[] {
  return [...team.starters, ...team.bench];
}

function playerNameById(
  team: FootballTeamLineup,
  playerId: number,
): string | null {
  const match = rosterOf(team).find((player) => player.player_id === playerId);
  return match?.player_name ?? null;
}

function playerNameByFlashId(
  team: FootballTeamLineup,
  flashId: string,
): string | null {
  const match = rosterOf(team).find((player) => player.flash_id === flashId);
  return match?.player_name ?? null;
}

function replacedPlayerName(
  team: FootballTeamLineup,
  player: FootballLineupPlayer,
): string | null {
  if (player.replaced_player_id !== null) {
    const byId = playerNameById(team, player.replaced_player_id);
    if (byId !== null) {
      return byId;
    }
  }
  if (player.replaced_flash_id === null) {
    return null;
  }
  return playerNameByFlashId(team, player.replaced_flash_id);
}

/** Bench players who entered, ordered by minute then shirt number. */
export function substitutionsForTeam(
  team: FootballTeamLineup,
): FootballSubstitutionRow[] {
  return team.bench
    .filter((player) => player.came_on)
    .slice()
    .sort((left, right) => {
      const leftMinute = left.minute_on ?? Number.POSITIVE_INFINITY;
      const rightMinute = right.minute_on ?? Number.POSITIVE_INFINITY;
      if (leftMinute !== rightMinute) {
        return leftMinute - rightMinute;
      }
      return (left.shirt_number ?? 0) - (right.shirt_number ?? 0);
    })
    .map((player) => ({
      playerKey: footballPlayerKey(player),
      minute: player.minute_on,
      playerOnName: player.player_name,
      playerOffName: replacedPlayerName(team, player),
    }));
}
