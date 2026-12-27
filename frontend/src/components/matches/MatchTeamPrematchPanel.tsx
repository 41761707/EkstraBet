"use client";

import { useMemo, useState } from "react";
import { BttsMatchChart } from "@/components/charts/BttsMatchChart";
import { TeamResultsChart } from "@/components/charts/TeamResultsChart";
import { VerticalStatChart } from "@/components/charts/VerticalStatChart";
import { ExpandableSection } from "@/components/ExpandableSection";
import { computeSplitStatsFromHistory } from "@/components/matches/matchTeamStatsUtils";
import {
  matchPrematchChartTitle,
  matchPrematchEmptyCopy,
  withMatchPrematchPeriodTitles,
} from "@/components/matches/matchPrematchPeriod";
import { StatusMessage } from "@/components/StatusMessage";
import { usePreferences } from "@/components/preferences/PreferencesProvider";
import { TeamFormStrip } from "@/components/TeamFormStrip";
import { TeamSplitStatsTable } from "@/components/TeamSplitStatsTable";
import { TeamTripleStatCharts } from "@/components/teams/TeamTripleStatCharts";
import {
  buildDefaultStatLines,
  resolvePerspectiveSliderLabel,
  TEAM_MATCH_STAT_CHARTS,
  TEAM_MATCH_STAT_PERSPECTIVES,
  type TeamMatchStatLineKey,
  type TeamMatchStatPerspective,
} from "@/components/teams/teamMatchStatsConfig";
import { formatMatchDateShort } from "@/lib/format";
import type { TeamNameDisplayPreference } from "@/lib/preferences";
import { formatTeamName } from "@/lib/teamNameDisplay";
import type {
  FootballMatchPeriod,
  TeamSeasonMatchPoint,
} from "@/types/api";

interface MatchTeamPrematchPanelProps {
  teamName: string;
  history: TeamSeasonMatchPoint[];
  lookback: number;
  ouLine: number;
  analysisPeriod?: FootballMatchPeriod;
}

function buildChartLabel(
  match: TeamSeasonMatchPoint,
  preference: TeamNameDisplayPreference,
): string {
  const opponent = formatTeamName(
    match.opponent_name,
    match.opponent_shortcut,
    preference,
  );
  return `${opponent} ${formatMatchDateShort(match.match_date)}`;
}

export function MatchTeamPrematchPanel({
  teamName,
  history,
  lookback,
  ouLine,
  analysisPeriod = "full",
}: MatchTeamPrematchPanelProps) {
  const { preferences } = usePreferences();
  const teamNameDisplay = preferences.teamNameDisplay;
  const [statLines, setStatLines] = useState(buildDefaultStatLines);

  const analyzedMatches = useMemo(() => {
    if (history.length === 0) {
      return [];
    }
    return history.slice(0, lookback);
  }, [history, lookback]);

  const splitStats = useMemo(
    () => computeSplitStatsFromHistory(analyzedMatches),
    [analyzedMatches],
  );

  const chartMatches = useMemo(
    () => [...analyzedMatches].reverse(),
    [analyzedMatches],
  );

  const form = useMemo(
    () => chartMatches.map((match) => match.result),
    [chartMatches],
  );

  const updateStatLine = (
    key: TeamMatchStatLineKey,
    perspective: TeamMatchStatPerspective,
    value: number,
  ) => {
    setStatLines((current) => ({
      ...current,
      [key]: { ...current[key], [perspective]: value },
    }));
  };

  if (history.length === 0) {
    const emptyCopy = matchPrematchEmptyCopy(teamName, analysisPeriod);
    return (
      <StatusMessage
        variant="empty"
        title={emptyCopy.title}
        message={emptyCopy.message}
      />
    );
  }

  return (
    <div className="min-w-0 space-y-4">
      <ExpandableSection
        title={matchPrematchChartTitle("Statystyki", analysisPeriod)}
        defaultOpen
      >
        <TeamSplitStatsTable
          overall={splitStats.overall}
          home={splitStats.home}
          away={splitStats.away}
        />
      </ExpandableSection>

      <ExpandableSection title="Konfiguracja statystyk" defaultOpen>
        <div className="space-y-4">
          {TEAM_MATCH_STAT_CHARTS.map((definition) => (
            <div
              key={definition.key}
              className="space-y-3 rounded-xl border border-border bg-surface p-4"
            >
              <h4 className="text-sm font-semibold text-accent-text">
                {definition.configGroupTitle}
              </h4>
              <div className="grid gap-4 md:grid-cols-3">
                {TEAM_MATCH_STAT_PERSPECTIVES.map((perspective) => {
                  const perspectiveConfig =
                    definition.perspectiveConfig[perspective];
                  return (
                    <label
                      key={`${definition.key}-${perspective}`}
                      className="space-y-2 rounded-lg border border-border bg-surface p-4 text-sm text-muted"
                    >
                      <div className="flex items-center justify-between gap-3">
                        <span className="font-medium text-text">
                          {resolvePerspectiveSliderLabel(perspective, teamName)}
                        </span>
                        <span className="font-semibold text-text">
                          {statLines[definition.key][perspective].toFixed(1)}
                        </span>
                      </div>
                      <input
                        type="range"
                        min={perspectiveConfig.minLine}
                        max={perspectiveConfig.maxLine}
                        step={definition.lineStep}
                        value={statLines[definition.key][perspective]}
                        onChange={(event) =>
                          updateStatLine(
                            definition.key,
                            perspective,
                            Number(event.target.value),
                          )
                        }
                        className="w-full accent-accent"
                      />
                    </label>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </ExpandableSection>

      <ExpandableSection
        title={matchPrematchChartTitle("Forma", analysisPeriod)}
        defaultOpen
      >
        <TeamFormStrip form={form} />
      </ExpandableSection>

      <ExpandableSection
        title={matchPrematchChartTitle("Bramki i BTTS w meczach", analysisPeriod)}
        defaultOpen
      >
        <div className="grid min-w-0 gap-4 xl:grid-cols-2">
          <VerticalStatChart
            title={matchPrematchChartTitle("Bramki w meczach", analysisPeriod)}
            playerName={teamName}
            thresholdLine={ouLine}
            points={chartMatches.map((match) => ({
              id: String(match.match_id),
              label: buildChartLabel(match, teamNameDisplay),
              value: match.total_goals,
            }))}
          />
          <BttsMatchChart
            title={matchPrematchChartTitle("BTTS w meczach", analysisPeriod)}
            teamName={teamName}
            points={chartMatches.map((match) => ({
              id: String(match.match_id),
              label: buildChartLabel(match, teamNameDisplay),
              btts: match.btts,
            }))}
          />
        </div>
      </ExpandableSection>

      {TEAM_MATCH_STAT_CHARTS.map((definition) => {
        const titledDefinition = withMatchPrematchPeriodTitles(
          definition,
          analysisPeriod,
        );
        return (
          <ExpandableSection
            key={definition.expanderTitle}
            title={titledDefinition.expanderTitle}
          >
            <TeamTripleStatCharts
              teamName={teamName}
              chartMatches={chartMatches}
              buildLabel={(match) => buildChartLabel(match, teamNameDisplay)}
              definition={titledDefinition}
              thresholdLines={statLines[definition.key]}
            />
          </ExpandableSection>
        );
      })}

      <ExpandableSection
        title={matchPrematchChartTitle("Rezultaty meczów (1X2)", analysisPeriod)}
      >
        <TeamResultsChart
          teamName={teamName}
          results={chartMatches.map((match) => match.result)}
        />
      </ExpandableSection>
    </div>
  );
}
