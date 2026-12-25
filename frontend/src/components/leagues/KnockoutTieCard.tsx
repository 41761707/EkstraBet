"use client";

import Link from "next/link";

import { usePreferences } from "@/components/preferences/PreferencesProvider";
import { formatMatchDateShort } from "@/lib/format";
import type { TeamNameDisplayPreference } from "@/lib/preferences";
import { formatTeamName } from "@/lib/teamNameDisplay";
import type { BracketMatchResponse, BracketTeamResponse, BracketTieResponse } from "@/types/api";

const DECIDED_EXTRA_TIME = "extra_time";
const DECIDED_PENALTIES = "penalties";
const DECIDED_OVERTIME = "overtime";
const DECIDED_SHOOTOUT = "shootout";

interface KnockoutTieCardProps {
  tie: BracketTieResponse;
  leagueId: number;
  seasonId: number;
}

/** One tie card: teams, scores, a bye, or an opponent that is not drawn yet. */
export function KnockoutTieCard({ tie, leagueId, seasonId }: KnockoutTieCardProps) {
  const { preferences } = usePreferences();
  const frame = tie.on_champion_path
    ? "border-accent bg-accent-soft"
    : "border-border bg-surface";

  return (
    <article
      className={
        "flex h-full w-full flex-col justify-center overflow-hidden rounded-lg border " +
        `px-2 py-0.5 text-xs leading-4 ${frame}`
      }
    >
      <TeamRows
        teams={tie.teams}
        advancedTeamId={tie.advanced_team_id}
        leagueId={leagueId}
        seasonId={seasonId}
        teamNameDisplay={preferences.teamNameDisplay}
      />
      <TieDetails tie={tie} />
    </article>
  );
}

function TeamRows({
  teams,
  advancedTeamId,
  leagueId,
  seasonId,
  teamNameDisplay,
}: {
  teams: BracketTeamResponse[];
  advancedTeamId: number | null;
  leagueId: number;
  seasonId: number;
  teamNameDisplay: TeamNameDisplayPreference;
}) {
  return (
    <>
      {teams.map((team) => (
        <Link
          key={team.team_id}
          href={teamHref(team.team_id, seasonId, leagueId)}
          title={team.name}
          className={teamNameClass(team.team_id, advancedTeamId)}
        >
          {formatTeamName(team.name, team.shortcut, teamNameDisplay)}
        </Link>
      ))}
    </>
  );
}

function teamHref(teamId: number, seasonId: number, leagueId: number): string {
  const params = new URLSearchParams({
    season_id: String(seasonId),
    league_id: String(leagueId),
  });
  return `/teams/${teamId}?${params.toString()}`;
}

function teamNameClass(teamId: number, advancedTeamId: number | null): string {
  const shared = "block truncate transition hover:text-accent-text";
  if (advancedTeamId !== null && teamId === advancedTeamId) {
    return `${shared} font-semibold text-text`;
  }
  if (advancedTeamId !== null) {
    return `${shared} text-muted`;
  }
  return `${shared} text-text`;
}

function TieDetails({ tie }: { tie: BracketTieResponse }) {
  if (tie.is_bye) {
    return <StatusNote label="Wolny los" position={tie.seed_position} />;
  }
  if (tie.pending_opponent_label) {
    return (
      <StatusNote label={tie.pending_opponent_label} position={tie.seed_position} />
    );
  }
  const summary = tie.series_wins ?? tie.aggregate;
  return (
    <>
      <MatchLines matches={tie.matches} teams={tie.teams} />
      <SummaryLine label={tie.series_wins ? "seria" : "razem"} values={summary} />
    </>
  );
}

function StatusNote({ label, position }: { label: string; position: number | null }) {
  return (
    <>
      <p className="text-muted">{label}</p>
      {position !== null ? <p className="text-muted">miejsce {position}</p> : null}
    </>
  );
}

