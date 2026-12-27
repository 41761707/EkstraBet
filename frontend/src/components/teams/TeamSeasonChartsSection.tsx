"use client";

import { useMemo, useState } from "react";
import { MatchCard } from "@/components/MatchCard";
import { BttsMatchChart } from "@/components/charts/BttsMatchChart";
import { TeamResultsChart } from "@/components/charts/TeamResultsChart";
import { VerticalStatChart } from "@/components/charts/VerticalStatChart";
import { ExpandableSection } from "@/components/ExpandableSection";
import { StatusMessage } from "@/components/StatusMessage";
import { usePreferences } from "@/components/preferences/PreferencesProvider";
import { TeamFormStrip } from "@/components/TeamFormStrip";
import { TeamTripleStatCharts } from "@/components/teams/TeamTripleStatCharts";
import {
  buildDefaultStatLines,
  resolvePerspectiveSliderLabel,
  TEAM_MATCH_STAT_CHARTS,
  TEAM_MATCH_STAT_PERSPECTIVES,
  type TeamMatchStatLineKey,
  type TeamMatchStatPerspective,
} from "@/components/teams/teamMatchStatsConfig";
import {
  resolveLookbackBounds,
  TEAM_OU_LINE_DEFAULT,
  TEAM_OU_LINE_MAX,
  TEAM_OU_LINE_MIN,
  TEAM_OU_LINE_STEP,
} from "@/components/teams/teamChartConfig";
import {
  teamSeasonChartsEmptyCopy,
  teamSeasonChartsPeriodCaption,
} from "@/components/teams/teamSeasonChartsPeriod";
import { formatMatchDateShort } from "@/lib/format";
import type { TeamNameDisplayPreference } from "@/lib/preferences";
import { formatTeamName } from "@/lib/teamNameDisplay";
import type {
  FootballMatchPeriod,
  MatchSummary,
  TeamSeasonMatchPoint,
} from "@/types/api";

