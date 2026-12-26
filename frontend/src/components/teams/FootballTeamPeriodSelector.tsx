import Link from "next/link";

import { footballMatchPeriodLabel } from "@/components/matches/footballMatchPeriodStats";
import {
  buildTeamPageHref,
  FOOTBALL_MATCH_PERIODS,
  type TeamPageQuery,
} from "@/lib/teamProfileParams";
import type { FootballMatchPeriod } from "@/types/api";

interface FootballTeamPeriodSelectorProps {
  teamId: number;
  selectedPeriod: FootballMatchPeriod;
  query: Omit<TeamPageQuery, "matchPeriod">;
}

export function FootballTeamPeriodSelector({
  teamId,
  selectedPeriod,
  query,
}: FootballTeamPeriodSelectorProps) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label="Okres analizy">
      {FOOTBALL_MATCH_PERIODS.map((period) => {
        const isActive = period === selectedPeriod;
        return (
          <Link
            key={period}
            href={buildTeamPageHref(teamId, {
              ...query,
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
