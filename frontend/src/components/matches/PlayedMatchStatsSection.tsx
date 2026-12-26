"use client";

import { useState } from "react";

import { MatchStatsPanel } from "@/components/MatchStatsPanel";
import { FootballMatchPeriodSwitcher } from "@/components/matches/FootballMatchPeriodSwitcher";
import {
  footballMatchPeriodOptions,
  resolveFootballMatchPeriod,
  statsForFootballMatchPeriod,
} from "@/components/matches/footballMatchPeriodStats";
import type {
  FootballMatchPeriod,
  FootballMatchStatsByPeriod,
  MatchBasicStats,
} from "@/types/api";

interface PlayedMatchStatsSectionProps {
  stats: MatchBasicStats;
  statsByPeriod: FootballMatchStatsByPeriod | null;
  homeTeamName: string;
  awayTeamName: string;
}

export function PlayedMatchStatsSection({
  stats,
  statsByPeriod,
  homeTeamName,
  awayTeamName,
}: PlayedMatchStatsSectionProps) {
  const [selectedPeriod, setSelectedPeriod] =
    useState<FootballMatchPeriod>("full");
  const options = footballMatchPeriodOptions(statsByPeriod, stats);
  const resolvedPeriod = resolveFootballMatchPeriod(
    selectedPeriod,
    statsByPeriod,
    stats,
  );
  const visibleStats = statsForFootballMatchPeriod(
    statsByPeriod,
    stats,
    resolvedPeriod,
  );

  if (visibleStats === null) {
    return null;
  }

  return (
    <div className="space-y-4">
      <FootballMatchPeriodSwitcher
        options={options}
        value={resolvedPeriod}
        onChange={setSelectedPeriod}
      />
      <MatchStatsPanel
        stats={visibleStats}
        homeTeamName={homeTeamName}
        awayTeamName={awayTeamName}
      />
    </div>
  );
}
