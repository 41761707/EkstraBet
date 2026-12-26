import Link from "next/link";
import { notFound } from "next/navigation";
import { ExpandableSection } from "@/components/ExpandableSection";
import { MatchCard } from "@/components/MatchCard";
import { StatusMessage } from "@/components/StatusMessage";
import { ScopedPredictionStatsSection } from "@/components/stats/ScopedPredictionStatsSection";
import { FootballTeamPeriodSelector } from "@/components/teams/FootballTeamPeriodSelector";
import { HockeyTeamRosterSection } from "@/components/teams/HockeyTeamRosterSection";
import { TeamSeasonChartsSection } from "@/components/teams/TeamSeasonChartsSection";
import { TeamSportSeasonChartsSection } from "@/components/teams/TeamSportSeasonChartsSection";
import {
  teamHeadToHeadEmptyCopy,
  teamHeadToHeadSectionTitle,
  teamSeasonChartsEmptyCopy,
} from "@/components/teams/teamSeasonChartsPeriod";
import { TeamSplitStatsTable } from "@/components/TeamSplitStatsTable";
import {
  ApiError,
  getHockeyTeamRoster,
  getLeagueDetails,
  getTeamProfile,
} from "@/lib/api";
import { leaguePath } from "@/lib/leaguePaths";
import {
  buildTeamQuery,
  parseFootballMatchPeriod,
} from "@/lib/teamProfileParams";
import {
  BASKETBALL_SPORT_ID,
  FOOTBALL_SPORT_ID,
  HOCKEY_SPORT_ID,
  type FootballMatchPeriod,
  type HeadToHeadSummary,
  type HockeyTeamRoster,
} from "@/types/api";

interface TeamPageProps {
  params: Promise<{ teamId: string }>;
  searchParams: Promise<{
    season_id?: string;
    league_id?: string;
    opponent_id?: string;
    limit?: string;
    match_period?: string;
  }>;
}

function parsePositiveInt(value: string | undefined): number | null {
  if (!value) {
    return null;
  }
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed <= 0) {
    return null;
  }
  return parsed;
}

function pickSeasonId(
  seasons: { season_id: number }[],
  currentSeasonId: number | null,
  requestedSeasonId?: string,
): number | null {
  const parsed = parsePositiveInt(requestedSeasonId);
  if (parsed && seasons.some((season) => season.season_id === parsed)) {
    return parsed;
  }

  if (
    currentSeasonId &&
    seasons.some((season) => season.season_id === currentSeasonId)
  ) {
    return currentSeasonId;
  }

  return seasons[0]?.season_id ?? null;
}

