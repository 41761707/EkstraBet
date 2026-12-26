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