interface TeamSeasonChartsSectionProps {
  teamId: number;
  teamName: string;
  seasonId: number;
  leagueId?: number;
  seasonMatches: TeamSeasonMatchPoint[];
  recentMatches: MatchSummary[];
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

function resolveEffectiveLookback(
  lookback: number,
  bounds: ReturnType<typeof resolveLookbackBounds>,
): number {
  if (bounds.max <= 0) {
    return 0;
  }
  return Math.min(Math.max(lookback, bounds.min || 1), bounds.max);
}

interface TeamRecentMatchesSectionProps {
  teamId: number;
  seasonId: number;
  leagueId?: number;
  matches: MatchSummary[];
}

function TeamRecentMatchesSection({
  teamId,
  seasonId,
  leagueId,
  matches,
}: TeamRecentMatchesSectionProps) {
  return (
    <ExpandableSection title={`Ostatnie mecze (${matches.length})`}>
      {matches.length === 0 ? (
        <StatusMessage
          variant="empty"
          title="Brak ostatnich meczów"
          message="Nie znaleziono rozegranych meczów dla wybranego zakresu."
        />
      ) : (
        <div className="grid gap-3">
          {matches.map((match) => (
            <MatchCard
              key={match.id}
              match={match}
              highlightTeamId={teamId}
              seasonId={seasonId}
              leagueId={leagueId}
            />
          ))}
        </div>
      )}
    </ExpandableSection>
  );
}

export function TeamSeasonChartsSection({
  teamId,
  teamName,
  seasonId,
  leagueId,
  seasonMatches,
  recentMatches,
  analysisPeriod = "full",
}: TeamSeasonChartsSectionProps) {
  const { preferences } = usePreferences();
  const teamNameDisplay = preferences.teamNameDisplay;
  const lookbackBounds = useMemo(
    () => resolveLookbackBounds(seasonMatches.length),
    [seasonMatches.length],
  );
  const [ouLine, setOuLine] = useState(TEAM_OU_LINE_DEFAULT);
  const [statLines, setStatLines] = useState(buildDefaultStatLines);
  const [lookback, setLookback] = useState(lookbackBounds.defaultValue);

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

  const effectiveLookback = resolveEffectiveLookback(lookback, lookbackBounds);

  const chartMatches = useMemo(() => {
    if (seasonMatches.length === 0) {
      return [];
    }
    return [...seasonMatches]
      .slice(0, effectiveLookback)
      .reverse();
  }, [effectiveLookback, seasonMatches]);

  const displayedRecentMatches = useMemo(() => {
    // Karty ostatnich meczów zostają pełnomeczowe; lookback okresu nie może ich ucinać.
    if (analysisPeriod !== "full") {
      return recentMatches;
    }
    return recentMatches.slice(0, effectiveLookback);
  }, [analysisPeriod, effectiveLookback, recentMatches]);

  const form = useMemo(
    () => chartMatches.map((match) => match.result),
    [chartMatches],
  );

  const periodCaption = teamSeasonChartsPeriodCaption(analysisPeriod);

  if (seasonMatches.length === 0) {
    const emptyCopy = teamSeasonChartsEmptyCopy(analysisPeriod);
    return (
      <div className="space-y-4">
        <p className="text-sm text-muted">{periodCaption}</p>
        <StatusMessage
          variant="empty"
          title={emptyCopy.title}
          message={emptyCopy.message}
        />
        {recentMatches.length > 0 ? (
          <TeamRecentMatchesSection
            teamId={teamId}
            seasonId={seasonId}
            leagueId={leagueId}
            matches={recentMatches}
          />
        ) : null}
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <p className="text-sm text-muted">{periodCaption}</p>
      <ExpandableSection title="Konfiguracja analizy" defaultOpen>
        <div className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <label className="space-y-2 rounded-lg border border-border bg-surface p-4 text-sm text-muted">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium text-text">
                  Linia Over/Under
                </span>
                <span className="font-semibold text-text">
                  {ouLine.toFixed(1)}
                </span>
              </div>
              <input
                type="range"
                min={TEAM_OU_LINE_MIN}
                max={TEAM_OU_LINE_MAX}
                step={TEAM_OU_LINE_STEP}
                value={ouLine}
                onChange={(event) => setOuLine(Number(event.target.value))}
                className="w-full accent-accent"
              />
              <p className="text-xs text-subtle">
                Próg dla wykresu bramek i skuteczności Over.
              </p>
            </label>

            <label className="space-y-2 rounded-lg border border-border bg-surface p-4 text-sm text-muted">
              <div className="flex items-center justify-between gap-3">
                <span className="font-medium text-text">
                  Liczba analizowanych spotkań wstecz
                </span>
                <span className="font-semibold text-text">
                  {lookback === lookbackBounds.max
                    ? `Cały sezon (${lookback})`
                    : lookback}
                </span>
              </div>
              <input
                type="range"
                min={lookbackBounds.min}
                max={lookbackBounds.max}
                step={1}
                value={lookback}
                onChange={(event) => setLookback(Number(event.target.value))}
                className="w-full accent-accent"
              />
              <p className="text-xs text-subtle">
                Domyślnie cały sezon. Zmniejsz wartość, aby zobaczyć ostatnią
                tendencję.
              </p>
            </label>
          </div>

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
                          {resolvePerspectiveSliderLabel(
                            perspective,
                            teamName,
                          )}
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
                      <p className="text-xs text-subtle">
                        Próg dla wykresu:{" "}
                        {perspective === "team"
                          ? definition.teamChartTitle.toLowerCase()
                          : perspective === "opponent"
                            ? definition.opponentChartTitle.toLowerCase()
                            : definition.totalChartTitle.toLowerCase()}
                        .
                      </p>
                    </label>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </ExpandableSection>

      <ExpandableSection title="Forma" defaultOpen>
        <TeamFormStrip form={form} />
      </ExpandableSection>

      <ExpandableSection title="Bramki i BTTS w meczach" defaultOpen>
        <div className="grid min-w-0 gap-4 xl:grid-cols-2">
          <VerticalStatChart
            title="Bramki w meczach"
            playerName={teamName}
            thresholdLine={ouLine}
            points={chartMatches.map((match) => ({
              id: String(match.match_id),
              label: buildChartLabel(match, teamNameDisplay),
              value: match.total_goals,
            }))}
          />
          <BttsMatchChart
            title="BTTS w meczach"
            teamName={teamName}
            points={chartMatches.map((match) => ({
              id: String(match.match_id),
              label: buildChartLabel(match, teamNameDisplay),
              btts: match.btts,
            }))}
          />
        </div>
      </ExpandableSection>

      {TEAM_MATCH_STAT_CHARTS.map((definition) => (
        <ExpandableSection key={definition.expanderTitle} title={definition.expanderTitle}>
          <TeamTripleStatCharts
            teamName={teamName}
            chartMatches={chartMatches}
            buildLabel={(match) => buildChartLabel(match, teamNameDisplay)}
            definition={definition}
            thresholdLines={statLines[definition.key]}
          />
        </ExpandableSection>
      ))}

      <ExpandableSection title="Rezultaty meczów (1X2)">
        <TeamResultsChart
          teamName={teamName}
          results={chartMatches.map((match) => match.result)}
        />
      </ExpandableSection>

      <TeamRecentMatchesSection
        teamId={teamId}
        seasonId={seasonId}
        leagueId={leagueId}
        matches={displayedRecentMatches}
      />
    </div>
  );
}
