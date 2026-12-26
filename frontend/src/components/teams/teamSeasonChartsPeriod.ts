import { footballMatchPeriodLabel } from "@/components/matches/footballMatchPeriodStats";
import type { FootballMatchPeriod } from "@/types/api";

export interface TeamSeasonChartsEmptyCopy {
  title: string;
  message: string;
}

/** Empty-state copy when the selected period has no chart sample. */
export function teamSeasonChartsEmptyCopy(
  period: FootballMatchPeriod,
): TeamSeasonChartsEmptyCopy {
  if (period === "extra_time") {
    return {
      title: "Brak dogrywek",
      message: "Nie znaleziono meczów z dogrywką w wybranym sezonie.",
    };
  }
  if (period === "first_half") {
    return {
      title: "Brak statystyk 1. połowy",
      message:
        "Nie znaleziono meczów ze statystykami 1. połowy w wybranym sezonie.",
    };
  }
  if (period === "second_half") {
    return {
      title: "Brak statystyk 2. połowy",
      message:
        "Nie znaleziono meczów ze statystykami 2. połowy w wybranym sezonie.",
    };
  }
  return {
    title: "Brak meczów do wykresów",
    message: "Nie znaleziono rozegranych meczów w wybranym sezonie.",
  };
}

export function teamSeasonChartsPeriodCaption(
  period: FootballMatchPeriod,
): string {
  return `Okres analizy: ${footballMatchPeriodLabel(period)}`;
}

/** Team-profile H2H title; period suffix only outside the full match. */
export function teamHeadToHeadSectionTitle(
  opponentId: number,
  period: FootballMatchPeriod,
): string {
  if (period === "full") {
    return `Bezpośrednie mecze (H2H) vs ${opponentId}`;
  }
  return (
    `Bezpośrednie mecze (H2H) vs ${opponentId}` +
    ` — ${footballMatchPeriodLabel(period)}`
  );
}

/** Empty-state copy when team-profile H2H has no meetings for the period. */
export function teamHeadToHeadEmptyCopy(
  period: FootballMatchPeriod,
): TeamSeasonChartsEmptyCopy {
  if (period === "extra_time") {
    return {
      title: "Brak spotkań H2H z dogrywką",
      message:
        "Nie znaleziono bezpośrednich spotkań z zapisaną dogrywką " +
        "z tym przeciwnikiem.",
    };
  }
  if (period === "first_half") {
    return {
      title: "Brak statystyk 1. połowy w H2H",
      message:
        "Nie znaleziono bezpośrednich spotkań ze statystykami 1. połowy " +
        "z tym przeciwnikiem.",
    };
  }
  if (period === "second_half") {
    return {
      title: "Brak statystyk 2. połowy w H2H",
      message:
        "Nie znaleziono bezpośrednich spotkań ze statystykami 2. połowy " +
        "z tym przeciwnikiem.",
    };
  }
  return {
    title: "Brak spotkań H2H",
    message: "Nie znaleziono bezpośrednich spotkań z tym przeciwnikiem.",
  };
}
