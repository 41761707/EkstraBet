import Link from "next/link";
import { notFound, redirect, unstable_rethrow } from "next/navigation";
import { ExpandableSection } from "@/components/ExpandableSection";
import { KnockoutBracket } from "@/components/leagues/KnockoutBracket";
import { LeagueCharacteristicsSection } from "@/components/leagues/LeagueCharacteristicsSection";
import { LeagueHeader } from "@/components/leagues/LeagueHeader";
import { LeaguePlayerScoringSection } from "@/components/leagues/LeaguePlayerScoringSection";
import { LeagueRatingProgressSection } from "@/components/leagues/LeagueRatingProgressSection";
import { LeagueRoundSelector } from "@/components/leagues/LeagueRoundSelector";
import { LeagueTournamentSelector } from "@/components/leagues/LeagueTournamentSelector";
import { LeagueStandingsSection } from "@/components/leagues/LeagueStandingsSection";
import { LeagueTeamComparisonsSection } from "@/components/leagues/LeagueTeamComparisonsSection";
import { ProjectedSeasonStandingsSection } from "@/components/leagues/ProjectedSeasonStandingsSection";
import { MatchList } from "@/components/MatchList";
import { SportLeaguePage } from "@/components/sport-leagues/SportLeaguePage";
import { StatusMessage } from "@/components/StatusMessage";
import { ScopedPredictionStatsSection } from "@/components/stats/ScopedPredictionStatsSection";
import {
  ApiError,
  getLeagueBracket,
  getLeagueCharacteristics,
  getLeagueDetails,
  getLeagueMatches,
  getLeagueRounds,
  getLeagueStandings,
  getLeagueTournaments,
  resolveLeagueId,
} from "@/lib/api";
import { leaguePath } from "@/lib/leaguePaths";
import type {
  LeagueRound,
  LeagueTournament,
  LeagueTournamentKey,
  OuBttsStandingRow,
  TraditionalStandingRow,
} from "@/types/api";
import { BASKETBALL_SPORT_ID, FOOTBALL_SPORT_ID, HOCKEY_SPORT_ID } from "@/types/api";

export const dynamic = "force-dynamic";

interface LeaguePageProps {
  params: Promise<{ leagueId: string }>;
  searchParams: Promise<Record<string, string | undefined>>;
}

function pickSeasonId(
  seasons: { season_id: number }[],
  currentSeasonId: number | null,
  requestedSeasonId?: string,
): number | null {
  if (requestedSeasonId) {
    const parsed = Number(requestedSeasonId);
    if (
      Number.isInteger(parsed) &&
      parsed > 0 &&
      seasons.some((season) => season.season_id === parsed)
    ) {
      return parsed;
    }
  }

  if (
    currentSeasonId &&
    seasons.some((season) => season.season_id === currentSeasonId)
  ) {
    return currentSeasonId;
  }

  return seasons[0]?.season_id ?? null;
}

function roundsOutsideBracket(
  rounds: LeagueRound[],
  consumedRoundNumbers: readonly number[],
): LeagueRound[] {
  // Rundy narysowane na drabince nie zostają pigułkami.
  const consumed = new Set(consumedRoundNumbers);
  return rounds.filter((round) => !consumed.has(round.round_number));
}

function pickTournament(
  tournaments: LeagueTournament[],
  defaultTournament: LeagueTournamentKey | null,
  requestedTournament?: string,
): LeagueTournamentKey | undefined {
  if (tournaments.length === 0) {
    return undefined;
  }

  if (requestedTournament === "apertura" || requestedTournament === "clausura") {
    const requested = tournaments.find(
      (tournament) => tournament.key === requestedTournament,
    );
    if (requested) {
      return requested.key;
    }
  }

  return defaultTournament ?? tournaments[0]?.key;
}

function pickRoundNumber(
  rounds: LeagueRound[],
  requestedRound?: string,
): number | null {
  if (rounds.length === 0) {
    return null;
  }

  if (requestedRound) {
    const parsed = Number(requestedRound);
    if (
      Number.isInteger(parsed) &&
      rounds.some((round) => round.round_number === parsed)
    ) {
      return parsed;
    }
  }

  return rounds[0]?.round_number ?? null;
}

function selectedRoundLabel(
  rounds: LeagueRound[],
  roundNumber: number | null,
): string {
  if (roundNumber === null) {
    return "";
  }
  return (
    rounds.find((round) => round.round_number === roundNumber)?.round_label ??
    String(roundNumber)
  );
}

