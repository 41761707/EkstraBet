import Link from "next/link";
import { notFound } from "next/navigation";
import {
  buildFootballMatchCard,
  footballMatchCardHistories,
} from "@/components/matches/matchCardModel";
import { MatchDetailTabs } from "@/components/matches/MatchDetailTabs";
import { StatusMessage } from "@/components/StatusMessage";
import {
  ApiError,
  getLeagueDetails,
  getMatchDetails,
} from "@/lib/api";
import { MatchScoreDisplay } from "@/components/MatchScoreDisplay";
import { formatMatchDateTime, formatRoundLabel } from "@/lib/format";
import { leaguePath } from "@/lib/leaguePaths";
import { parseFootballMatchPeriod } from "@/lib/matchPageParams";
import type { FootballMatchPeriod, MatchDetails } from "@/types/api";

interface MatchPageProps {
  params: Promise<{ matchId: string }>;
  searchParams: Promise<{ model_ids?: string; match_period?: string }>;
}

function parsePositiveInt(value: string): number | null {
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed <= 0) {
    return null;
  }
  return parsed;
}

function parseModelIds(value: string | undefined): number[] | undefined {
  if (!value) {
    return undefined;
  }
  const ids = value
    .split(",")
    .map((part) => parsePositiveInt(part.trim()))
    .filter((id): id is number => id !== null);
  return ids.length > 0 ? ids : undefined;
}

export default async function MatchPage({
  params,
  searchParams,
}: MatchPageProps) {
  const { matchId: matchIdParam } = await params;
  const { model_ids: modelIdsParam, match_period: matchPeriodParam } =
    await searchParams;

  const matchId = parsePositiveInt(matchIdParam);
  if (!matchId) {
    notFound();
  }

  const modelIds = parseModelIds(modelIdsParam);
  const matchPeriod = parseFootballMatchPeriod(matchPeriodParam);

  try {
    const match = await getMatchDetails(matchId, modelIds, matchPeriod);
    const analysisPeriod = match.analysis_period ?? matchPeriod;
    // Infografika zostaje pełnomeczowa, tak jak recent_matches w SZP-477.
    const cardMatch =
      analysisPeriod === "full"
        ? match
        : await getMatchDetails(matchId, modelIds);
    const league = await getLeagueDetails(match.league_id);
    const leagueHref = leaguePath(league.slug, { season_id: match.season_id });
    const teamQuery = `season_id=${match.season_id}&league_id=${match.league_id}`;
    const roundLabel = formatRoundLabel(match.round_label);
    return (
      <MatchPageContent
        match={match}
        cardMatch={cardMatch}
        leagueName={league.name}
        leagueHref={leagueHref}
        teamQuery={teamQuery}
        roundLabel={roundLabel}
        modelIdsParam={modelIdsParam}
        analysisPeriod={analysisPeriod}
      />
    );
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      notFound();
    }

    const message =
      error instanceof ApiError
        ? error.message
        : "Nie udało się załadować szczegółów meczu z API.";

    return (
      <StatusMessage
        variant="error"
        title="Nie udało się załadować meczu"
        message={message}
      />
    );
  }
}

interface MatchPageContentProps {
  match: MatchDetails;
  cardMatch: MatchDetails;
  leagueName: string;
  leagueHref: string;
  teamQuery: string;
  roundLabel: string | null;
  modelIdsParam?: string;
  analysisPeriod: FootballMatchPeriod;
}

function MatchPageContent({
  match,
  cardMatch,
  leagueName,
  leagueHref,
  teamQuery,
  roundLabel,
  modelIdsParam,
  analysisPeriod,
}: MatchPageContentProps) {
  const cardHistories = footballMatchCardHistories(
    analysisPeriod,
    match.home_team_history,
    match.away_team_history,
    cardMatch.home_team_history,
    cardMatch.away_team_history,
  );
  const matchCard = buildFootballMatchCard({
    sportId: match.sport_id,
    leagueName,
    gameDate: match.game_date,
    roundLabel: match.round_label,
    homeTeam: match.home_team,
    awayTeam: match.away_team,
    prediction: match.prediction_analysis,
    headToHeadMeetings: cardMatch.head_to_head.meetings,
    homeHistory: cardHistories.homeHistory,
    awayHistory: cardHistories.awayHistory,
  });

  return (
    <div className="space-y-8">
      <section className="space-y-2">
        <div className="flex flex-wrap items-center gap-2 text-sm text-accent-text">
          <Link href="/" className="transition hover:text-accent-text-hover">
            Ligi
          </Link>
          <span className="text-subtle">/</span>
          <Link href={leagueHref} className="transition hover:text-accent-text-hover">
            {leagueName}
          </Link>
        </div>
        <p className="text-sm text-muted">
          {formatMatchDateTime(match.game_date)}
          {roundLabel !== null ? ` · ${roundLabel}` : ""}
        </p>
      </section>

      <section className="rounded-xl border border-border bg-surface p-6">
        <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-4">
          <Link
            href={`/teams/${match.home_team.id}?${teamQuery}`}
            className="text-right text-xl font-semibold text-text transition hover:text-accent-text-hover sm:text-2xl"
          >
            {match.home_team.name}
          </Link>
          <div className="text-center">
            <MatchScoreDisplay match={match} size="lg" />
          </div>
          <Link
            href={`/teams/${match.away_team.id}?${teamQuery}`}
            className="text-xl font-semibold text-text transition hover:text-accent-text-hover sm:text-2xl"
          >
            {match.away_team.name}
          </Link>
        </div>
      </section>

      <MatchDetailTabs
        key={match.id}
        match={match}
        card={matchCard}
        modelIdsParam={modelIdsParam}
        analysisPeriod={analysisPeriod}
      />
    </div>
  );
}
