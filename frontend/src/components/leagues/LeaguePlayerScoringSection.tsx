"use client";

import { useState } from "react";

import { ExpandableSection } from "@/components/ExpandableSection";
import { LeaguePlayerScoringTable } from "@/components/leagues/LeaguePlayerScoringTable";
import { useLeaguePlayerScoring } from "@/components/leagues/useLeaguePlayerScoring";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { StatusMessage } from "@/components/StatusMessage";
import {
  sortLeaguePlayerScoring,
  type LeaguePlayerScoringLoadStatus,
  type LeaguePlayerScoringSort,
} from "@/lib/leaguePlayerScoringSort";
import type { LeaguePlayerScoringRow } from "@/types/api";

const PILLS: { id: LeaguePlayerScoringSort; label: string }[] = [
  { id: "goals", label: "Strzelcy" },
  { id: "assists", label: "Asystenci" },
  { id: "points", label: "P. kanadyjska"},
];

const PILL_ACTIVE =
  "rounded-full bg-accent px-3 py-1.5 text-sm text-on-accent";
const PILL_IDLE =
  "rounded-full bg-surface px-3 py-1.5 text-sm text-muted transition hover:bg-surface-muted hover:text-text";

interface LeaguePlayerScoringSectionProps {
  leagueId: number;
  seasonId: number;
  sportId: number;
  phase?: number;
}

export function LeaguePlayerScoringSection({
  leagueId,
  seasonId,
  sportId,
  phase,
}: LeaguePlayerScoringSectionProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [sort, setSort] = useState<LeaguePlayerScoringSort>("goals");
  const loaded = useLeaguePlayerScoring(leagueId, seasonId, phase, isOpen);
  const rows = loaded.data?.rows ?? [];

  return (
    <ExpandableSection title="Klasyfikacja zawodników" onToggle={setIsOpen}>
      <div className="space-y-4">
        <div className="flex flex-wrap gap-2">
          {PILLS.map((pill) => (
            <button
              key={pill.id}
              type="button"
              aria-pressed={sort === pill.id}
              onClick={() => setSort(pill.id)}
              className={sort === pill.id ? PILL_ACTIVE : PILL_IDLE}
            >
              {pill.label}
            </button>
          ))}
        </div>
        <LeaguePlayerScoringBody
          status={loaded.status}
          rows={rows}
          error={loaded.error}
          sort={sort}
          sportId={sportId}
          seasonId={seasonId}
          leagueId={leagueId}
        />
      </div>
    </ExpandableSection>
  );
}

function LeaguePlayerScoringBody({
  status,
  rows,
  error,
  sort,
  sportId,
  seasonId,
  leagueId,
}: {
  status: LeaguePlayerScoringLoadStatus;
  rows: LeaguePlayerScoringRow[];
  error: string | null;
  sort: LeaguePlayerScoringSort;
  sportId: number;
  seasonId: number;
  leagueId: number;
}) {
  if (status === "idle" || status === "loading") {
    return <LoadingSpinner />;
  }
  if (status === "error") {
    return (
      <StatusMessage
        variant="error"
        title="Nie udało się pobrać klasyfikacji"
        message={error ?? "Nie udało się pobrać klasyfikacji zawodników."}
      />
    );
  }
  if (rows.length === 0) {
    return (
      <StatusMessage
        variant="empty"
        title="Brak klasyfikacji"
        message="W tym sezonie nie ma jeszcze goli ani asyst."
      />
    );
  }
  return (
    <LeaguePlayerScoringTable
      rows={sortLeaguePlayerScoring(rows, sort)}
      sort={sort}
      sportId={sportId}
      seasonId={seasonId}
      leagueId={leagueId}
    />
  );
}
