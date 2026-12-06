import Link from "next/link";

import { leaguePlayerScoringRank } from "@/lib/leaguePlayerScoringSort";
import type { LeaguePlayerScoringSort } from "@/lib/leaguePlayerScoringSort";
import { buildPlayerProfileHref } from "@/lib/playerProfileParams";
import {
  HOCKEY_SPORT_ID,
  type LeaguePlayerScoringRow,
} from "@/types/api";

interface LeaguePlayerScoringTableProps {
  rows: LeaguePlayerScoringRow[];
  sort: LeaguePlayerScoringSort;
  sportId: number;
  seasonId: number;
  leagueId: number;
}

const NUMBER_COLUMNS: { key: LeaguePlayerScoringSort; label: string }[] = [
  { key: "goals", label: "Gole" },
  { key: "assists", label: "Asysty" },
  { key: "points", label: "P. kanadyjska" },
];

export function LeaguePlayerScoringTable({
  rows,
  sort,
  sportId,
  seasonId,
  leagueId,
}: LeaguePlayerScoringTableProps) {
  return (
    <div className="overflow-x-auto rounded-xl border border-border">
      <table className="min-w-full text-sm">
        <thead className="bg-surface-muted text-left text-muted">
          <tr>
            <th className="px-3 py-3 font-medium">#</th>
            <th className="px-3 py-3 font-medium">Zawodnik</th>
            <th className="px-3 py-3 font-medium">Drużyna</th>
            {NUMBER_COLUMNS.map((column) => (
              <th key={column.key} className="px-3 py-3 text-center font-medium">
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={row.player_id} className="border-t border-border">
              <td className="px-3 py-2 text-muted">
                {leaguePlayerScoringRank(index)}
              </td>
              <td className="px-3 py-2 font-medium text-text">
                <PlayerName row={row} sportId={sportId} seasonId={seasonId} />
              </td>
              <td className="px-3 py-2">
                <Link
                  href={teamHref(row.team_id, seasonId, leagueId)}
                  className="text-text transition hover:text-accent-text"
                >
                  {row.team_name}
                </Link>
              </td>
              {NUMBER_COLUMNS.map((column) => (
                <td key={column.key} className={numberClass(sort === column.key)}>
                  {row[column.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function PlayerName({
  row,
  sportId,
  seasonId,
}: {
  row: LeaguePlayerScoringRow;
  sportId: number;
  seasonId: number;
}) {
  if (sportId !== HOCKEY_SPORT_ID) {
    return row.player_name;
  }
  return (
    <Link
      href={buildPlayerProfileHref(row.player_id, seasonId)}
      className="text-text transition hover:text-accent-text"
    >
      {row.player_name}
    </Link>
  );
}

function numberClass(active: boolean): string {
  const base = "px-3 py-2 text-center";
  if (active) {
    return `${base} font-semibold text-accent-text`;
  }
  return `${base} text-text`;
}

function teamHref(teamId: number, seasonId: number, leagueId: number): string {
  const params = new URLSearchParams();
  params.set("season_id", String(seasonId));
  params.set("league_id", String(leagueId));
  return `/teams/${teamId}?${params.toString()}`;
}
