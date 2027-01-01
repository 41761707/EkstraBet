/**
 * Hardcoded current release shown on the home-page expander.
 * Git tags and patch_notes/ are not available in the frontend Docker image.
 */

export interface AppRelease {
  version: string;
  heading: string;
  releaseDate: string;
  character: string;
  changes: readonly string[];
}

// Przy nowym tagu skopiuj wersję do `version` oraz treść z
// patch_notes/<tag>.md (złączone kontynuacje punktów w jeden string).

export const APP_RELEASE: AppRelease = {
  version: "1.9.0",
  heading: "EkstraBet 1.9.0 - Sezon 1",
  releaseDate: "01.01.2027",
  character:
    "Wydanie funkcjonalne - statystyki połów, składy piłkarskie, " +
    "agenci Single i Double oraz podstrona prywatności",
  changes: [
    "[EB-47] Dziennik zdarzeń scrapperów: migracja `V005` tworzy " +
      "tabelę `scraper_events` i dokumentację schematu. Bez UI i " +
      "bez API.",
    "[EB-48] Statystyki połów piłkarskich na `/matches/<match_id>/` " +
      "i `/teams/<team_id>/`: cały mecz, 1. połowa, 2. połowa i " +
      "dogrywka.",
    "[EB-49] Publiczna podstrona `/prywatnosc` z informacją o " +
      "przetwarzaniu danych. Linki z `/login`, `/first-login` i " +
      "sekcji Kontakt na `/`.",
    "[EB-50] Scalanie zawodników Flashscore z boxscore Opta: " +
      "kolumny minut, oceny, xG i pozycji meczu, kolejka " +
      "niedopasowań oraz aliasy nazw.",
    "[EB-51] Historyczne składy piłkarskie na `/matches/<match_id>/`: " +
      "jedenastka, ławka, zmiany i boisko z szablonów formacji na " +
      "zakładce Składy.",
    "[EB-52] Agenci Single i Double obok AKO: wiele kuponów dnia, " +
      "progi kursu i strona `/o-agentach` z opisem trzech strategii.",
    "[SZP-471] Migracja `V006`: tabela `football_match_half_stats` " +
      "ze statystykami według części meczu.",
    "[SZP-473] Enum okresu, repozytorium i mapper statystyk meczu " +
      "z podziałem na połowy.",
    "[SZP-474] Kontrakt MatchDetails ze statystykami według okresu.",
    "[SZP-475] Przełączniki cały mecz / połowa / dogrywka w " +
      "statystykach pomeczowych na `/matches/<match_id>/`.",
    "[SZP-476] Zapytania historii drużyny według wybranej części " +
      "meczu.",
    "[SZP-477] Propagacja `match_period` przez serwisy i API meczów " +
      "oraz drużyn.",
    "[SZP-478] Wybór okresu na stronie drużyny `/teams/<team_id>/`.",
    "[SZP-479] Wybór okresu w analizie przedmeczowej na " +
      "`/matches/<match_id>/`.",
    "[SZP-483] Publiczna strona `/prywatnosc` i treść informacji " +
      "RODO, dostępna bez logowania.",
    "[SZP-487] Migracje `V007` i `V008`: kolumny Flashscore na " +
      "boxscore Opta, kolejka niedopasowań i aliasy nazw.",
    "[SZP-492] Migracja `V009`: tabele składu meczowego, " +
      "dokumentacja schematu i sync.",
    "[SZP-497] Skład piłkarski w details meczu " +
      "(`/matches/<match_id>/`).",
    "[SZP-498] Boisko z szablonów formacji na zakładce Składy " +
      "`/matches/<match_id>/`.",
    "[SZP-499] Opis starting XI w `models/README.md` jako wejście " +
      "przyszłego LINEUP_V2.",
    "[SZP-500] Konfiguracja agentów AKO, Single i Double oraz " +
      "progów kursu i limitów kuponów dnia.",
    "[SZP-501] Pula kandydatów agentów zawężona do dzisiejszej doby.",
    "[SZP-502] Ograniczenia liczby zdarzeń i iloczynu kursów w " +
      "selektorze agentów.",
    "[SZP-503] Publikacja wielu kuponów jednego dnia bez powtórki " +
      "zdarzenia u jednego agenta.",
    "[SZP-505] Strona `/o-agentach` z opisem trzech strategii " +
      "kuponowych.",
    "[FIX] Rozdzielenie Apertury i Clausury na " +
      "`/leagues/<league_id>/` oraz poprawki rysowania drabinek.",
    "[FIX] Duplikat klucza na wykresach, gdy drużyna gra dwa mecze " +
      "jednego dnia (`/matches/<match_id>/`, `/teams/<team_id>/`, " +
      "`/players`).",
    "[TECH] Skrypty CLI `scripts/generate_day_predictions.py` i " +
      "`scripts/report_day_status.py`: naliczanie brakujących " +
      "predykcji dnia oraz raport stanu wyników, kursów i predykcji.",
  ],
};

export function getAppReleaseTitle(release: AppRelease = APP_RELEASE): string {
  return `Wersja: ${release.version}`;
}
