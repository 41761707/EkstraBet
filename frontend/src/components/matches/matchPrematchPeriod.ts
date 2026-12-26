import { footballMatchPeriodLabel } from "@/components/matches/footballMatchPeriodStats";
import type { TeamMatchStatChartDefinition } from "@/components/teams/teamMatchStatsConfig";
import {
  FOOTBALL_SPORT_ID,
  type FootballMatchPeriod,
} from "@/types/api";

export interface MatchPrematchEmptyCopy {
  title: string;
  message: string;
}

/** Period pills belong only on football prematch analysis. */
export function showsFootballPrematchPeriodSelector(
  sportId: number | null,
): boolean {
  return sportId === FOOTBALL_SPORT_ID;
}

/** Append the analysis period to a chart or section title. */
export function matchPrematchChartTitle(
  title: string,
  period: FootballMatchPeriod,
): string {
  if (period === "full") {
    return title;
  }
  return `${title} — ${footballMatchPeriodLabel(period)}`;
}

export function withMatchPrematchPeriodTitles(
  definition: TeamMatchStatChartDefinition,
  period: FootballMatchPeriod,
): TeamMatchStatChartDefinition {
  if (period === "full") {
    return definition;
  }
  return {
    ...definition,
    expanderTitle: matchPrematchChartTitle(definition.expanderTitle, period),
    teamChartTitle: matchPrematchChartTitle(definition.teamChartTitle, period),
    opponentChartTitle: matchPrematchChartTitle(
      definition.opponentChartTitle,
      period,
    ),
    totalChartTitle: matchPrematchChartTitle(definition.totalChartTitle, period),
  };
}

/** H2H section title; period suffix only outside the full match. */
export function matchPrematchH2hSectionTitle(
  meetingCount: number,
  period: FootballMatchPeriod,
): string {
  if (period === "full") {
    return `Bezpośrednie spotkania (H2H) — ${meetingCount}`;
  }
  return (
    `Bezpośrednie spotkania (H2H) — ${footballMatchPeriodLabel(period)}` +
    ` — ${meetingCount}`
  );
}

/** Empty-state copy when H2H has no meetings for the selected period. */
export function matchPrematchH2hEmptyCopy(
  period: FootballMatchPeriod,
): MatchPrematchEmptyCopy {
  if (period === "extra_time") {
    return {
      title: "Brak spotkań H2H z dogrywką",
      message:
        "Brak bezpośrednich spotkań z zapisaną dogrywką między tymi drużynami.",
    };
  }
  if (period === "first_half") {
    return {
      title: "Brak statystyk 1. połowy w H2H",
      message:
        "Brak bezpośrednich spotkań ze statystykami 1. połowy " +
        "między tymi drużynami.",
    };
  }
  if (period === "second_half") {
    return {
      title: "Brak statystyk 2. połowy w H2H",
      message:
        "Brak bezpośrednich spotkań ze statystykami 2. połowy " +
        "między tymi drużynami.",
    };
  }
  return {
    title: "Brak spotkań H2H",
    message: "Brak bezpośrednich spotkań między drużynami w bazie danych.",
  };
}

/** Empty-state copy when a team has no history for the selected period. */
export function matchPrematchEmptyCopy(
  teamName: string,
  period: FootballMatchPeriod,
): MatchPrematchEmptyCopy {
  if (period === "extra_time") {
    return {
      title: "Brak dogrywek",
      message:
        `Nie znaleziono meczów z dogrywką przed datą spotkania dla ${teamName}.`,
    };
  }
  if (period === "first_half") {
    return {
      title: "Brak statystyk 1. połowy",
      message:
        `Nie znaleziono meczów ze statystykami 1. połowy przed datą spotkania dla ${teamName}.`,
    };
  }
  if (period === "second_half") {
    return {
      title: "Brak statystyk 2. połowy",
      message:
        `Nie znaleziono meczów ze statystykami 2. połowy przed datą spotkania dla ${teamName}.`,
    };
  }
  return {
    title: "Brak historii meczów",
    message:
      `Nie znaleziono rozegranych meczów przed datą spotkania dla ${teamName}.`,
  };
}
