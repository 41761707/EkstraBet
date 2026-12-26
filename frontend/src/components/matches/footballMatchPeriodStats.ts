import type {
  FootballMatchPeriod,
  FootballMatchStatsByPeriod,
  MatchBasicStats,
} from "@/types/api";

export interface FootballMatchPeriodOption {
  id: FootballMatchPeriod;
  label: string;
  isAvailable: boolean;
}

const PERIOD_LABELS: Record<FootballMatchPeriod, string> = {
  full: "Cały mecz",
  first_half: "1. połowa",
  second_half: "2. połowa",
  extra_time: "Dogrywka",
};

/** Polish label for a football analysis or post-match period. */
export function footballMatchPeriodLabel(
  period: FootballMatchPeriod,
): string {
  return PERIOD_LABELS[period];
}

/** True when at least one half or extra-time record can be shown. */
export function hasFootballHalfPeriodStats(
  statsByPeriod: FootballMatchStatsByPeriod | null,
): boolean {
  if (statsByPeriod === null) {
    return false;
  }
  return (
    statsByPeriod.first_half !== null ||
    statsByPeriod.second_half !== null ||
    statsByPeriod.extra_time !== null
  );
}

export function footballMatchPeriodOptions(
  statsByPeriod: FootballMatchStatsByPeriod | null,
  fallbackFullStats: MatchBasicStats | null,
): FootballMatchPeriodOption[] {
  if (!hasFootballHalfPeriodStats(statsByPeriod) || statsByPeriod === null) {
    return [];
  }

  const options: FootballMatchPeriodOption[] = [
    {
      id: "full",
      label: PERIOD_LABELS.full,
      isAvailable: statsByPeriod.full !== null || fallbackFullStats !== null,
    },
    {
      id: "first_half",
      label: PERIOD_LABELS.first_half,
      isAvailable: statsByPeriod.first_half !== null,
    },
    {
      id: "second_half",
      label: PERIOD_LABELS.second_half,
      isAvailable: statsByPeriod.second_half !== null,
    },
  ];

  // Dogrywkę pokazujemy tylko gdy jest rekord period = 3.
  if (statsByPeriod.extra_time !== null) {
    options.push({
      id: "extra_time",
      label: PERIOD_LABELS.extra_time,
      isAvailable: true,
    });
  }

  return options;
}

export function statsForFootballMatchPeriod(
  statsByPeriod: FootballMatchStatsByPeriod | null,
  fallbackFullStats: MatchBasicStats | null,
  period: FootballMatchPeriod,
): MatchBasicStats | null {
  if (period === "full") {
    return statsByPeriod?.full ?? fallbackFullStats;
  }
  if (statsByPeriod === null) {
    return null;
  }
  return statsByPeriod[period];
}

export function resolveFootballMatchPeriod(
  requestedPeriod: FootballMatchPeriod,
  statsByPeriod: FootballMatchStatsByPeriod | null,
  fallbackFullStats: MatchBasicStats | null,
): FootballMatchPeriod {
  const selectedStats = statsForFootballMatchPeriod(
    statsByPeriod,
    fallbackFullStats,
    requestedPeriod,
  );
  if (selectedStats !== null) {
    return requestedPeriod;
  }
  return "full";
}
