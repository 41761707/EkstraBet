"use client";

import { useMemo, useState } from "react";

import {
  filterBoxscoreByTeam,
  footballBoxscoreSortValue,
  GOALKEEPER_COLUMNS,
  OUTFIELD_COLUMNS,
  positiveCountingClass,
  splitFootballBoxscore,
  type FootballBoxscoreColumn,
  type FootballBoxscoreTab,
  type FootballGoalkeeperSortKey,
  type FootballOutfieldSortKey,
} from "@/components/matches/footballBoxscoreModel";
import {
  nextBoxscoreSort,
  sortBoxscoreRows,
  type BoxscoreSortState,
} from "@/components/matches/hockeyBoxscoreSort";
import type { MatchPlayerStat } from "@/types/api";

interface MatchBoxscorePanelProps {
  homeTeamId: number;
  homeTeamName: string;
  awayTeamId: number;
  awayTeamName: string;
  players: MatchPlayerStat[];
}

type SortKey = FootballGoalkeeperSortKey | FootballOutfieldSortKey;

function formatValue(value: number | string | null | undefined): string {
  if (value === null || value === undefined) {
    return "—";
  }
  return String(value);
}

function textClass(kind: FootballBoxscoreColumn<SortKey>["kind"]): string {
  if (kind === "player") {
    return "font-medium text-text";
  }
  if (kind === "team") {
    return "text-muted";
  }
  return "text-text";
}

function emptyCopy(tab: FootballBoxscoreTab, goalkeepers: boolean): string {
  if (tab !== "all") {
    return goalkeepers
      ? "Brak statystyk bramkarzy dla wybranej drużyny."
      : "Brak statystyk zawodników dla wybranej drużyny.";
  }
  return goalkeepers
    ? "Brak statystyk bramkarzy dla tego meczu."
    : "Brak statystyk zawodników z pola dla tego meczu.";
}

export function MatchBoxscorePanel({
  homeTeamId,
  homeTeamName,
  awayTeamId,
  awayTeamName,
  players,
}: MatchBoxscorePanelProps) {
  const [activeTab, setActiveTab] = useState<FootballBoxscoreTab>("all");
  const visible = useMemo(
    () => filterBoxscoreByTeam(players, activeTab, homeTeamId, awayTeamId),
    [activeTab, awayTeamId, homeTeamId, players],
  );
  const { goalkeepers, outfield } = useMemo(
    () => splitFootballBoxscore(visible),
    [visible],
  );
  const tabs: { id: FootballBoxscoreTab; label: string }[] = [
    { id: "all", label: "Wszyscy" },
    { id: "home", label: homeTeamName },
    { id: "away", label: awayTeamName },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-2">
        {tabs.map((tab) => {
          const isActive = tab.id === activeTab;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`rounded-full px-3 py-1.5 text-sm transition ${
                isActive
                  ? "bg-accent text-on-accent"
                  : "bg-surface text-muted hover:bg-surface-muted hover:text-text"
              }`}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      <section className="space-y-3">
        <h3 className="text-lg font-semibold text-text">Bramkarze</h3>
        <SortableBoxscoreTable
          rows={goalkeepers}
          columns={GOALKEEPER_COLUMNS}
          emptyMessage={emptyCopy(activeTab, true)}
        />
      </section>

      <section className="space-y-3">
        <h3 className="text-lg font-semibold text-text">Zawodnicy</h3>
        <SortableBoxscoreTable
          rows={outfield}
          columns={OUTFIELD_COLUMNS}
          emptyMessage={emptyCopy(activeTab, false)}
        />
      </section>
    </div>
  );
}

function SortableBoxscoreTable<Key extends SortKey>({
  rows,
  columns,
  emptyMessage,
}: {
  rows: MatchPlayerStat[];
  columns: readonly FootballBoxscoreColumn<Key>[];
  emptyMessage: string;
}) {
  const [sort, setSort] = useState<BoxscoreSortState<Key> | null>(null);
  if (rows.length === 0) {
    return <p className="text-sm text-muted">{emptyMessage}</p>;
  }

  const ordered = sort === null ? rows : sortBoxscoreRows(rows, sort, footballBoxscoreSortValue);

  return (
    <div className="overflow-x-auto rounded-xl border border-border">
      <table className="min-w-full text-sm">
        <thead className="bg-surface text-left text-muted">
          <tr>
            <th className="px-3 py-2 font-medium">#</th>
            {columns.map((column) => (
              <SortableHeader
                key={column.key}
                column={column}
                sort={sort}
                onSort={(key) => setSort((current) => nextBoxscoreSort(current, key))}
              />
            ))}
          </tr>
        </thead>
        <tbody>
          {ordered.map((row, index) => (
            <tr
              key={`${row.player_id}-${row.team_id}`}
              className="border-t border-border hover:bg-surface-muted/50"
            >
              <td className="px-3 py-2 text-subtle">{index + 1}</td>
              {columns.map((column) => (
                <td
                  key={column.key}
                  className={`px-3 py-2 ${column.align === "center" ? "text-center" : ""} ${
                    cellTone(column, row) ?? textClass(column.kind)
                  }`}
                >
                  {formatValue(row[column.key])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function cellTone<Key extends SortKey>(
  column: FootballBoxscoreColumn<Key>,
  row: MatchPlayerStat,
): string | undefined {
  if (!column.highlightPositive) {
    return undefined;
  }
  const value = row[column.key];
  return typeof value === "number" ? positiveCountingClass(value) : undefined;
}

function SortableHeader<Key extends SortKey>({
  column,
  sort,
  onSort,
}: {
  column: FootballBoxscoreColumn<Key>;
  sort: BoxscoreSortState<Key> | null;
  onSort: (key: Key) => void;
}) {
  const isActive = sort !== null && sort.key === column.key;
  const indicator = !isActive || sort === null ? "" : sort.direction === "asc" ? "↑" : "↓";
  const justify = column.align === "center" ? "justify-center" : "";

  return (
    <th
      aria-sort={ariaSort(sort, column.key)}
      className={`px-3 py-2 font-medium ${column.align === "center" ? "text-center" : "text-left"}`}
    >
      <button
        type="button"
        title={column.title}
        onClick={() => onSort(column.key)}
        className={[
          "inline-flex items-center gap-1 whitespace-nowrap rounded px-1 py-0.5",
          "hover:text-text",
          isActive ? "text-text" : "text-muted",
          justify,
        ]
          .filter(Boolean)
          .join(" ")}
      >
        <span>{column.label}</span>
        {indicator ? (
          <span aria-hidden="true" className="text-accent-text">
            {indicator}
          </span>
        ) : null}
      </button>
    </th>
  );
}

function ariaSort<Key extends string>(
  sort: BoxscoreSortState<Key> | null,
  key: Key,
): "ascending" | "descending" | "none" {
  if (sort === null || sort.key !== key) {
    return "none";
  }
  return sort.direction === "asc" ? "ascending" : "descending";
}
