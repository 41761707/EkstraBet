import { FootballPitch } from "@/components/matches/FootballPitch";
import {
  footballPlayerKey,
  pitchMarkersForTeam,
  substitutionsForTeam,
  type FootballSubstitutionRow,
} from "@/components/matches/footballLineupModel";
import { StatusMessage } from "@/components/StatusMessage";
import type {
  FootballLineupPlayer,
  FootballMatchLineups,
  FootballTeamLineup,
} from "@/types/api";

interface FootballMatchLineupsPanelProps {
  lineups: FootballMatchLineups;
  homeTeamName: string;
  awayTeamName: string;
}

function formatJerseyNumber(value: number | null): string {
  return value === null ? "—" : String(value);
}

function formatMinute(value: number | null): string {
  return value === null ? "—" : `${value}'`;
}

function FootballBenchTable({ players }: { players: FootballLineupPlayer[] }) {
  return (
    <div className="overflow-x-auto rounded-xl border border-border">
      <table className="min-w-full text-sm">
        <thead className="bg-surface text-left text-muted">
          <tr>
            <th className="px-3 py-2 font-medium">Zawodnik</th>
            <th className="px-3 py-2 text-center font-medium">Numer</th>
            <th className="px-3 py-2 text-center font-medium">Wejście</th>
          </tr>
        </thead>
        <tbody>
          {players.map((player) => (
            <tr
              key={footballPlayerKey(player)}
              className="border-t border-border hover:bg-surface-muted/50"
            >
              <td className="px-3 py-2 font-medium text-text">
                {player.player_name}
              </td>
              <td className="px-3 py-2 text-center text-text">
                {formatJerseyNumber(player.shirt_number)}
              </td>
              <td className="px-3 py-2 text-center text-muted">
                {player.came_on ? formatMinute(player.minute_on) : "—"}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function FootballSubstitutionList({
  substitutions,
}: {
  substitutions: FootballSubstitutionRow[];
}) {
  if (substitutions.length === 0) {
    return null;
  }
  return (
    <ul className="space-y-1 text-sm text-muted">
      {substitutions.map((row) => (
        <li key={row.playerKey}>
          <span className="font-medium text-text">{formatMinute(row.minute)}</span>
          {` ${row.playerOnName}`}
          {row.playerOffName === null ? "" : ` za ${row.playerOffName}`}
        </li>
      ))}
    </ul>
  );
}

function FootballTeamLineupColumn({
  team,
  teamName,
}: {
  team: FootballTeamLineup;
  teamName: string;
}) {
  const markers = pitchMarkersForTeam(team);
  const substitutions = substitutionsForTeam(team);

  return (
    <section className="min-w-0 space-y-3">
      <h3 className="text-center text-xl font-semibold text-text">{teamName}</h3>
      {team.formation !== null ? (
        <p className="text-center text-sm text-muted">{team.formation}</p>
      ) : null}
      {markers.length === 0 ? (
        <StatusMessage
          variant="empty"
          title="Brak zawodników"
          message="Jedenastka tej drużyny nie jest dostępna."
        />
      ) : (
        <FootballPitch markers={markers} />
      )}
      {substitutions.length > 0 ? (
        <div className="space-y-2">
          <h4 className="text-sm font-semibold text-text">Zmiany</h4>
          <FootballSubstitutionList substitutions={substitutions} />
        </div>
      ) : null}
      {team.bench.length > 0 ? (
        <div className="space-y-2">
          <h4 className="text-sm font-semibold text-text">Rezerwowi</h4>
          <FootballBenchTable players={team.bench} />
        </div>
      ) : null}
    </section>
  );
}

export function FootballMatchLineupsPanel({
  lineups,
  homeTeamName,
  awayTeamName,
}: FootballMatchLineupsPanelProps) {
  return (
    <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
      <FootballTeamLineupColumn
        team={lineups.home}
        teamName={homeTeamName}
      />
      <FootballTeamLineupColumn
        team={lineups.away}
        teamName={awayTeamName}
      />
    </div>
  );
}