export default async function TeamPage({
  params,
  searchParams,
}: TeamPageProps) {
  const { teamId: teamIdParam } = await params;
  const {
    season_id: seasonIdParam,
    league_id: leagueIdParam,
    opponent_id: opponentIdParam,
    limit: limitParam,
    match_period: matchPeriodParam,
  } = await searchParams;

  const teamId = parsePositiveInt(teamIdParam);
  if (!teamId) {
    notFound();
  }

  const leagueId = parsePositiveInt(leagueIdParam);
  const opponentId = parsePositiveInt(opponentIdParam);
  const h2hLimit = parsePositiveInt(limitParam) ?? 5;
  const matchPeriod = parseFootballMatchPeriod(matchPeriodParam);

  let selectedSeasonId = parsePositiveInt(seasonIdParam);
  let leagueSlug: string | null = null;
  let leagueName: string | null = null;
  let leagueSeasons: { season_id: number; years: string }[] = [];

  if (leagueId) {
    try {
      const league = await getLeagueDetails(leagueId);
      leagueSlug = league.slug;
      leagueName = league.name;
      leagueSeasons = league.seasons;
      if (!selectedSeasonId) {
        selectedSeasonId = pickSeasonId(
          league.seasons,
          league.current_season_id,
          seasonIdParam,
        );
      }
    } catch (error) {
      if (error instanceof ApiError && error.status === 404) {
        notFound();
      }
      throw error;
    }
  }

  if (!selectedSeasonId) {
    return (
      <StatusMessage
        variant="empty"
        title="Wymagany sezon"
        message="Otwórz tę drużynę ze strony ligi albo dodaj season_id i league_id do adresu URL."
      />
    );
  }

  try {
    const profile = await getTeamProfile(teamId, {
      seasonId: selectedSeasonId,
      leagueId: leagueId ?? undefined,
      limit: opponentId ? h2hLimit : undefined,
      opponentId: opponentId ?? undefined,
      matchPeriod,
    });

    const queryBase = {
      seasonId: selectedSeasonId,
      leagueId: leagueId ?? profile.league_id ?? undefined,
    };
    const sportId = profile.team.sport_id;
    const isFootballTeam = sportId === FOOTBALL_SPORT_ID;
    const analysisPeriod = profile.analysis_period ?? matchPeriod;
    const hasEmptyPeriodSample =
      isFootballTeam &&
      analysisPeriod !== "full" &&
      profile.season_matches.length === 0;
    const periodEmptyCopy = hasEmptyPeriodSample
      ? teamSeasonChartsEmptyCopy(analysisPeriod)
      : null;
    const isSportLeagueTeam =
      sportId === HOCKEY_SPORT_ID || sportId === BASKETBALL_SPORT_ID;
    const selectedSeasonYears =
      leagueSeasons.find((season) => season.season_id === selectedSeasonId)
        ?.years ?? "";
    const predictionStatsDescription =
      `Podsumowanie predykcji dla drużyny ${profile.team.name}` +
      (selectedSeasonYears ? ` w sezonie ${selectedSeasonYears}` : "");
    const hockeyRoster =
      sportId === HOCKEY_SPORT_ID
        ? await loadOptionalHockeyRoster(teamId, selectedSeasonId)
        : null;

    return (
      <div className="space-y-8">
        <section className="space-y-2">
          <div className="flex flex-wrap items-center gap-2 text-sm text-accent-text">
            <Link href="/" className="transition hover:text-accent-text-hover">
              Ligi
            </Link>
            {leagueId && leagueSlug ? (
              <>
                <span className="text-subtle">/</span>
                <Link
                  href={leaguePath(leagueSlug, {
                    season_id: selectedSeasonId,
                  })}
                  className="transition hover:text-accent-text-hover"
                >
                  {leagueName}
                </Link>
              </>
            ) : null}
          </div>
          <h1 className="text-3xl font-bold text-text">
            {profile.team.country_emoji ? `${profile.team.country_emoji} ` : ""}
            {profile.team.name}
          </h1>
          <p className="text-muted">
            {[profile.team.country_name, profile.team.sport_name]
              .filter(Boolean)
              .join(" · ")}
          </p>
        </section>

        <div className="space-y-4">
          {leagueSeasons.length > 0 ? (
            <ExpandableSection title="Sezon" defaultOpen>
              <div className="flex flex-wrap gap-2">
                {leagueSeasons.map((season) => {
                  const isActive = season.season_id === selectedSeasonId;
                  const query = buildTeamQuery({
                    seasonId: season.season_id,
                    leagueId: leagueId ?? undefined,
                    opponentId: opponentId ?? undefined,
                    limit: opponentId ? h2hLimit : undefined,
                    matchPeriod: isFootballTeam ? matchPeriod : undefined,
                  });
                  return (
                    <Link
                      key={season.season_id}
                      href={`/teams/${teamId}?${query}`}
                      className={`rounded-full px-3 py-1.5 text-sm transition ${
                        isActive
                          ? "bg-accent text-on-accent"
                          : "bg-surface text-muted hover:bg-surface-muted hover:text-text"
                      }`}
                    >
                      {season.years}
                    </Link>
                  );
                })}
              </div>
            </ExpandableSection>
          ) : null}

          {hockeyRoster ? (
            <HockeyTeamRosterSection
              roster={hockeyRoster.roster}
              errorMessage={hockeyRoster.errorMessage}
            />
          ) : null}

          {isFootballTeam ? (
            <FootballTeamPeriodSelector
              teamId={teamId}
              selectedPeriod={analysisPeriod}
              query={{
                seasonId: selectedSeasonId,
                leagueId: queryBase.leagueId,
                opponentId: opponentId ?? undefined,
                limit: opponentId ? h2hLimit : undefined,
              }}
            />
          ) : null}

          <ExpandableSection title="Statystyki sezonowe" defaultOpen>
            {periodEmptyCopy ? (
              <StatusMessage
                variant="empty"
                title={periodEmptyCopy.title}
                message={periodEmptyCopy.message}
              />
            ) : (
              <TeamSplitStatsTable
                overall={profile.overall_stats}
                home={profile.home_stats}
                away={profile.away_stats}
                variant={sportId === HOCKEY_SPORT_ID ? "hockey" : "football"}
              />
            )}
          </ExpandableSection>

          {isSportLeagueTeam && queryBase.leagueId ? (
            <TeamSportSeasonChartsSection
              key={`${teamId}-${selectedSeasonId}-sport`}
              leagueId={queryBase.leagueId}
              teamId={teamId}
              teamName={profile.team.name}
              sportId={sportId!}
              seasonId={selectedSeasonId}
            />
          ) : isSportLeagueTeam ? (
            <StatusMessage
              variant="info"
              title="Wybierz ligę"
              message="Otwórz drużynę ze strony ligi NHL lub NBA, aby zobaczyć wykresy sezonowe."
            />
          ) : (
            <TeamSeasonChartsSection
              key={`${teamId}-${selectedSeasonId}-${analysisPeriod}`}
              teamId={teamId}
              teamName={profile.team.name}
              seasonId={selectedSeasonId}
              leagueId={queryBase.leagueId}
              seasonMatches={profile.season_matches}
              recentMatches={profile.recent_matches}
              analysisPeriod={analysisPeriod}
            />
          )}

          {!isSportLeagueTeam && queryBase.leagueId ? (
            <ScopedPredictionStatsSection
              leagueId={queryBase.leagueId}
              seasonId={selectedSeasonId}
              teamId={teamId}
              heading="Statystyki predykcji"
              description={predictionStatsDescription}
            />
          ) : null}

          {profile.head_to_head ? (
            <TeamHeadToHeadSection
              teamId={teamId}
              opponentId={profile.head_to_head.opponent_id}
              headToHead={profile.head_to_head}
              analysisPeriod={analysisPeriod}
              sportId={sportId}
              seasonId={selectedSeasonId}
              leagueId={queryBase.leagueId}
            />
          ) : null}
        </div>
      </div>
    );
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      notFound();
    }

    const message =
      error instanceof ApiError
        ? error.message
        : "Nie udało się załadować profilu drużyny z API.";

    return (
      <StatusMessage
        variant="error"
        title="Nie udało się załadować drużyny"
        message={message}
      />
    );
  }
}

