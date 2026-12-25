import Link from "next/link";
import { leaguePath } from "@/lib/leaguePaths";
import type { LeagueTournament, LeagueTournamentKey } from "@/types/api";

interface LeagueTournamentSelectorProps {
  leagueSlug: string;
  seasonId: number;
  tournaments: LeagueTournament[];
  selectedTournament: LeagueTournamentKey;
}

export function LeagueTournamentSelector({
  leagueSlug,
  seasonId,
  tournaments,
  selectedTournament,
}: LeagueTournamentSelectorProps) {
  if (tournaments.length === 0) {
    return null;
  }

  return (
    <section className="space-y-3">
      <h2 className="text-lg font-semibold text-text">Turniej</h2>
      <div className="flex flex-wrap gap-2">
        {tournaments.map((tournament) => {
          const isActive = tournament.key === selectedTournament;
          return (
            <Link
              key={tournament.key}
              href={leaguePath(leagueSlug, {
                season_id: seasonId,
                tournament: tournament.key,
              })}
              scroll={false}
              className={`rounded-full px-3 py-1.5 text-sm transition ${
                isActive
                  ? "bg-accent text-on-accent"
                  : "bg-surface text-muted hover:bg-surface-muted hover:text-text"
              }`}
            >
              {tournament.label}
            </Link>
          );
        })}
      </div>
    </section>
  );
}
