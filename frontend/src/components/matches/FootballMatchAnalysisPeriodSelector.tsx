import Link from "next/link";

import { footballMatchPeriodLabel } from "@/components/matches/footballMatchPeriodStats";
import { buildMatchPageHref } from "@/lib/matchPageParams";
import { FOOTBALL_MATCH_PERIODS } from "@/lib/teamProfileParams";
import type { FootballMatchPeriod } from "@/types/api";

interface FootballMatchAnalysisPeriodSelectorProps {
  matchId: number;
  selectedPeriod: FootballMatchPeriod;
  modelIdsParam?: string;
}

export function FootballMatchAnalysisPeriodSelector({
  matchId,
  selectedPeriod,
  modelIdsParam,
}: FootballMatchAnalysisPeriodSelectorProps) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Okres analizy">
      {FOOTBALL_MATCH_PERIODS.map((period) => {
        const isActive = period === selectedPeriod;
        return (
          <Link
            key={period}
            href={buildMatchPageHref(matchId, {
              modelIds: modelIdsParam,
              matchPeriod: period,
            })}
            className={`rounded-full px-3 py-1.5 text-sm transition ${
              isActive
                ? "bg-accent text-on-accent"
                : "bg-surface text-muted hover:bg-surface-muted hover:text-text"
            }`}
          >
            {footballMatchPeriodLabel(period)}
          </Link>
        );
      })}
    </div>
  );
}