export default async function LeaguePage({
  params,
  searchParams,
}: LeaguePageProps) {
  const { leagueId } = await params;
  const resolvedSearchParams = await searchParams;
  const {
    season_id: seasonIdParam,
    round: roundParam,
    tournament: tournamentParam,
  } = resolvedSearchParams;

  let resolvedId: number | null;
  try {
    resolvedId = await resolveLeagueId(leagueId);
  } catch (error) {
    const message =
      error instanceof ApiError
        ? error.message
        : "Nie udało się rozpoznać identyfikatora ligi.";

    return (
      <StatusMessage
        variant="error"
        title="Nie udało się załadować ligi"
        message={message}
      />
    );
  }

  if (!resolvedId) {
    notFound();
  }

  try {
    const league = await getLeagueDetails(resolvedId);

    if (
      league.sport_id === HOCKEY_SPORT_ID
      || league.sport_id === BASKETBALL_SPORT_ID
    ) {
      return (
        <SportLeaguePage
          league={league}
          searchParams={resolvedSearchParams}
        />
      );
    }

    const selectedSeasonId = pickSeasonId(
      league.seasons,
      league.current_season_id,
      seasonIdParam,
    );

    if (!selectedSeasonId) {
      return (
        <div className="space-y-6">
          <LeagueHeader
            name={league.name}
            countryEmoji={league.country_emoji}
            countryName={league.country_name}
            sportName={league.sport_name}
            lastUpdate={league.last_update}
          />
          <StatusMessage
            variant="empty"
            title="Brak sezonów"
            message="Ta liga nie ma jeszcze sezonów z meczami."
          />
        </div>
      );
    }

    const tournamentsResponse = await getLeagueTournaments(
      league.id,
      selectedSeasonId,
    );
    const selectedTournament = pickTournament(
      tournamentsResponse.tournaments,
      tournamentsResponse.default_tournament,
      tournamentParam,
    );
    if (selectedTournament && tournamentParam !== selectedTournament) {
      redirect(
        leaguePath(league.slug, {
          season_id: selectedSeasonId,
          tournament: selectedTournament,
          round: roundParam,
        }),
      );
    }

    const [roundsResponse, bracketResponse] = await Promise.all([
      getLeagueRounds(league.id, selectedSeasonId, selectedTournament),
      getLeagueBracket(league.id, selectedSeasonId, selectedTournament),
    ]);
    const visibleRounds = roundsOutsideBracket(
      roundsResponse.rounds,
      bracketResponse.consumed_round_numbers,
    );
    const selectedRound = pickRoundNumber(visibleRounds, roundParam);

    const [
      matchesResponse,
      overallStandings,
      homeStandings,
      awayStandings,
      ouBttsStandings,
      characteristicsResult,
    ] = await Promise.all([
      selectedRound !== null
        ? getLeagueMatches(
            league.id,
            selectedSeasonId,
            selectedRound,
            selectedTournament,
          )
        : Promise.resolve({
            matches: [],
            total_count: 0,
            league_id: league.id,
            season_id: selectedSeasonId,
          }),
      getLeagueStandings(
        league.id,
        selectedSeasonId,
        "overall",
        selectedTournament,
      ),
      getLeagueStandings(league.id, selectedSeasonId, "home", selectedTournament),
      getLeagueStandings(league.id, selectedSeasonId, "away", selectedTournament),
      getLeagueStandings(
        league.id,
        selectedSeasonId,
        "ou_btts",
        selectedTournament,
      ),
      getLeagueCharacteristics(
        league.id,
        selectedSeasonId,
        selectedTournament,
      ).catch(() => null),
    ]);

    const overall = overallStandings.standings as TraditionalStandingRow[];
    const home = homeStandings.standings as TraditionalStandingRow[];
    const away = awayStandings.standings as TraditionalStandingRow[];
    const ouBtts = ouBttsStandings.standings as OuBttsStandingRow[];
    const roundLabel = selectedRoundLabel(visibleRounds, selectedRound);
    const selectedSeasonYears =
      league.seasons.find((season) => season.season_id === selectedSeasonId)
        ?.years ?? "";
    const predictionStatsDescription =
      `Podsumowanie predykcji dla ligi ${league.name} ` +
      `w sezonie ${selectedSeasonYears}`;

    return (
      <div className="space-y-8">
        <LeagueHeader
          name={league.name}
          countryEmoji={league.country_emoji}
          countryName={league.country_name}
          sportName={league.sport_name}
          lastUpdate={league.last_update}
        />

        <section className="space-y-3">
          <h2 className="text-lg font-semibold text-text">Sezon</h2>
          <div className="flex flex-wrap gap-2">
            {league.seasons.map((season) => {
              const isActive = season.season_id === selectedSeasonId;
              return (
                <Link
                  key={season.season_id}
                  href={leaguePath(league.slug, {
                    season_id: season.season_id,
                  })}
                  scroll={false}
                  className={`rounded-full px-3 py-1.5 text-sm transition ${
                    isActive
                      ? "bg-accent text-on-accent"
                      : "bg-surface text-muted hover:bg-surface-muted hover:text-text"
                  }`}
                >
                  {season.years}
                  <span className="ml-1 text-xs opacity-75">
                    ({season.match_count})
                  </span>
                </Link>
              );
            })}
          </div>
        </section>

        {selectedTournament ? (
          <LeagueTournamentSelector
            leagueSlug={league.slug}
            seasonId={selectedSeasonId}
            tournaments={tournamentsResponse.tournaments}
            selectedTournament={selectedTournament}
          />
        ) : null}

        <KnockoutBracket
          brackets={bracketResponse.brackets}
          leagueId={league.id}
          seasonId={selectedSeasonId}
        />

        {selectedRound !== null ? (
          <LeagueRoundSelector
            leagueSlug={league.slug}
            seasonId={selectedSeasonId}
            rounds={visibleRounds}
            selectedRound={selectedRound}
            tournament={selectedTournament}
          />
        ) : null}

        <div className="space-y-4">
          {selectedRound !== null ? (
            <ExpandableSection
              title={`Terminarz — kolejka ${roundLabel}`}
              defaultOpen
            >
              <div className="space-y-4">
                <p className="text-sm text-muted">
                  {matchesResponse.total_count} mecz
                  {matchesResponse.total_count === 1 ? "" : "ów"}
                </p>
                {matchesResponse.matches.length === 0 ? (
                  <StatusMessage
                    variant="empty"
                    title="Brak meczów"
                    message="W wybranej kolejce nie ma zaplanowanych meczów."
                  />
                ) : (
                  <MatchList
                    matches={matchesResponse.matches}
                    seasonId={selectedSeasonId}
                    leagueId={league.id}
                    hideRoundColumn
                  />
                )}
              </div>
            </ExpandableSection>
          ) : null}

          <ExpandableSection title="Tabele ligowe">
            <LeagueStandingsSection
              overall={overall}
              home={home}
              away={away}
              ouBtts={ouBtts}
              seasonId={selectedSeasonId}
              leagueId={league.id}
              zones={overallStandings.zones ?? []}
              embedded
            />
          </ExpandableSection>

          {league.has_player_stats ? (
            <LeaguePlayerScoringSection
              key={selectedSeasonId}
              leagueId={league.id}
              seasonId={selectedSeasonId}
              sportId={FOOTBALL_SPORT_ID}
            />
          ) : null}

          <ProjectedSeasonStandingsSection
            leagueId={league.id}
            seasonId={selectedSeasonId}
            zones={overallStandings.zones ?? []}
          />

          {characteristicsResult ? (
            <>
              <LeagueCharacteristicsSection
                characteristics={characteristicsResult}
                leagueName={league.name}
              />
              <LeagueTeamComparisonsSection
                characteristics={characteristicsResult}
                ouBtts={ouBtts}
                homeStandings={home}
                awayStandings={away}
              />
            </>
          ) : (
            <ExpandableSection title="Statystyki ligowe">
              <StatusMessage
                variant="empty"
                title="Brak statystyk ligowych"
                message="Statystyki pojawią się po rozegraniu pierwszych meczów sezonu."
              />
            </ExpandableSection>
          )}

          <ScopedPredictionStatsSection
            leagueId={league.id}
            seasonId={selectedSeasonId}
            heading="Statystyki predykcji"
            description={predictionStatsDescription}
          />

          <LeagueRatingProgressSection
            key={selectedSeasonId}
            leagueId={league.id}
            seasonId={selectedSeasonId}
          />
        </div>
      </div>
    );
  } catch (error) {
    unstable_rethrow(error);
    if (error instanceof ApiError && error.status === 404) {
      notFound();
    }

    const message =
      error instanceof ApiError
        ? error.message
        : "Nie udało się załadować danych ligi z API.";

    return (
      <StatusMessage
        variant="error"
        title="Nie udało się załadować ligi"
        message={message}
      />
    );
  }
}
