import type { MatchPlayerStat } from "@/types/api";
import type { BoxscoreSortValue } from "@/components/matches/hockeyBoxscoreSort";

export type FootballBoxscoreTab = "all" | "home" | "away";

export type FootballGoalkeeperSortKey =
  | "team_name"
  | "player_name"
  | "saves"
  | "passes"
  | "assists"
  | "goals"
  | "yellow_cards"
  | "red_cards"
  | "fouls_conceded";

export type FootballOutfieldSortKey =
  | "team_name"
  | "player_name"
  | "goals"
  | "assists"
  | "shots"
  | "shots_on_target"
  | "passes"
  | "tackles"
  | "yellow_cards"
  | "red_cards";

type ColumnAlign = "left" | "center";
type ColumnKind = "player" | "team" | "stat";

export interface FootballBoxscoreColumn<Key extends string> {
  key: Key;
  label: string;
  title: string;
  align: ColumnAlign;
  kind: ColumnKind;
  highlightPositive?: boolean;
}

export const GOALKEEPER_COLUMNS: readonly FootballBoxscoreColumn<FootballGoalkeeperSortKey>[] =
  [
    {
      key: "team_name",
      label: "Drużyna",
      title: "Drużyna",
      align: "left",
      kind: "team",
    },
    {
      key: "player_name",
      label: "Zawodnik",
      title: "Zawodnik",
      align: "left",
      kind: "player",
    },
    {
      key: "saves",
      label: "Obrony",
      title: "Obrony",
      align: "center",
      kind: "stat",
    },
    {
      key: "passes",
      label: "Podania",
      title: "Podania",
      align: "center",
      kind: "stat",
    },
    {
      key: "assists",
      label: "A",
      title: "Asysty",
      align: "center",
      kind: "stat",
      highlightPositive: true,
    },
    {
      key: "goals",
      label: "B",
      title: "Bramki",
      align: "center",
      kind: "stat",
      highlightPositive: true,
    },
    {
      key: "yellow_cards",
      label: "ŻK",
      title: "Żółte kartki",
      align: "center",
      kind: "stat",
    },
    {
      key: "red_cards",
      label: "CK",
      title: "Czerwone kartki",
      align: "center",
      kind: "stat",
    },
    {
      key: "fouls_conceded",
      label: "Faule",
      title: "Faule",
      align: "center",
      kind: "stat",
    },
  ];

export const OUTFIELD_COLUMNS: readonly FootballBoxscoreColumn<FootballOutfieldSortKey>[] =
  [
    {
      key: "team_name",
      label: "Drużyna",
      title: "Drużyna",
      align: "left",
      kind: "team",
    },
    {
      key: "player_name",
      label: "Zawodnik",
      title: "Zawodnik",
      align: "left",
      kind: "player",
    },
    {
      key: "goals",
      label: "B",
      title: "Bramki",
      align: "center",
      kind: "stat",
      highlightPositive: true,
    },
    {
      key: "assists",
      label: "A",
      title: "Asysty",
      align: "center",
      kind: "stat",
      highlightPositive: true,
    },
    {
      key: "shots",
      label: "Strzały",
      title: "Strzały",
      align: "center",
      kind: "stat",
    },
    {
      key: "shots_on_target",
      label: "Celne",
      title: "Strzały celne",
      align: "center",
      kind: "stat",
    },
    {
      key: "passes",
      label: "Podania",
      title: "Podania",
      align: "center",
      kind: "stat",
    },
    {
      key: "tackles",
      label: "Wślizgi",
      title: "Wślizgi",
      align: "center",
      kind: "stat",
    },
    {
      key: "yellow_cards",
      label: "ŻK",
      title: "Żółte kartki",
      align: "center",
      kind: "stat",
    },
    {
      key: "red_cards",
      label: "CK",
      title: "Czerwone kartki",
      align: "center",
      kind: "stat",
    },
  ];

/**
 * A football boxscore row is a goalkeeper only when saves are positive.
 * Zero saves are also stored for outfield players, so a clean sheet without
 * a shot on target cannot be told apart from a defender.
 */
export function isFootballGoalkeeper(player: MatchPlayerStat): boolean {
  return typeof player.saves === "number" && player.saves > 0;
}

export function filterBoxscoreByTeam(
  players: readonly MatchPlayerStat[],
  tab: FootballBoxscoreTab,
  homeTeamId: number,
  awayTeamId: number,
): MatchPlayerStat[] {
  if (tab === "home") {
    return players.filter((player) => player.team_id === homeTeamId);
  }
  if (tab === "away") {
    return players.filter((player) => player.team_id === awayTeamId);
  }
  return [...players];
}

export function splitFootballBoxscore(players: readonly MatchPlayerStat[]): {
  goalkeepers: MatchPlayerStat[];
  outfield: MatchPlayerStat[];
} {
  const goalkeepers: MatchPlayerStat[] = [];
  const outfield: MatchPlayerStat[] = [];
  for (const player of players) {
    if (isFootballGoalkeeper(player)) {
      goalkeepers.push(player);
      continue;
    }
    if (hasOutfieldProduction(player)) {
      outfield.push(player);
    }
  }
  return { goalkeepers, outfield };
}

export function footballBoxscoreSortValue(
  row: MatchPlayerStat,
  key: FootballGoalkeeperSortKey | FootballOutfieldSortKey,
): BoxscoreSortValue {
  const value = row[key];
  if (typeof value === "number" || typeof value === "string") {
    return value;
  }
  return null;
}

/** Green cell for a goal or an assist. Zero and missing stay plain. */
export function positiveCountingClass(value: number | null | undefined): string | undefined {
  if (typeof value === "number" && value > 0) {
    return "bg-success-bg font-semibold text-success-text";
  }
  return undefined;
}

function hasOutfieldProduction(player: MatchPlayerStat): boolean {
  return OUTFIELD_COLUMNS.some((column) => {
    if (column.kind !== "stat") {
      return false;
    }
    const value = player[column.key];
    return typeof value === "number" && value > 0;
  });
}