function MatchLines({
  matches,
  teams,
}: {
  matches: BracketMatchResponse[];
  teams: BracketTeamResponse[];
}) {
  return matches.map((match) => (
    <MatchLine key={match.match_id} match={match} teams={teams} />
  ));
}

function MatchLine({
  match,
  teams,
}: {
  match: BracketMatchResponse;
  teams: BracketTeamResponse[];
}) {
  const note = decisionNote(match, teams);
  return (
    <div className="flex items-baseline justify-between gap-1">
      <span className="min-w-0 truncate">
        <span className="tabular-nums text-text">{scoreInTeamOrder(match, teams)}</span>
        {note ? <span className="text-muted"> {note}</span> : null}
      </span>
      <Link
        href={`/matches/${match.match_id}`}
        className="shrink-0 text-muted transition hover:text-accent-text"
      >
        {match.game_date ? formatMatchDateShort(match.game_date) : "—"}
      </Link>
    </div>
  );
}

function SummaryLine({ label, values }: { label: string; values: number[] | null }) {
  if (!values || values.length < 2) {
    return null;
  }
  return (
    <p className="text-muted">
      {label}{" "}
      <span className="tabular-nums text-text">
        {values[0]} : {values[1]}
      </span>
    </p>
  );
}

function scoreInTeamOrder(
  match: BracketMatchResponse,
  teams: readonly BracketTeamResponse[],
): string {
  const left = shownGoals(match, teams[0]?.team_id);
  const right = shownGoals(match, teams[1]?.team_id);
  return `${formatGoal(left)} : ${formatGoal(right)}`;
}

function shownGoals(
  match: BracketMatchResponse,
  teamId: number | undefined,
): number | null {
  if (!match.is_played || teamId === undefined) {
    return null;
  }
  if (usesExtraTimeScore(match)) {
    return goalsOnSide(
      match,
      teamId,
      match.home_extra_time_goals,
      match.away_extra_time_goals,
    );
  }
  return goalsOnSide(match, teamId, match.home_goals, match.away_goals);
}

function usesExtraTimeScore(match: BracketMatchResponse): boolean {
  const decided = match.decided_by === DECIDED_EXTRA_TIME || match.decided_by === DECIDED_PENALTIES;
  if (!decided) {
    return false;
  }
  return match.home_extra_time_goals !== null && match.away_extra_time_goals !== null;
}

function goalsOnSide(
  match: BracketMatchResponse,
  teamId: number,
  home: number | null,
  away: number | null,
): number | null {
  if (match.home_team_id === teamId) {
    return home;
  }
  if (match.away_team_id === teamId) {
    return away;
  }
  return null;
}

function formatGoal(value: number | null): string {
  if (value === null) {
    return "–";
  }
  return String(value);
}

function decisionNote(
  match: BracketMatchResponse,
  teams: readonly BracketTeamResponse[],
): string | null {
  if (match.decided_by === DECIDED_EXTRA_TIME || match.decided_by === DECIDED_OVERTIME) {
    return "po dogrywce";
  }
  if (match.decided_by === DECIDED_PENALTIES || match.decided_by === DECIDED_SHOOTOUT) {
    return penaltyNote(match, teams);
  }
  return null;
}

function penaltyNote(
  match: BracketMatchResponse,
  teams: readonly BracketTeamResponse[],
): string {
  const left = penaltyOnTeam(match, teams[0]?.team_id);
  const right = penaltyOnTeam(match, teams[1]?.team_id);
  if (left !== null && right !== null) {
    return `karne ${left} : ${right}`;
  }
  if (match.home_penalty_goals === null || match.away_penalty_goals === null) {
    return "karne";
  }
  return `karne ${match.home_penalty_goals} : ${match.away_penalty_goals}`;
}

function penaltyOnTeam(
  match: BracketMatchResponse,
  teamId: number | undefined,
): number | null {
  if (teamId === undefined) {
    return null;
  }
  return goalsOnSide(
    match,
    teamId,
    match.home_penalty_goals,
    match.away_penalty_goals,
  );
}
