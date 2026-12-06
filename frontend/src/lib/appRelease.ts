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
  version: "1.8.0",
  heading: "EkstraBet 1.8.0 - Sezon 1",
  releaseDate: "06.12.2026",
  character:
    "Wydanie funkcjonalne - drabinka pucharowa, klasyfikacja " +
    "strzelców i asystentów oraz modele piłkarskie V3 i Poisson V2",
  changes: [
    "[EB-44A] Role mistrza i pretendenta w rodzinach modeli " +
      "piłkarskich. Pretendent zapisuje cień do " +
      "`model_shadow_predictions`, mistrz publikuje predykcje. " +
      "Porównanie, raport cienia i awans idą komendami CLI " +
      "(`compare-models`, `shadow-report`, `model-lineup`, " +
      "`promote-model`). Podgląd na `/predictions/simulate` czyta " +
      "config mistrza z bazy.",
    "[EB-44B] Nowe cechy piłkarskie (średnie ligowe, sezon drużyny, " +
      "tabela, zmęczenie, embedding ligi), normalizacja sekwencji, " +
      "maska xG oraz pretendenci LSTM V3 wyniku i BTTS.",
    "[EB-44C] Poisson V2 z kotwicą ligową, korekta Dixon-Coles i " +
      "reguła remisu dobierana na oknie kalibracji. Rynki 1X2, BTTS " +
      "i over/under liczone z jednej macierzy wyników.",
    "[EB-45] Drabinka pucharowa na `/leagues/<league_id>/` (piłka " +
      "oraz faza play-off NHL i NBA): pary, dwumecze, serie, wolny " +
      "los i mecz o 3. miejsce.",
    "[EB-46] Ekspander „Klasyfikacja zawodników” na " +
      "`/leagues/<league_id>/`: strzelcy, asystenci i punkty " +
      "kanadyjskie. Piłka w ligach ze statystykami zawodników, " +
      "hokej na stronie NHL.",
    "[SZP-400] Migracja `V004`: status rodziny modelu (`champion`, " +
      "`challenger`, `retired`) oraz tabela " +
      "`model_shadow_predictions`.",
    "[SZP-402] Moduł ról modeli: mistrz, pretendent i model " +
      "wycofany w rodzinie zdarzeń.",
    "[SZP-403] Zapis predykcji: mistrz do `predictions`, pretendent " +
      "tylko do `model_shadow_predictions`.",
    "[SZP-404] Rejestr configów i skład modeli biorący role mistrza " +
      "i pretendenta.",
    "[SZP-405] `predict-batch` i `predict-pair` z flagą " +
      "`--auto-models` oraz odświeżony skrypt " +
      "`models/scripts/run_future_events.bat`.",
    "[SZP-406] Split treningu po datach i rozszerzony payload " +
      "batcha sekwencji.",
    "[SZP-407] Metryki oceny modeli w pipeline ewaluacji.",
    "[SZP-408] Segmenty lig i zestawienie metryk per liga.",
    "[SZP-409] Odniesienie oceny modeli do kursu rynkowego.",
    "[SZP-410] Komenda CLI `compare-models` oraz spec bramki " +
      "offline.",
    "[SZP-411] Bramka awansu offline według spisanych kryteriów.",
    "[SZP-412] Komenda CLI `shadow-report` — raport predykcji " +
      "cienia pretendenta.",
    "[SZP-413] Komendy CLI `model-lineup` i `promote-model`.",
    "[SZP-414] Podgląd symulacji na `/predictions/simulate` czyta " +
      "config mistrza z bazy.",
    "[SZP-415] Dokumentacja ról modeli (`models/README.md`, " +
      "`db_documentation/db_documentation.md`) i raport bramki " +
      "offline.",
    "[SZP-416] Pola opt-in w configu i wspólne składanie wejść " +
      "modelu.",
    "[SZP-417] Warstwa normalizacji sekwencji w sieciach LSTM i " +
      "Poisson.",
    "[SZP-418] Maska xG w sekwencji, żeby brakujące xG nie " +
      "wchodziło jako zero.",
    "[SZP-419] Nowe kolumny sekwencji: ELO rywala przed meczem, " +
      "czyste konto i mecz bez gola.",
    "[SZP-420] FootballContextState — ligowe średnie sezonowe " +
      "ściągane do historii.",
    "[SZP-421] FootballContextState — sezon drużyny: czyste konta, " +
      "mecze bez gola, remisy i beniaminek.",
    "[SZP-422] FootballContextState — pozycja w tabeli, punkty na " +
      "mecz, zmęczenie i różnica ELO.",
    "[SZP-423] Podpięcie kontekstu do treningu i predykcji oraz " +
      "test zgodności obu ścieżek.",
    "[SZP-424] Embedding ligi ze słownikiem zapisanym w artefakcie " +
      "modelu.",
    "[SZP-425] Waga świeżości próbek w treningu.",
    "[SZP-426] Kalibracja temperaturą (i isotonic dla BTTS) na " +
      "oknie kalibracji.",
    "[SZP-427] Configi kontrolne V2, pretendenci " +
      "`FOOTBALL_RESULT_V3` i `FOOTBALL_BTTS_V3` oraz wpisy w " +
      "rejestrze.",
    "[SZP-428] Trening kontrolnych i V3, raport bramki offline, " +
      "refit i rejestracja pretendentów.",
    "[SZP-429] Pełna macierz wyników oraz rynki 1X2, BTTS i " +
      "over/under liczone z tej macierzy.",
    "[SZP-430] Korekta Dixon-Coles nakładana na macierz wyników.",
    "[SZP-431] Sieć Poisson V2 z kotwicą ligową lambdy.",
    "[SZP-432] Dopasowanie rho Dixon-Coles na oknie kalibracji i " +
      "zapis w artefakcie.",
    "[SZP-433] Predyktor macierzy Dixon-Coles i rodziny pochodne " +
      "(wynik, BTTS) z configu.",
    "[SZP-434] Reguła decyzyjna remisu: remis, gdy jego " +
      "prawdopodobieństwo przekracza próg, a obie strony są blisko.",
    "[SZP-435] Komenda CLI `tune-draw-rule` dobierająca próg remisu " +
      "na oknie kalibracji.",
    "[SZP-436] `compare-models` uwzględnia rodziny pochodne " +
      "Poissona i regułę remisu w raporcie.",
    "[SZP-437] Configi Poisson V2 i podgląd na " +
      "`/predictions/simulate` z mistrzem rodziny pochodnej.",
    "[SZP-438] Wspólna bramka offline, refit, raport cienia i " +
      "decyzja o awansie pretendentów EB-44.",
    "[SZP-439] Mapa numeracji rund i faz drabinki pucharowej.",
    "[SZP-440] Składanie par meczów pucharowych w dwumecze.",
    "[SZP-441] Rozstrzyganie zwycięzcy meczu i dwumeczu.",
    "[SZP-442] Zwycięzca serii play-off w hokeju i koszykówce.",
    "[SZP-443] Łączenie par w drzewo drabinki.",
    "[SZP-444] Wolny los: drużyna bez pary w rundzie przechodzi " +
      "dalej.",
    "[SZP-445] Wyznaczenie ścieżki do finału i kolejności kolumn " +
      "drabinki.",
    "[SZP-446] Odczyt meczów i złożenie odpowiedzi serwisu " +
      "drabinki.",
    "[SZP-447] Endpoint drabinki `GET /leagues/{league_id}/bracket`.",
    "[SZP-448] Typy i klient HTTP drabinki na froncie.",
    "[SZP-449] Geometria kolumn drabinki: karty, łączniki i mecz o " +
      "3. miejsce.",
    "[SZP-459] Komponent drabinki: karty par i łączniki między " +
      "rundami.",
    "[SZP-460] Drabinka na stronie ligi piłkarskiej " +
      "`/leagues/<league_id>/`.",
    "[SZP-461] Drabinka w fazie play-off na stronie ligi NHL i NBA " +
      "(`/leagues/<league_id>/`).",
    "[TECH] Pasek historii zwycięstwa gospodarzy i gości w kąciku " +
      "bukmacherskim (`/bets`) pokazuje różnicę bramek.",
    "[TECH] Boxscore zawodników piłkarskich na " +
      "`/matches/<match_id>/` w układzie jak w hokeju: zakładki " +
      "drużyn, sortowanie kolumn i osobna tabela bramkarzy.",
  ],
};

export function getAppReleaseTitle(release: AppRelease = APP_RELEASE): string {
  return `Wersja: ${release.version}`;
}
