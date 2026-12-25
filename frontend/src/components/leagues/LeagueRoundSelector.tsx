import Link from "next/link";
import { leaguePath } from "@/lib/leaguePaths";
import type { LeagueRound, LeagueTournamentKey } from "@/types/api";

interface LeagueRoundSelectorProps {
  leagueSlug: string;
  seasonId: number;
  rounds: LeagueRound[];
  selectedRound: number;
  tournament?: LeagueTournamentKey;
}

function buildLeagueHref(
  leagueSlug: string,
  seasonId: number,
  roundNumber: number,
  tournament?: LeagueTournamentKey,
): string {
  return leaguePath(leagueSlug, {
    season_id: seasonId,
    tournament,
    round: roundNumber,
  });
}

export function LeagueRoundSelector({
  leagueSlug,
  seasonId,
  rounds,
  selectedRound,
  tournament,
}: LeagueRoundSelectorProps) {
  if (rounds.length === 0) {
    return null;
  }

  return (
    <section className="space-y-3">
      <h2 className="text-lg font-semibold text-text">Kolejka</h2>
      <div className="flex flex-wrap gap-2">
        {rounds.map((round) => {
          const isActive = round.round_number === selectedRound;
          return (
            <Link
              key={round.round_number}
              href={buildLeagueHref(
                leagueSlug,
                seasonId,
                round.round_number,
                tournament,
              )}
              scroll={false}
              className={`rounded-full px-3 py-1.5 text-sm transition ${
                isActive
                  ? "bg-accent text-on-accent"
                  : "bg-surface text-muted hover:bg-surface-muted hover:text-text"
              }`}
            >
              {round.round_label}
            </Link>
          );
        })}
      </div>
    </section>
  );
}