async function loadOptionalHockeyRoster(
  teamId: number,
  seasonId: number,
): Promise<{
  roster: HockeyTeamRoster | null;
  errorMessage: string | null;
}> {
  try {
    return {
      roster: await getHockeyTeamRoster(teamId, seasonId),
      errorMessage: null,
    };
  } catch (error) {
    const message =
      error instanceof ApiError
        ? error.message
        : "Nie udało się załadować składu drużyny.";
    return { roster: null, errorMessage: message };
  }
}

interface TeamHeadToHeadSectionProps {
  teamId: number;
  opponentId: number;
  headToHead: HeadToHeadSummary;
  analysisPeriod: FootballMatchPeriod;
  sportId: number | null;
  seasonId: number;
  leagueId?: number;
}

function TeamHeadToHeadSection({
  teamId,
  opponentId,
  headToHead,
  analysisPeriod,
  sportId,
  seasonId,
  leagueId,
}: TeamHeadToHeadSectionProps) {
  const emptyCopy = teamHeadToHeadEmptyCopy(analysisPeriod);

  return (
    <ExpandableSection
      title={teamHeadToHeadSectionTitle(opponentId, analysisPeriod)}
    >
      <div className="space-y-4">
        {headToHead.played > 0 ? (
          <div className="grid gap-3 rounded-xl border border-border bg-surface p-4 sm:grid-cols-2 lg:grid-cols-4">
            <H2HStat label="Rozegrane" value={headToHead.played} />
            <H2HStat
              label="Bilans"
              value={`${headToHead.wins}Z ${headToHead.draws}R ${headToHead.losses}P`}
            />
            <H2HStat
              label="Bramki"
              value={`${headToHead.goals_for}:${headToHead.goals_conceded}`}
            />
            {sportId !== HOCKEY_SPORT_ID ? (
              <H2HStat
                label="BTTS"
                value={`${headToHead.btts_percentage.toFixed(1)}%`}
              />
            ) : null}
          </div>
        ) : null}
        {headToHead.meetings.length > 0 ? (
          <div className="grid gap-3">
            {headToHead.meetings.map((match) => (
              <MatchCard
                key={match.id}
                match={match}
                highlightTeamId={teamId}
                seasonId={seasonId}
                leagueId={leagueId}
              />
            ))}
          </div>
        ) : (
          <StatusMessage
            variant="empty"
            title={emptyCopy.title}
            message={emptyCopy.message}
          />
        )}
      </div>
    </ExpandableSection>
  );
}

interface H2HStatProps {
  label: string;
  value: string | number;
}

function H2HStat({ label, value }: H2HStatProps) {
  return (
    <div>
      <p className="text-xs uppercase tracking-wide text-subtle">{label}</p>
      <p className="mt-1 text-lg font-semibold text-text">{value}</p>
    </div>
  );
}
