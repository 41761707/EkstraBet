# OFICJALNA DOKUMENTACJA BAZODANOWA

###### Ostatnia data modyfikacji: 29.12.2026

## Opis struktury bazy

Dokumentacja opisuje schemat MySQL projektu Ekstrabet
Diagram relacji: [`db_erd.mermaid`](db_erd.mermaid).

## Wszystkie tabele w bazie danych

- [BASKETBALL_CURRENT_ROSTER](#basketball_current_roster) (Aktualne składy drużyn koszykarskich)
- [BASKETBALL_MATCH_PLAYER_STATS](#basketball_match_player_stats) (Statystyki graczy w meczu koszykarskim)
- [BASKETBALL_MATCHES_ADD](#basketball_matches_add) (Dodatkowe statystyki meczów koszykarskich)
- [BASKETBALL_MATCH_ROSTERS](#basketball_match_rosters) (Składy drużyn koszykarskich w danym spotkaniu)
- [BETS](#bets) (Wszystkie możliwe do zrealizowania zakłady)
- [BETTING_RECOMMENDATIONS](#betting_recommendations) (Werdykt meta-modelu dla pary predykcja–kurs)
- [BOOKMAKERS](#bookmakers) (Wszyscy bukmacherzy brani pod uwagę w ramach badania)
- [CHAMPIONS_LEAGUE_TYPER_MATCHES](#champions_league_typer_matches) (Opublikowane mecze konkursu Typer LM)
- [CHAMPIONS_LEAGUE_TYPER_PREDICTIONS](#champions_league_typer_predictions) (Bieżące typy 1X2 użytkowników Typera LM)
- [CHAMPIONS_LEAGUE_TYPER_PREDICTION_CHANGES](#champions_league_typer_prediction_changes) (Audyt zmian typów Typera LM)
- [CONFERENCE_DIVISIONS](#conference_divisions) (Dywizje przypisane do konferencji (dotyczy lig północnoamerykańskich))
- [CONFERENCES](#conferences) (Podział lig (głównie północnoamerykańskich) na konferencje)
- [COUNTRIES](#countries) (Kraje, z których pochodzą analizowane ligi)
- [DIVISION_TEAMS](#division_teams) (Przydział drużyn do dywizji)
- [DIVISIONS](#divisions) (Dywizje w ligach północnoamerykańskich)
- [EVENT_FAMILIES](#event_families) (Rodziny typów zdarzeń w systemie)
- [EVENT_FAMILY_MAPPINGS](#event_family_mappings) (Mapowania zdarzeń do rodzin zdarzeń)
- [EVENT_MODEL_FAMILIES](#event_model_families) (Powiązania modeli z rodzinami zdarzeń)
- [EVENTS](#events) (Typy zakładów)
- [FINAL_PREDICTIONS](#final_predictions) (Wskaźniki predykcji ostatecznych)
- [FOOTBALL_MATCH_HALF_STATS](#football_match_half_stats) (Statystyki piłkarskie według części meczu)
- [FOOTBALL_MATCH_LINEUP_PLAYERS](#football_match_lineup_players) (Zawodnicy składu meczowego w piłce nożnej)
- [FOOTBALL_MATCH_LINEUPS](#football_match_lineups) (Formacja i źródło składu drużyny w meczu piłkarskim)
- [FOOTBALL_MATCH_SUBSTITUTIONS](#football_match_substitutions) (Zmiany zawodników w meczu piłkarskim)
- [FOOTBALL_PLAYER_FLASH_UNMATCHED](#football_player_flash_unmatched) (Kolejka niedopasowanych zawodników Flashscore)
- [FOOTBALL_PLAYER_NAME_ALIASES](#football_player_name_aliases) (Ręczne aliasy nazw zawodników)
- [FOOTBALL_PLAYER_STATS](#football_player_stats) (Boxscore meczowy w piłce nożnej)
- [FOOTBALL_POINT_ADJUSTMENTS](#football_point_adjustments) (Korekty punktowe drużyn w lidze i sezonie)
- [FOOTBALL_SPECIAL_ROUND_ADD](#football_special_round_add) (rundy specjalne w piłce - dodatkowe informacje (głównie chodzi o puchary))
- [FOOTBALL_TABLE_ZONES](#football_table_zones) (Strefy miejsc w tabeli piłkarskiej)
- [HOCKEY_MATCH_EVENTS](#hockey_match_events) (zdarzenia występujące w danym meczu hokejowym)
- [HOCKEY_MATCH_PLAYER_STATS](#hockey_match_player_stats) (statystyki każdego gracza w danym meczu)
- [HOCKEY_MATCH_ROSTERS](#hockey_match_rosters) (składy drużyn hokejowych w danym spotkaniu)
- [HOCKEY_MATCHES_ADD](#hockey_matches_add) (dodatkowe statystyki specyficzne dla meczu hokejowego)
- [HOCKEY_PREDICTION_RUNS](#hockey_prediction_runs) (snapshoty predykcji drużynowych w meczu hokejowym)
- [HOCKEY_PROBABLE_LINEUPS](#hockey_probable_lineups) (skład drużyny hokejowej na najbliższy mecz)
- [HOCKEY_ROSTERS](#hockey_rosters) (aktualne składy drużyn hokejowych)
- [HOCKEY_TEAM_ARENAS](#hockey_team_arenas) (współrzędne i strefa czasowa lodowiska)
- [LEAGUES](#leagues) (spis analizowanych lig)
- [MATCHES](#matches) (wszystkie analizowane mecze)
- [MATCH_MODEL_ASSESSMENTS](#match_model_assessments) (oceny meczów po fakcie z modeli assessment)
- [MODELS](#models) (lista stworzonych modeli predykcyjnych)
- [MODEL_SHADOW_PREDICTIONS](#model_shadow_predictions) (Predykcje modeli poza publikacją)
- [MODEL_TRAINING_RUNS](#model_training_runs) (audyt przebiegów trenowania / ewaluacji modeli)
- [ODDS](#odds) (pobrane kursy dla danego meczu dla danego zdrarzenia)
- [PLAYER_NAME_MAPPINGS](#player_name_mappings) (mapowania nazw zawodników dla różnych bukmacherów)
- [PLAYER_PREDICTIONS](#player_predictions) (prawdopodobieństwa statystyk zawodnika w meczu)
- [PLAYER_PROPS_LINES](#player_props_lines) (linie bukmacherskie na zdarzenia zawodników)
- [PLAYERS](#players) (lista graczy)
- [PREDICTIONS](#predictions) (WSZYSTKIE predykcje dla każdego zdarzenia)
- [SCHEDULE](#schedule) (Terminarz sezonu piłkarskiego)
- [SCHEMA_MIGRATIONS](#schema_migrations) (Księga wykonanych wersji schematu bazy)
- [SCRAPER_EVENTS](#scraper_events) (Dziennik zdarzeń scrapperów)
- [SEASONS](#seasons) (Tabela z sezonami)
- [SEASON_PROJECTION_RUNS](#season_projection_runs) (Cache przebiegów Monte Carlo projekcji końca sezonu)
- [SEASON_PROJECTION_TEAM_ROWS](#season_projection_team_rows) (Statystyki drużyn w ramach udanego runu projekcji)
- [SPECIAL_ROUNDS](#special_rounds) (Tabela z nazwami rund specjalnych)
- [SPORTS](#sports) (Tabela z analizowanymi sportami)
- [TEAMS](#teams) (Tabela z drużynami)
- [TIPSTER_BANKROLLS](#tipster_bankrolls) (Kapitał startowy i wielkość jednostki typerów)
- [TIPSTER_COUPON_LEG_EVENTS](#tipster_coupon_leg_events) (Typy katalogu wchodzące w zdarzenie kuponu)
- [TIPSTER_COUPON_LEGS](#tipster_coupon_legs) (Zdarzenia na kuponach typerów)
- [TIPSTER_COUPONS](#tipster_coupons) (Kupony typerów)
- [TRANSFERS](#transfers) (Zapis transferów zawodników między klubami)
- [TYPER_LONG_TERM_MARKETS](#typer_long_term_markets) (Rynki długoterminowe Typera)
- [TYPER_LONG_TERM_PICK_CHANGES](#typer_long_term_pick_changes) (Audyt zmian wyborów długoterminowych Typera)
- [TYPER_LONG_TERM_PICKS](#typer_long_term_picks) (Bieżące wybory użytkowników na rynkach długoterminowych)
- [TYPER_LONG_TERM_RESULTS](#typer_long_term_results) (Zatwierdzony wynik rynku długoterminowego)
- [USER_FAVORITE_LEAGUES](#user_favorite_leagues) (Ulubione ligi wybranych użytkowników aplikacji)
- [USER_PREFERENCES](#user_preferences) (Skalarne preferencje UI konta, m.in. motyw i nazwy drużyn)
- [USERS](#users) (Konta użytkowników aplikacji)

## Legenda

- Pole **pogrubione** oznacza KLUCZ GŁÓWNY w tabeli
- Pole *kursywą* oznacza KLUCZ OBCY w tabeli
- Wartości domyslne **-1** w miejscach, gdzie zbiór wartości to [0, +inf) oznaczają "brak danych"

## Opisy poszczególnych tabel

### BASKETBALL_CURRENT_ROSTER

(Tabela z aktualnymi składami drużyn koszykarskich)


| POLE        | DOMENA | ZAKRES | UWAGI                                                                       | WARTOŚC DOMYŚLNA         |
| ----------- | ------ | ------ | --------------------------------------------------------------------------- | ------------------------ |
| **ID**      | INT    | INT    | Klucz główny, automatycznie generowany                                      | AUTOMATYCZNIE GENEROWANE |
| *TEAM_ID*   | INT    | INT    | Klucz obcy, powiązanie z tabelą *teams*                                     | NULL                     |
| *PLAYER_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *players*                                   | NULL                     |
| NUMBER      | INT    | INT    | Numer zawodnika w drużynie                                                  | NULL                     |
| STARTER     | INT    | {0,1}  | Flaga, czy zawodnik jest podstawowym zawodnikiem drużyny (1 - tak, 0 - nie) | 0                        |
| IS_INJURED  | INT    | {0,1}  | Flaga, czy zawodnik jest kontuzjowany (1 - tak, 0 - nie)                    | 0                        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- **Unikalny indeks**: `TEAM_ID`, `PLAYER_ID` (zapobiega duplikatom zawodników w ramach jednego zespołu)
**Sposób generowania danych do tabeli**:
Dane do tabeli generowane są w ramach działania modułu **basketball_scrapper.py**

---

### BASKETBALL_MATCH_PLAYER_STATS

(Statystyki graczy w meczu koszykarskim)


| POLE                     | DOMENA     | ZAKRES              | UWAGI                                                               | WARTOŚC DOMYŚLNA         |
| ------------------------ | ---------- | ------------------- | ------------------------------------------------------------------- | ------------------------ |
| **ID**                   | INT        | INT                 | ID przypisania                                                      | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*               | INT        | INT                 | Klucz obcy, powiązanie z tabelą *matches*                           | NULL                     |
| *TEAM_ID*                | INT        | INT                 | Klucz obcy, powiązanie z tabelą *teams*                             | NULL                     |
| *PLAYER_ID*              | INT        | INT                 | Klucz obcy, powiązanie z tabelą *players*                           | NULL                     |
| POINTS                   | INT        | INT                 | Liczba punktów zdobytych przez zawodnika w meczu                    | -1                       |
| REBOUNDS                 | INT        | INT                 | Liczba zbiórek zdobytych przez zawodnika w meczu                    | -1                       |
| ASSISTS                  | INT        | INT                 | Liczba asyst wykonanych przez zawodnika w meczu                     | -1                       |
| TIME_PLAYED              | VARCHAR(9) | 00:00:00 - 99:59:59 | Czas gry zawodnika w meczu (w minutach)                             | -1                       |
| FIELD_GOALS_MADE         | INT        | INT                 | Liczba trafionych rzutów z gry przez zawodnika w meczu              | -1                       |
| FIELD_GOALS_ATTEMPTS     | INT        | INT                 | Liczba oddanych rzutów z gry przez zawodnika w meczu                | -1                       |
| 2_P_FIELD_GOALS_MADE     | INT        | INT                 | Liczba trafionych rzutów za 2 punkty przez zawodnika w meczu        | -1                       |
| 2_P_FIELD_GOALS_ATTEMPTS | INT        | INT                 | Liczba oddanych rzutów za 2 punkty przez zawodnika w meczu          | -1                       |
| 3_P_FIELD_GOALS_MADE     | INT        | INT                 | Liczba trafionych rzutów za 3 punkty przez zawodnika w meczu        | -1                       |
| 3_P_FIELD_GOALS_ATTEMPTS | INT        | INT                 | Liczba oddanych rzutów za 3 punkty przez zawodnika w meczu          | -1                       |
| FT_MADE                  | INT        | INT                 | Liczba trafionych rzutów wolnych przez zawodnika w meczu            | -1                       |
| FT_ATTEMPTS              | INT        | INT                 | Liczba oddanych rzutów wolnych przez zawodnika w meczu              | -1                       |
| PLUS_MINUS               | INT        | INT                 | Wskaźnik plus/minus zawodnika w meczu                               | -1                       |
| OFF_REBOUNDS             | INT        | INT                 | Liczba ofensywnych zbiórek zdobytych przez zawodnika w meczu        | -1                       |
| DEF_REBOUNDS             | INT        | INT                 | Liczba defensywnych zbiórek zdobytych przez zawodnika w meczu       | -1                       |
| PERSONAL_FOULS           | INT        | INT                 | Liczba przewinień osobistych popełnionych przez zawodnika w meczu   | -1                       |
| STEALS                   | INT        | INT                 | Liczba przechwytów dokonanych przez zawodnika w meczu               | -1                       |
| TURNOVERS                | INT        | INT                 | Liczba strat popełnionych przez zawodnika w meczu                   | -1                       |
| BLOCKED_SHOTS            | INT        | INT                 | Liczba zablokowanych rzutów dokonanych przez zawodnika w meczu      | -1                       |
| BLOCKS_AGAINST           | INT        | INT                 | Liczba zablokowanych rzutów przeciwko zawodnikowi w meczu           | -1                       |
| TECHNICAL_FOULS          | INT        | INT                 | Liczba przewinień technicznych popełnionych przez zawodnika w meczu | -1                       |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- **Unikalny indeks**: `MATCH_ID`, `TEAM_ID`, `PLAYER_ID` (zapobiega duplikatom statystyk dla tego samego zawodnika w danym meczu)

**Sposób generowania danych do tabeli**:
Dane do tabeli generowane są w ramach działania modułu **basketball_scrapper.py**

---

**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- **Unikalny indeks**: `MATCH_ID`, `TEAM_ID`, `PLAYER_ID` (zapobiega duplikatom statystyk dla tego samego zawodnika w danym meczu)

## **Sposób generowania danych do tabeli**:

Dane do tabeli generowane są w ramach działania modułu **basketball_scrapper.py**

### BASKETBALL_MATCH_ROSTERS

(Składy drużyn koszykarskich w danym spotkaniu)


| POLE        | DOMENA | ZAKRES | UWAGI                                                                              | WARTOŚC DOMYŚLNA         |
| ----------- | ------ | ------ | ---------------------------------------------------------------------------------- | ------------------------ |
| **ID**      | INT    | INT    | ID przypisania                                                                     | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*  | INT    | INT    | Klucz obcy, powiązanie z tabelą *matches*                                          | NULL                     |
| *TEAM_ID*   | INT    | INT    | Klucz obcy, powiązanie z tabelą *teams*                                            | NULL                     |
| *PLAYER_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *players*                                          | NULL                     |
| NUMBER      | INT    | INT    | Numer zawodnika w meczu                                                            | -1                       |
| STARTER     | INT    | {0,1}  | Flaga, czy zawodnik był podstawowym zawodnikiem drużyny w meczu (1 - tak, 0 - nie) | 0                        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- **Unikalny indeks**: `MATCH_ID`, `TEAM_ID`, `PLAYER_ID` (zapobiega duplikatom zawodników w ramach jednego meczu i drużyny)

**Sposób generowania danych do tabeli**:
Dane do tabeli generowane są w ramach działania modułu **basketball_scrapper.py**

---

### BASKETBALL_MATCHES_ADD

(Dodatkowe statystyki meczów koszykarskich)


| POLE                               | DOMENA | ZAKRES | UWAGI                                                                        | WARTOŚC DOMYŚLNA         |
| ---------------------------------- | ------ | ------ | ---------------------------------------------------------------------------- | ------------------------ |
| **ID**                             | INT    | INT    | ID przypisania                                                               | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*                         | INT    | INT    | Klucz obcy, powiązanie z tabelą *matches*                                    | NULL                     |
| HOME_TEAM_FIELD_GOALS_ATTEMPTS     | INT    | INT    | Liczba oddanych rzutów z gry przez drużynę gospodarzy w meczu                | -1                       |
| AWAY_TEAM_FIELD_GOALS_ATTEMPTS     | INT    | INT    | Liczba oddanych rzutów z gry przez drużynę gości w meczu                     | -1                       |
| HOME_TEAM_FIELD_GOALS_MADE         | INT    | INT    | Liczba trafionych rzutów z gry przez drużynę gospodarzy w meczu              | -1                       |
| AWAY_TEAM_FIELD_GOALS_MADE         | INT    | INT    | Liczba trafionych rzutów z gry przez drużynę gości w meczu                   | -1                       |
| HOME_TEAM_FIELD_GOALS_ACC          | FLOAT  | FLOAT  | Skuteczność rzutów z gry drużyny gospodarzy w meczu                          | -1                       |
| AWAY_TEAM_FIELD_GOALS_ACC          | FLOAT  | FLOAT  | Skuteczność rzutów z gry drużyny gości w meczu                               | -1                       |
| HOME_TEAM_2_P_FIELD_GOALS_ATTEMPTS | INT    | INT    | Liczba oddanych rzutów za 2 punkty przez drużynę gospodarzy w meczu          | -1                       |
| AWAY_TEAM_2_P_FIELD_GOALS_ATTEMPTS | INT    | INT    | Liczba oddanych rzutów za 2 punkty przez drużynę gości w meczu               | -1                       |
| HOME_TEAM_2_P_FIELD_GOALS_MADE     | INT    | INT    | Liczba trafionych rzutów za 2 punkty przez drużynę gospodarzy w meczu        | -1                       |
| AWAY_TEAM_2_P_FIELD_GOALS_MADE     | INT    | INT    | Liczba trafionych rzutów za 2 punkty przez drużynę gości w meczu             | -1                       |
| HOME_TEAM_2_P_ACC                  | FLOAT  | FLOAT  | Skuteczność rzutów za 2 punkty drużyny gospodarzy w meczu                    | -1                       |
| AWAY_TEAM_2_P_ACC                  | FLOAT  | FLOAT  | Skuteczność rzutów za 2 punkty drużyny gości w meczu                         | -1                       |
| HOME_TEAM_3_P_FIELD_GOALS_ATTEMPTS | INT    | INT    | Liczba oddanych rzutów za 3 punkty przez drużynę gospodarzy w meczu          | -1                       |
| AWAY_TEAM_3_P_FIELD_GOALS_ATTEMPTS | INT    | INT    | Liczba oddanych rzutów za 3 punkty przez drużynę gości w meczu               | -1                       |
| HOME_TEAM_3_P_FIELD_GOALS_MADE     | INT    | INT    | Liczba trafionych rzutów za 3 punkty przez drużynę gospodarzy w meczu        | -1                       |
| AWAY_TEAM_3_P_FIELD_GOALS_MADE     | INT    | INT    | Liczba trafionych rzutów za 3 punkty przez drużynę gości w meczu             | -1                       |
| HOME_TEAM_3_P_ACC                  | FLOAT  | FLOAT  | Skuteczność rzutów za 3 punkty drużyny gospodarzy w meczu                    | -1                       |
| AWAY_TEAM_3_P_ACC                  | FLOAT  | FLOAT  | Skuteczność rzutów za 3 punkty drużyny gości w meczu                         | -1                       |
| HOME_TEAM_FT_ATTEMPTS              | INT    | INT    | Liczba oddanych rzutów wolnych przez drużynę gospodarzy w meczu              | -1                       |
| AWAY_TEAM_FT_ATTEMPTS              | INT    | INT    | Liczba oddanych rzutów wolnych przez drużynę gości w meczu                   | -1                       |
| HOME_TEAM_FT_MADE                  | INT    | INT    | Liczba trafionych rzutów wolnych przez drużynę gospodarzy w meczu            | -1                       |
| AWAY_TEAM_FT_MADE                  | INT    | INT    | Liczba trafionych rzutów wolnych przez drużynę gości w meczu                 | -1                       |
| HOME_TEAM_FT_ACC                   | FLOAT  | FLOAT  | Skuteczność rzutów wolnych drużyny gospodarzy w meczu                        | -1                       |
| AWAY_TEAM_FT_ACC                   | FLOAT  | FLOAT  | Skuteczność rzutów wolnych drużyny gości w meczu                             | -1                       |
| HOME_TEAM_OFF_REBOUNDS             | INT    | INT    | Liczba ofensywnych zbiórek zdobytych przez drużynę gospodarzy w meczu        | -1                       |
| AWAY_TEAM_OFF_REBOUNDS             | INT    | INT    | Liczba ofensywnych zbiórek zdobytych przez drużynę gości w meczu             | -1                       |
| HOME_TEAM_DEF_REBOUNDS             | INT    | INT    | Liczba defensywnych zbiórek zdobytych przez drużynę gospodarzy w meczu       | -1                       |
| AWAY_TEAM_DEF_REBOUNDS             | INT    | INT    | Liczba defensywnych zbiórek zdobytych przez drużynę gości w meczu            | -1                       |
| HOME_TEAM_REBOUNDS_TOTAL           | INT    | INT    | Łączna liczba zbiórek zdobytych przez drużynę gospodarzy w meczu             | -1                       |
| AWAY_TEAM_REBOUNDS_TOTAL           | INT    | INT    | Łączna liczba zbiórek zdobytych przez drużynę gości w meczu                  | -1                       |
| HOME_TEAM_ASSISTS                  | INT    | INT    | Liczba asyst wykonanych przez drużynę gospodarzy w meczu                     | -1                       |
| AWAY_TEAM_ASSISTS                  | INT    | INT    | Liczba asyst wykonanych przez drużynę gości w meczu                          | -1                       |
| HOME_TEAM_BLOCKS                   | INT    | INT    | Liczba zablokowanych rzutów dokonanych przez drużynę gospodarzy w meczu      | -1                       |
| AWAY_TEAM_BLOCKS                   | INT    | INT    | Liczba zablokowanych rzutów dokonanych przez drużynę gości w meczu           | -1                       |
| HOME_TEAM_TURNOVERS                | INT    | INT    | Liczba strat popełnionych przez drużynę gospodarzy w meczu                   | -1                       |
| AWAY_TEAM_TURNOVERS                | INT    | INT    | Liczba strat popełnionych przez drużynę gości w meczu                        | -1                       |
| HOME_TEAM_STEALS                   | INT    | INT    | Liczba przechwytów dokonanych przez drużynę gospodarzy w meczu               | -1                       |
| AWAY_TEAM_STEALS                   | INT    | INT    | Liczba przechwytów dokonanych przez drużynę gości w meczu                    | -1                       |
| HOME_TEAM_PERSONAL_FOULS           | INT    | INT    | Liczba przewinień osobistych popełnionych przez drużynę gospodarzy w meczu   | -1                       |
| AWAY_TEAM_PERSONAL_FOULS           | INT    | INT    | Liczba przewinień osobistych popełnionych przez drużynę gości w meczu        | -1                       |
| HOME_TEAM_TECHNICAL_FOULS          | INT    | INT    | Liczba przewinień technicznych popełnionych przez drużynę gospodarzy w meczu | -1                       |
| AWAY_TEAM_TECHNICAL_FOULS          | INT    | INT    | Liczba przewinień technicznych popełnionych przez drużynę gości w meczu      | -1                       |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- **Unikalny indeks**: `MATCH_ID` (zapobiega duplikatom dodatkowych statystyk dla tego samego meczu)

**Sposób generowania danych do tabeli**:

Dane do tabeli generowane są w ramach działania modułu **basketball_scrapper.py**

### BETS

(Wszystkie możliwe do zrealizowania zakłady)


| POLE        | DOMENA | ZAKRES                                                                   | UWAGI                                                                                                                                                            | WARTOŚC DOMYŚLNA         |
| ----------- | ------ | ------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**      | INT    | INT                                                                      | Klucz główny, automatycznie generowany                                                                                                                           | AUTOMATYCZNIE GENEROWANE |
| *MATCH_ID*  | INT    | INT                                                                      | Klucz obcy, powiązanie z tabelą *matches*                                                                                                                        | NULL                     |
| *EVENT_ID*  | INT    | INT                                                                      | Klucz obcy, powiązanie z tabelą *events*                                                                                                                         | NULL                     |
| ODDS        | FLOAT  | >= 1.0                                                                   | Kurs danego zdarzenia                                                                                                                                            | NULL                     |
| EV          | FLOAT  | Teoretycznie (-inf, +inf), ale z reguły sensownie wartości są do [-1, 1] | Expected value: `round((predictions.value / 100) * odds - 1, 4)`. `predictions.value` jest w skali 0–100. Wartości EV > 0 uznawane są za „interesujące”          | NULL                     |
| *BOOKMAKER* | INT    | INT                                                                      | Klucz obcy, powiązanie z tabelą *bookmakers*                                                                                                                     | NULL                     |
| OUTCOME     | INT    | {0, 1, NULL}                                                             | `NULL` = oczekujący, `0` = nietrafiony, `1` = trafiony. Proces utrzymania utrzymuje outcome tylko dla rynków kursowych (event_id: 1, 2, 3, 6, 8, 12, 172)       | NULL (to istotne)        |
| CUSTOM_BET  | INT    | {0, 1}                                                                   | 0 jeśli zakład wygenerowany przez model, 1 jeśli zakład dodany ręcznie przez użytkownika                                                                         | 0                        |
| *MODEL_ID*  | INT    | INT                                                                      | Klucz obcy, powiązanie z tabelą *models*. `NULL` oznacza zakład użytkownika (nie modelowy)                                                                       | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `EVENT_ID` → `events(ID)`
- Klucz obcy: `BOOKMAKER` → `bookmakers(ID)`
- Klucz obcy: `MODEL_ID` → `models(ID)`
- **Unikalny indeks** `unique_model_bet`: `(MATCH_ID, EVENT_ID, MODEL_ID)` — jeden automatyczny zakład modelu na mecz, event i model. W MySQL wiele wierszy z `MODEL_ID IS NULL` (zakłady użytkownika) nadal jest dozwolone.

**Źródła danych i utrzymanie:**

- Automatyczne zakłady modelu generuje i rozlicza proces `refresh-statistics`
  (`backend/services/model_statistics_maintenance_service.py`), uruchamiany przez
  `models/scripts/model_runner.py refresh-statistics` lub
  `models/scripts/run_model_statistics.bat`.
- Generowanie i rozliczanie `bets` dotyczy wyłącznie eventów z kursami w `odds`:
  **1, 2, 3** (1X2), **6 / 172** (BTTS), **8 / 12** (O/U 2.5).
- Rodziny GOALS / EXACT **nie** tworzą ani nie rozliczają rekordów w `bets`
  (brak kursów); ich wynik trafia tylko do `final_predictions.outcome`.
- Upsert aktualizuje kurs i EV, ale **nigdy nie zeruje** istniejącego `OUTCOME`.
- Przed pierwszym produkcyjnym `--write-db` administrator uruchamia ręcznie
  skrypt `sql/model_statistics_maintenance.sql` (kontrola duplikatów + indeks).
  Implementacja aplikacji **nie** wykonuje DDL.


---

### BETTING_RECOMMENDATIONS

(Werdykt meta-modelu dla pary predykcja–kurs i wersji artefaktu)


| POLE                   | DOMENA      | ZAKRES        | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ---------------------- | ----------- | ------------- | -------------------------------------------------- | ------------------------ |
| **ID**                 | INT         | INT           | ID werdyktu                                        | AUTOMATYCZNIE GENEROWANY |
| *PREDICTION_ID*        | INT         | INT           | Klucz obcy, powiązanie z tabelą *predictions*      | NOT NULL                 |
| *ODDS_ID*              | INT         | INT           | Klucz obcy, powiązanie z tabelą *odds*             | NOT NULL                 |
| DECISION               | VARCHAR(16) | {bet, no_bet} | Werdykt pary: wziąć zakład albo nie               | NOT NULL                 |
| CALIBRATED_PROBABILITY | DOUBLE      | [0, 1]        | Skalibrowane prawdopodobieństwo trafienia          | NOT NULL                 |
| MODEL_FINGERPRINT      | CHAR(64)    | STRING        | Skrót SHA-256 pliku modelu                         | NOT NULL                 |
| CREATED_AT             | TIMESTAMP   | DATETIME      | Czas zapisu werdyktu                               | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PREDICTION_ID` → `predictions(ID)`
- Klucz obcy: `ODDS_ID` → `odds(ID)`
- **Unikalny indeks:** `(PREDICTION_ID, ODDS_ID, MODEL_FINGERPRINT)` — jeden werdykt na parę i wersję artefaktu
- Indeks: `(MODEL_FINGERPRINT, DECISION)`

**Sposób generowania danych do tabeli:**

Dane wyliczane przez pipeline ML.

---

### BOOKMAKERS

(Wszyscy bukmacherzy brani pod uwagę w ramach badania)


| POLE   | DOMENA      | ZAKRES | UWAGI            | WARTOŚC DOMYŚLNA         |
| ------ | ----------- | ------ | ---------------- | ------------------------ |
| **ID** | INT         | INT    | ID bukmachera    | AUTOMATYCZNIE GENEROWANY |
| NAZWA  | VARCHAR(45) | STRING | Nazwa bukmachera | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### CHAMPIONS_LEAGUE_TYPER_MATCHES

(Opublikowane mecze konkursu Typer LM)


| POLE            | DOMENA   | ZAKRES   | UWAGI                                                                        | WARTOŚC DOMYŚLNA         |
| --------------- | -------- | -------- | ---------------------------------------------------------------------------- | ------------------------ |
| **ID**          | INT      | INT      | ID wiersza publikacji                                                        | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*      | INT      | INT      | Klucz obcy, powiązanie z tabelą *matches*                                    | NULL                     |
| *SEASON_ID*     | INT      | INT      | Klucz obcy, powiązanie z tabelą *seasons*                                    | NULL                     |
| ROUND_NUMBER    | INT      | INT      | Numer rundy (faza ligowa 1–8 albo `matches.round` rundy pucharowej >= 900)   | NULL                     |
| *PUBLISHED_BY*  | INT      | INT      | Klucz obcy, powiązanie z tabelą *users* (administrator publikujący zestaw)   | NULL                     |
| PUBLISHED_AT    | DATETIME | DATETIME | Moment publikacji meczu w Typerze                                            | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `uq_cl_typer_matches_match` (`MATCH_ID`) — jeden mecz może być opublikowany tylko raz
- Indeks: `idx_cl_typer_matches_season_round` (`SEASON_ID`, `ROUND_NUMBER`)
- Klucz obcy: `MATCH_ID` → `matches(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `SEASON_ID` → `seasons(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `PUBLISHED_BY` → `users(ID)` **ON DELETE RESTRICT**

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (administrator).

---

### CHAMPIONS_LEAGUE_TYPER_PREDICTIONS

(Bieżący typ 1X2 użytkownika dla opublikowanego meczu Typera LM)


| POLE                 | DOMENA   | ZAKRES     | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| -------------------- | -------- | ---------- | --------------------------------------------------------------------- | ------------------------ |
| **ID**               | INT      | INT        | ID bieżącego typu                                                     | AUTOMATYCZNIE GENEROWANY |
| *TYPER_MATCH_ID*     | INT      | INT        | Klucz obcy, powiązanie z tabelą *champions_league_typer_matches*      | NULL                     |
| *USER_ID*            | INT      | INT        | Klucz obcy, powiązanie z tabelą *users* (właściciel typu)             | NULL                     |
| *SELECTED_EVENT_ID*  | INT      | {1, 2, 3}  | Klucz obcy, powiązanie z tabelą *events*; wyłącznie 1 (gospodarz), 2 (remis), 3 (gość) | NULL                     |
| CREATED_AT           | DATETIME | DATETIME   | Moment pierwszego zapisu typu                                         | CURRENT_TIMESTAMP        |
| UPDATED_AT           | DATETIME | DATETIME   | Moment ostatniej realnej zmiany typu (`ON UPDATE CURRENT_TIMESTAMP`) | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `uq_cl_typer_pred_match_user` (`TYPER_MATCH_ID`, `USER_ID`) — jeden bieżący typ na użytkownika i opublikowany mecz
- Indeks: `idx_cl_typer_pred_user_updated` (`USER_ID`, `UPDATED_AT`)
- Klucz obcy: `TYPER_MATCH_ID` → `champions_league_typer_matches(ID)` **ON DELETE RESTRICT** (nie można usunąć publikacji, gdy istnieją typy)
- Klucz obcy: `USER_ID` → `users(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `SELECTED_EVENT_ID` → `events(ID)` **ON DELETE RESTRICT**
- **CHECK:** `chk_cl_typer_pred_event` — `SELECTED_EVENT_ID IN (1, 2, 3)`

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### CHAMPIONS_LEAGUE_TYPER_PREDICTION_CHANGES

(Audyt zmian typów Typera LM)


| POLE                          | DOMENA   | ZAKRES         | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| ----------------------------- | -------- | -------------- | --------------------------------------------------------------------- | ------------------------ |
| **ID**                        | INT      | INT            | ID wpisu audytu                                                       | AUTOMATYCZNIE GENEROWANY |
| *PREDICTION_ID*               | INT      | INT            | Klucz obcy, powiązanie z tabelą *champions_league_typer_predictions*  | NULL                     |
| *CHANGED_BY*                  | INT      | INT            | Klucz obcy, powiązanie z tabelą *users* (użytkownik, który zapisał typ) | NULL                     |
| *PREVIOUS_SELECTED_EVENT_ID*  | INT      | {1, 2, 3, NULL}| Klucz obcy, powiązanie z tabelą *events*; `NULL` przy pierwszym typie | NULL                     |
| *NEW_SELECTED_EVENT_ID*       | INT      | {1, 2, 3}      | Klucz obcy, powiązanie z tabelą *events*; wyłącznie 1/2/3             | NULL                     |
| CHANGED_AT                    | DATETIME | DATETIME       | Moment pierwszego zapisu albo realnej zmiany typu                     | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Indeks: `idx_cl_typer_chg_pred_at` (`PREDICTION_ID`, `CHANGED_AT`)
- Indeks: `idx_cl_typer_chg_by_at` (`CHANGED_BY`, `CHANGED_AT`)
- Klucz obcy: `PREDICTION_ID` → `champions_league_typer_predictions(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `CHANGED_BY` → `users(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `PREVIOUS_SELECTED_EVENT_ID` → `events(ID)` **ON DELETE RESTRICT** (NULL pomija sprawdzenie FK)
- Klucz obcy: `NEW_SELECTED_EVENT_ID` → `events(ID)` **ON DELETE RESTRICT**
- **CHECK:** `chk_cl_typer_chg_prev_event` — `PREVIOUS_SELECTED_EVENT_ID IS NULL OR PREVIOUS_SELECTED_EVENT_ID IN (1, 2, 3)`
- **CHECK:** `chk_cl_typer_chg_new_event` — `NEW_SELECTED_EVENT_ID IN (1, 2, 3)`

**Sposób generowania danych do tabeli:**

Dane wyliczane przez aplikację przy zapisie typu (pierwszy typ oraz każda realna zmiana).

---

### CONFERENCE_DIVISIONS

(Dywizje przypisane do konferencji (dotyczy lig północnoamerykańskich))


| POLE            | DOMENA | ZAKRES | UWAGI                                         | WARTOŚC DOMYŚLNA         |
| --------------- | ------ | ------ | --------------------------------------------- | ------------------------ |
| **ID**          | INT    | INT    | ID przypisania                                | AUTOMATYCZNIE GENEROWANY |
| *CONFERENCE_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *conferences* | NULL                     |
| *DIVISION_ID*   | INT    | INT    | Klucz obcy, powiązanie z tabelą *divisions*   | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `CONFERENCE_ID` → `conferences(ID)`
- Klucz obcy: `DIVISION_ID` → `divisions(ID)`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### CONFERENCES

(Podział lig (głównie północnoamerykańskich) na konferencje)


| POLE        | DOMENA      | ZAKRES | UWAGI                                     | WARTOŚC DOMYŚLNA         |
| ----------- | ----------- | ------ | ----------------------------------------- | ------------------------ |
| **ID**      | INT         | INT    | ID przypisania                            | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE_ID* | INT         | INT    | Klucz obcy, powiązanie z tabelą *leagues* | NULL                     |
| NAME        | VARCHAR(45) | STRING | Nazwa konferencji                         | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### COUNTRIES

(Kraje, z których pochodzą analizowane ligi)


| POLE   | DOMENA      | ZAKRES | UWAGI                                                  | WARTOŚC DOMYŚLNA         |
| ------ | ----------- | ------ | ------------------------------------------------------ | ------------------------ |
| **ID** | INT         | INT    | ID kraju                                               | AUTOMATYCZNIE GENEROWANY |
| NAME   | VARCHAR(45) | STRING | Nazwa kraju (PL)                                       | NULL                     |
| SHORT  | VARCHAR(3)  | STRING | Skrót kraju (max 3 litery)                             | NULL                     |
| EMOJI  | VARCHAR(45) | STRING | Napis, który reprezentuje flagę kraju w postaci emotki | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### DIVISION_TEAMS

(Przydział drużyn do dywizji)


| POLE          | DOMENA | ZAKRES | UWAGI                                       | WARTOŚC DOMYŚLNA         |
| ------------- | ------ | ------ | ------------------------------------------- | ------------------------ |
| **ID**        | INT    | INT    | ID przypisania                              | AUTOMATYCZNIE GENEROWANY |
| *TEAM_ID*     | INT    | INT    | Klucz obcy, powiązanie z tabelą *teams*     | NULL                     |
| *DIVISION_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *divisions* | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `DIVISION_ID` → `divisions(ID)`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### DIVISIONS

(Dywizje w ligach północnoamerykańskich)


| POLE        | DOMENA      | ZAKRES | UWAGI                                     | WARTOŚC DOMYŚLNA         |
| ----------- | ----------- | ------ | ----------------------------------------- | ------------------------ |
| **ID**      | INT         | INT    | ID przypisania                            | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE_ID* | INT         | INT    | Klucz obcy, powiązanie z tabelą *leagues* | NULL                     |
| NAME        | VARCHAR(45) | STRING | Nazwa dywizji                             | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### EVENT_FAMILIES

(Rodziny typów zdarzeń w systemie)


| POLE        | DOMENA       | ZAKRES | UWAGI                                                 | WARTOŚC DOMYŚLNA         |
| ----------- | ------------ | ------ | ----------------------------------------------------- | ------------------------ |
| **ID**      | INT          | INT    | ID rodziny zdarzeń                                    | AUTOMATYCZNIE GENEROWANY |
| *SPORT_ID*  | INT          | INT    | Klucz obcy, powiązanie z tabelą *sports*              | NULL                     |
| NAME        | VARCHAR(45)  | STRING | Nazwa rodziny zdarzeń (np. REZULTAT, OU, BTTS, EXACT) | NULL                     |
| DESCRIPTION | VARCHAR(200) | STRING | Opis rodziny zdarzeń                                  | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `SPORT_ID` → `sports(ID)`
- **Unikalny indeks**: `SPORT_ID`, `NAME` (zapobiega duplikatom nazw rodzin w ramach tego samego sportu)

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### EVENT_FAMILY_MAPPINGS

(Mapowania zdarzeń do rodzin zdarzeń)


| POLE              | DOMENA | ZAKRES | UWAGI                                            | WARTOŚC DOMYŚLNA         |
| ----------------- | ------ | ------ | ------------------------------------------------ | ------------------------ |
| **ID**            | INT    | INT    | ID mapowania                                     | AUTOMATYCZNIE GENEROWANY |
| *EVENT_ID*        | INT    | INT    | Klucz obcy, powiązanie z tabelą *events*         | NULL                     |
| *EVENT_FAMILY_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *event_families* | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `EVENT_ID` → `events(ID)`
- Klucz obcy: `EVENT_FAMILY_ID` → `event_families(ID)`
- **Unikalny indeks**: `EVENT_ID`, `EVENT_FAMILY_ID` (zapobiega duplikatom mapowań tego samego zdarzenia do tej samej rodziny)

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### EVENT_MODEL_FAMILIES

(Powiązania modeli z rodzinami zdarzeń)


| POLE              | DOMENA      | ZAKRES                                | UWAGI                                            | WARTOŚC DOMYŚLNA         |
| ----------------- | ----------- | ------------------------------------- | ------------------------------------------------ | ------------------------ |
| **ID**            | INT         | INT                                   | ID powiązania                                    | AUTOMATYCZNIE GENEROWANY |
| *MODEL_ID*        | INT         | INT                                   | Klucz obcy, powiązanie z tabelą *models*         | NULL                     |
| *EVENT_FAMILY_ID* | INT         | INT                                   | Klucz obcy, powiązanie z tabelą *event_families* | NULL                     |
| STATUS            | VARCHAR(16) | {champion, challenger, retired, NULL} | Rola modelu w tej rodzinie zdarzeń               | NULL                     |
| STATUS_CHANGED_AT | TIMESTAMP   | TIMESTAMP                             | Moment ostatniej zmiany roli                     | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Indeks unikalny: `id_UNIQUE` (`ID`)
- Klucz obcy: `MODEL_ID` → `models(ID)` (ograniczenie `EMF_MODEL`)
- Klucz obcy: `EVENT_FAMILY_ID` → `event_families(ID)` (ograniczenie `EMF_EVENT_FAMILY`)
- Indeks: `EMF_MODEL_idx` (`MODEL_ID`)
- Indeks: `EMF_EVENT_FAMILY_idx` (`EVENT_FAMILY_ID`)
- Indeks: `EMF_UNIQUE` (`EVENT_FAMILY_ID`, `MODEL_ID`)

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### EVENTS

(Typy zakładów)


| POLE   | DOMENA      | ZAKRES | UWAGI           | WARTOŚC DOMYŚLNA         |
| ------ | ----------- | ------ | --------------- | ------------------------ |
| **ID** | INT         | INT    | ID zdarzenia    | AUTOMATYCZNIE GENEROWANY |
| NAME   | VARCHAR(45) | STRING | Nazwa zdarzenia | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### FINAL_PREDICTIONS

(Wskaźniki predykcji ostatecznych)


| POLE             | DOMENA    | ZAKRES       | UWAGI                                                                                         | WARTOŚĆ DOMYŚLNA         |
| ---------------- | --------- | ------------ | --------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**           | INT       | INT>0        | Klucz główny, automatycznie generowany                                                        | AUTOMATYCZNIE GENEROWANY |
| *PREDICTIONS_ID* | INT       | INT>0        | Klucz obcy, powiązanie z tabelą *predictions*                                                 | NULL                     |
| CREATED_AT       | TIMESTAMP | TIMESTAMP    | Data utworzenia wpisu (timestamp generowany automatycznie)                                    | CURRENT_TIMESTAMP        |
| OUTCOME          | INT       | {0, 1, NULL} | `NULL` = oczekujący, `0` = nietrafiony, `1` = trafiony. Uzupełniane po zakończeniu meczu     | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PREDICTIONS_ID` → `predictions(ID)`
- **Unikalny indeks:** `PREDICTIONS_ID` (zapobiega duplikatom predykcji)

**Sposób generowania danych do tabeli:**

Dane wyliczane przez pipeline predykcji; `OUTCOME` uzupełniane po zakończeniu meczu.

---

### FOOTBALL_MATCH_HALF_STATS

(Statystyki piłkarskie według części meczu)


| POLE            | DOMENA  | ZAKRES | UWAGI                                                                | WARTOŚC DOMYŚLNA         |
| --------------- | ------- | ------ | -------------------------------------------------------------------- | ------------------------ |
| **ID**          | INT     | INT    | ID rekordu statystyk części meczu                                    | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*      | INT     | INT    | Klucz obcy, powiązanie z tabelą *matches*                            | NOT NULL                 |
| PERIOD          | TINYINT | {1,2,3}| Część meczu: 1 - pierwsza połowa, 2 - druga połowa, 3 - dogrywka     | NOT NULL                 |
| HOME_TEAM_GOALS | INT     | INT    | Liczba bramek zdobyta przez gospodarza w tej części meczu             | NULL                     |
| AWAY_TEAM_GOALS | INT     | INT    | Liczba bramek zdobyta przez gościa w tej części meczu                | NULL                     |
| HOME_TEAM_XG    | FLOAT   | >=0.00 | Współczynnik expected goals (xG) gospodarza w tej części meczu       | NULL                     |
| AWAY_TEAM_XG    | FLOAT   | >=0.00 | Współczynnik expected goals (xG) gościa w tej części meczu           | NULL                     |
| HOME_TEAM_BP    | INT     | INT    | Posiadanie piłki gospodarza w tej części meczu                       | NULL                     |
| AWAY_TEAM_BP    | INT     | INT    | Posiadanie piłki gościa w tej części meczu                           | NULL                     |
| HOME_TEAM_SC    | INT     | INT    | Liczba strzałów (wszystkich) gospodarza w tej części meczu           | NULL                     |
| AWAY_TEAM_SC    | INT     | INT    | Liczba strzałów (wszystkich) gościa w tej części meczu               | NULL                     |
| HOME_TEAM_SOG   | INT     | INT    | Liczba strzałów na bramkę gospodarza w tej części meczu              | NULL                     |
| AWAY_TEAM_SOG   | INT     | INT    | Liczba strzałów na bramkę gościa w tej części meczu                  | NULL                     |
| HOME_TEAM_FK    | INT     | INT    | Liczba rzutów wolnych wykonanych przez gospodarza w tej części meczu | NULL                     |
| AWAY_TEAM_FK    | INT     | INT    | Liczba rzutów wolnych wykonanych przez gościa w tej części meczu     | NULL                     |
| HOME_TEAM_CK    | INT     | INT    | Liczba rzutów rożnych wykonanych przez gospodarza w tej części meczu | NULL                     |
| AWAY_TEAM_CK    | INT     | INT    | Liczba rzutów rożnych wykonanych przez gościa w tej części meczu     | NULL                     |
| HOME_TEAM_OFF   | INT     | INT    | Liczba spalonych popełnionych przez gospodarza w tej części meczu    | NULL                     |
| AWAY_TEAM_OFF   | INT     | INT    | Liczba spalonych popełnionych przez gościa w tej części meczu        | NULL                     |
| HOME_TEAM_FOULS | INT     | INT    | Liczba fauli popełnionych przez gospodarza w tej części meczu        | NULL                     |
| AWAY_TEAM_FOULS | INT     | INT    | Liczba fauli popełnionych przez gościa w tej części meczu            | NULL                     |
| HOME_TEAM_YC    | INT     | INT    | Liczba żółtych kartek gospodarza w tej części meczu                  | NULL                     |
| AWAY_TEAM_YC    | INT     | INT    | Liczba żółtych kartek gościa w tej części meczu                      | NULL                     |
| HOME_TEAM_RC    | INT     | INT    | Liczba czerwonych kartek gospodarza w tej części meczu               | NULL                     |
| AWAY_TEAM_RC    | INT     | INT    | Liczba czerwonych kartek gościa w tej części meczu                   | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- **Unikalny indeks:** `(MATCH_ID, PERIOD)` - jeden wiersz na mecz i część meczu
- **Indeks:** `(PERIOD, MATCH_ID)` - odczyt meczów danej części meczu

**Sposób generowania danych do tabeli:**

Dane pobierane z internetu (**scrapper.py** oraz **update_scraper.py**).

---

### FOOTBALL_MATCH_LINEUP_PLAYERS

(Zawodnicy składu drużyny w rozegranym meczu piłkarskim)


| POLE                 | DOMENA      | ZAKRES | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| -------------------- | ----------- | ------ | --------------------------------------------------------------------- | ------------------------ |
| **ID**               | INT         | INT    | ID wiersza zawodnika w składzie meczu                                 | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*           | INT         | INT    | Klucz obcy, powiązanie z tabelą *matches*                             | NOT NULL                 |
| *TEAM_ID*            | INT         | INT    | Klucz obcy, powiązanie z tabelą *teams*                               | NOT NULL                 |
| *PLAYER_ID*          | INT         | INT    | Klucz obcy, powiązanie z tabelą *players*                             | NULL                     |
| FLASH_ID             | VARCHAR(20) | STRING | ID zawodnika na Flashscore                                            | NULL                     |
| FLASH_NAME           | VARCHAR(80) | STRING | Nazwa zawodnika z Flashscore                                          | NOT NULL                 |
| SHIRT_NUMBER         | INT         | INT    | Numer na koszulce w tym meczu                                         | NULL                     |
| IS_STARTER           | TINYINT     | {0,1}  | Czy zawodnik wyszedł w składzie wyjściowym (1 - tak, 0 - nie)         | NOT NULL                 |
| IS_GOALKEEPER        | TINYINT     | {0,1}  | Czy zawodnik jest oznaczony jako bramkarz (1 - tak, 0 - nie)          | NOT NULL                 |
| LINE_INDEX           | INT         | INT    | Numer rzędu formacji na boisku                                        | NULL                     |
| SLOT_INDEX           | INT         | INT    | Numer miejsca w rzędzie formacji                                      | NULL                     |
| CAME_ON              | TINYINT     | {0,1}  | Czy rezerwowy wszedł na boisko (1 - tak, 0 - nie)                     | NOT NULL                 |
| MINUTE_ON            | INT         | INT    | Minuta wejścia na boisko                                              | NULL                     |
| MINUTE_OFF           | INT         | INT    | Minuta zejścia z boiska                                               | NULL                     |
| REPLACED_FLASH_ID    | VARCHAR(20) | STRING | ID Flashscore zawodnika, którego ten zawodnik zastąpił                | NULL                     |
| *REPLACED_PLAYER_ID* | INT         | INT    | Klucz obcy, powiązanie z tabelą *players* dla zastąpionego zawodnika  | NULL                     |
| POSITION             | VARCHAR(16) | STRING | Kod pozycji zawodnika w tym meczu                                     | NULL                     |
| MINUTES_PLAYED       | INT         | INT    | Liczba minut rozegranych przez zawodnika w tym meczu                  | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `REPLACED_PLAYER_ID` → `players(ID)`
- **Unikalny indeks:** `(MATCH_ID, TEAM_ID, FLASH_NAME)` — jeden wiersz na nazwę Flashscore w meczu i drużynie
- **Indeks:** `(MATCH_ID, IS_STARTER)` — odczyt składu wyjściowego meczu
- **Indeks:** `(PLAYER_ID)` — odczyt występów zawodnika w składach
- **Indeks:** `(TEAM_ID)` — klucz obcy drużyny
- **Indeks:** `(REPLACED_PLAYER_ID)` — klucz obcy zastąpionego zawodnika

**Sposób generowania danych do tabeli:**

Dane pobierane z internetu (skład meczu z Flashscore).

---

### FOOTBALL_MATCH_LINEUPS

(Formacja i źródło składu drużyny w meczu piłkarskim)


| POLE        | DOMENA      | ZAKRES | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ----------- | ----------- | ------ | -------------------------------------------------- | ------------------------ |
| **ID**      | INT         | INT    | ID rekordu składu drużyny w meczu                  | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*  | INT         | INT    | Klucz obcy, powiązanie z tabelą *matches*          | NOT NULL                 |
| *TEAM_ID*   | INT         | INT    | Klucz obcy, powiązanie z tabelą *teams*            | NOT NULL                 |
| FORMATION   | VARCHAR(16) | STRING | Ustawienie drużyny w tym meczu                     | NULL                     |
| SOURCE      | VARCHAR(16) | STRING | Źródło zapisu składu                               | NOT NULL                 |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- **Unikalny indeks:** `(MATCH_ID, TEAM_ID)` — jeden skład na drużynę w meczu
- **Indeks:** `(TEAM_ID)` — klucz obcy drużyny

**Sposób generowania danych do tabeli:**

Dane pobierane z internetu (skład meczu z Flashscore).

---

### FOOTBALL_MATCH_SUBSTITUTIONS

(Zmiany zawodników w meczu piłkarskim)


| POLE                  | DOMENA      | ZAKRES | UWAGI                                                              | WARTOŚC DOMYŚLNA         |
| --------------------- | ----------- | ------ | ------------------------------------------------------------------ | ------------------------ |
| **ID**                | INT         | INT    | ID zmiany w meczu                                                  | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*            | INT         | INT    | Klucz obcy, powiązanie z tabelą *matches*                          | NOT NULL                 |
| *TEAM_ID*             | INT         | INT    | Klucz obcy, powiązanie z tabelą *teams*                            | NOT NULL                 |
| MINUTE                | INT         | INT    | Minuta zmiany                                                      | NULL                     |
| PLAYER_ON_FLASH_ID    | VARCHAR(20) | STRING | ID Flashscore zawodnika wchodzącego                                | NULL                     |
| PLAYER_OFF_FLASH_ID   | VARCHAR(20) | STRING | ID Flashscore zawodnika schodzącego                                | NULL                     |
| *PLAYER_ON_ID*        | INT         | INT    | Klucz obcy, powiązanie z tabelą *players* dla zawodnika wchodzącego | NULL                    |
| *PLAYER_OFF_ID*       | INT         | INT    | Klucz obcy, powiązanie z tabelą *players* dla zawodnika schodzącego | NULL                    |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ON_ID` → `players(ID)`
- Klucz obcy: `PLAYER_OFF_ID` → `players(ID)`
- **Indeks:** `(MATCH_ID, TEAM_ID)` — odczyt zmian meczu i drużyny
- **Indeks:** `(TEAM_ID)` — klucz obcy drużyny
- **Indeks:** `(PLAYER_ON_ID)` — klucz obcy zawodnika wchodzącego
- **Indeks:** `(PLAYER_OFF_ID)` — klucz obcy zawodnika schodzącego

**Sposób generowania danych do tabeli:**

Dane pobierane z internetu (skład meczu z Flashscore).

---

### FOOTBALL_PLAYER_FLASH_UNMATCHED

(Kolejka niedopasowanych zawodników Flashscore w meczu i drużynie)


| POLE                   | DOMENA       | ZAKRES | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| ---------------------- | ------------ | ------ | --------------------------------------------------------------------- | ------------------------ |
| **ID**                 | INT          | INT    | ID wiersza kolejki                                                    | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*             | INT          | INT    | Klucz obcy, powiązanie z tabelą *matches*                             | NOT NULL                 |
| *TEAM_ID*              | INT          | INT    | Klucz obcy, powiązanie z tabelą *teams*                               | NOT NULL                 |
| FLASH_NAME             | VARCHAR(80)  | STRING | Nazwa zawodnika z Flashscore                                          | NOT NULL                 |
| FLASH_ID               | VARCHAR(20)  | STRING | ID zawodnika na Flashscore                                            | NULL                     |
| SHIRT_NUMBER           | INT          | INT    | Numer na koszulce z meczu                                              | NULL                     |
| POSITION               | VARCHAR(32)  | STRING | Pozycja albo kod pozycji z tego meczu                                 | NULL                     |
| CANDIDATE_PLAYER_IDS   | VARCHAR(128) | STRING | Lista kandydatów `players.id` przy niejednoznacznym dopasowaniu       | NULL                     |
| REASON                 | VARCHAR(64)  | STRING | Powód trafienia do kolejki                                            | NOT NULL                 |
| *RESOLVED_PLAYER_ID*   | INT          | INT    | Klucz obcy, powiązanie z tabelą *players* po ręcznym przypisaniu      | NULL                     |
| CREATED_AT             | TIMESTAMP    | DATETIME | Czas dodania wiersza do kolejki                                     | CURRENT_TIMESTAMP        |
| FLASHSCORE_RATING      | FLOAT        | FLOAT  | Ocena zawodnika z Flashscore w tym meczu                             | NULL                     |
| MINUTES_PLAYED         | INT          | INT    | Liczba minut rozegranych przez zawodnika w tym meczu                 | NULL                     |
| XG                     | FLOAT        | FLOAT  | Expected goals zawodnika w tym meczu                                 | NULL                     |
| XGOT                   | FLOAT        | FLOAT  | Expected goals on target zawodnika w tym meczu                       | NULL                     |
| XA                     | FLOAT        | FLOAT  | Expected assists zawodnika w tym meczu                               | NULL                     |
| TOUCHES                | INT          | INT    | Liczba kontaktów z piłką                                             | NULL                     |
| TOUCHES_OPP_BOX        | INT          | INT    | Liczba kontaktów z piłką w polu karnym przeciwnika                   | NULL                     |
| PASSES_ACCURATE        | INT          | INT    | Liczba celnych podań według Flashscore                               | NULL                     |
| PASSES_ATTEMPTED       | INT          | INT    | Liczba podjętych podań według Flashscore                             | NULL                     |
| KEY_PASSES             | INT          | INT    | Liczba kluczowych podań                                              | NULL                     |
| BIG_CHANCES_CREATED    | INT          | INT    | Liczba stworzonych czystych sytuacji                                 | NULL                     |
| BIG_CHANCES_MISSED     | INT          | INT    | Liczba niewykorzystanych czystych sytuacji                           | NULL                     |
| DRIBBLES_WON           | INT          | INT    | Liczba udanych dryblingów                                            | NULL                     |
| DRIBBLES_ATTEMPTED     | INT          | INT    | Liczba podjętych dryblingów                                          | NULL                     |
| DUELS_WON              | INT          | INT    | Liczba wygranych pojedynków                                          | NULL                     |
| DUELS_TOTAL            | INT          | INT    | Liczba wszystkich pojedynków                                         | NULL                     |
| AERIAL_DUELS_WON       | INT          | INT    | Liczba wygranych pojedynków powietrznych                             | NULL                     |
| AERIAL_DUELS_TOTAL     | INT          | INT    | Liczba wszystkich pojedynków powietrznych                            | NULL                     |
| INTERCEPTIONS          | INT          | INT    | Liczba przechwytów                                                   | NULL                     |
| CLEARANCES             | INT          | INT    | Liczba wybić                                                         | NULL                     |
| GOALS_PREVENTED        | FLOAT        | FLOAT  | Gole zapobiegnięte przez bramkarza; wartość może być ujemna          | NULL                     |
| XGOT_FACED             | FLOAT        | FLOAT  | Expected goals on target oddane na bramkarza                         | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `RESOLVED_PLAYER_ID` → `players(ID)`
- **Unikalny indeks:** `(MATCH_ID, TEAM_ID, FLASH_NAME)` — jeden wiersz kolejki na nazwę Flashscore w meczu i drużynie
- **Indeks:** `(MATCH_ID, TEAM_ID)` — odczyt kolejki meczu i drużyny

**Sposób generowania danych do tabeli:**

Dane wyliczane przez skrypt dopasowania zawodników Flashscore do boxscore Opta.

---

### FOOTBALL_PLAYER_NAME_ALIASES

(Ręczne aliasy nazw zawodników do ponownego dopasowania)


| POLE        | DOMENA      | ZAKRES | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ----------- | ----------- | ------ | -------------------------------------------------- | ------------------------ |
| **ID**      | INT         | INT    | ID aliasu                                          | AUTOMATYCZNIE GENEROWANY |
| *PLAYER_ID* | INT         | INT    | Klucz obcy, powiązanie z tabelą *players*          | NOT NULL                 |
| SOURCE      | VARCHAR(16) | STRING | Źródło aliasu                                      | NOT NULL                 |
| ALIAS_KEY   | VARCHAR(80) | STRING | Znormalizowany klucz nazwy                         | NOT NULL                 |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- **Unikalny indeks:** `(SOURCE, ALIAS_KEY)` — jeden zawodnik na źródło i klucz aliasu

**Sposób generowania danych do tabeli:**

Dane dodawane ręcznie.

---

### FOOTBALL_PLAYER_STATS

(Boxscore meczowy w piłce nożnej)


| POLE                 | DOMENA      | ZAKRES  | UWAGI                                                               | WARTOŚĆ DOMYŚLNA         |
| -------------------- | ----------- | ------- | ------------------------------------------------------------------- | ------------------------ |
| **ID**               | INT         | INT>0   | Klucz główny, automatycznie generowany                              | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*           | INT         | INT>0   | Klucz obcy, powiązanie z tabelą *matches*                           | NULL                     |
| *PLAYER_ID*          | INT         | INT>0   | Klucz obcy, powiązanie z tabelą *players*                           | NULL                     |
| *TEAM_ID*            | INT         | INT>0   | Klucz obcy, powiązanie z tabelą *teams*                             | NULL                     |
| GOALS                | INT         | INT>0   | Liczba goli strzelonych przez zawodnika w meczu                     | -1                       |
| ASSISTS              | INT         | INT>0   | Liczba asyst wykonanych przez zawodnika w meczu                     | -1                       |
| RED_CARDS            | INT         | {0,1}   | Liczba czerwonych kartek otrzymanych przez zawodnika w meczu        | -1                       |
| YELLOW_CARDS         | INT         | {0,1,2} | Liczba żółtych kartek otrzymanych przez zawodnika w meczu           | -1                       |
| CORNERS_WON          | INT         | INT>0   | Liczba rzutów rożnych wygranych przez zawodnika                     | -1                       |
| SHOTS                | INT         | INT>0   | Liczba strzałów oddanych przez zawodnika                            | -1                       |
| SHOTS_ON_TARGET      | INT         | INT>0   | Liczba strzałów na bramkę oddanych przez zawodnika                  | -1                       |
| BLOCKED_SHOTS        | INT         | INT>0   | Liczba zablokowanych strzałów przez zawodnika                       | -1                       |
| PASSES               | INT         | INT>0   | Liczba wszystkich podań wykonanych przez zawodnika                  | -1                       |
| CROSSES              | INT         | INT>0   | Liczba wrzutek wykonanych przez zawodnika                           | -1                       |
| TACKLES              | INT         | INT>0   | Liczba wślizgów wykonanych przez zawodnika                          | -1                       |
| OFFSIDES             | INT         | INT>0   | Liczba sytuacji, w których zawodnik znalazł się na pozycji spalonej | -1                       |
| FOULS_CONCEDED       | INT         | INT>0   | Liczba poprzełnionych fauli przez zawodnika                         | -1                       |
| FOULS_WON            | INT         | INT>0   | Liczba fauli popełnionych na zawodniku                              | -1                       |
| SAVES                | INT         | INT>0   | Liczba obronionych strzałów (dotyczy jedynie bramkarzy)             | -1                       |
| FLASHSCORE_RATING    | FLOAT       | FLOAT   | Ocena zawodnika z Flashscore w tym meczu                           | NULL                     |
| MINUTES_PLAYED       | INT         | INT     | Liczba minut rozegranych przez zawodnika w tym meczu               | NULL                     |
| POSITION             | VARCHAR(16) | STRING  | Kod pozycji zawodnika w tym meczu                                  | NULL                     |
| XG                   | FLOAT       | FLOAT   | Expected goals zawodnika w tym meczu                               | NULL                     |
| XGOT                 | FLOAT       | FLOAT   | Expected goals on target zawodnika w tym meczu                     | NULL                     |
| XA                   | FLOAT       | FLOAT   | Expected assists zawodnika w tym meczu                             | NULL                     |
| TOUCHES              | INT         | INT     | Liczba kontaktów z piłką                                           | NULL                     |
| TOUCHES_OPP_BOX      | INT         | INT     | Liczba kontaktów z piłką w polu karnym przeciwnika                 | NULL                     |
| PASSES_ACCURATE      | INT         | INT     | Liczba celnych podań według Flashscore                             | NULL                     |
| PASSES_ATTEMPTED     | INT         | INT     | Liczba podjętych podań według Flashscore                           | NULL                     |
| KEY_PASSES           | INT         | INT     | Liczba kluczowych podań                                            | NULL                     |
| BIG_CHANCES_CREATED  | INT         | INT     | Liczba stworzonych czystych sytuacji                               | NULL                     |
| BIG_CHANCES_MISSED   | INT         | INT     | Liczba niewykorzystanych czystych sytuacji                         | NULL                     |
| DRIBBLES_WON         | INT         | INT     | Liczba udanych dryblingów                                          | NULL                     |
| DRIBBLES_ATTEMPTED   | INT         | INT     | Liczba podjętych dryblingów                                        | NULL                     |
| DUELS_WON            | INT         | INT     | Liczba wygranych pojedynków                                        | NULL                     |
| DUELS_TOTAL          | INT         | INT     | Liczba wszystkich pojedynków                                       | NULL                     |
| AERIAL_DUELS_WON     | INT         | INT     | Liczba wygranych pojedynków powietrznych                           | NULL                     |
| AERIAL_DUELS_TOTAL   | INT         | INT     | Liczba wszystkich pojedynków powietrznych                          | NULL                     |
| INTERCEPTIONS        | INT         | INT     | Liczba przechwytów                                                 | NULL                     |
| CLEARANCES           | INT         | INT     | Liczba wybić                                                       | NULL                     |
| GOALS_PREVENTED      | FLOAT       | FLOAT   | Gole zapobiegnięte przez bramkarza; wartość może być ujemna        | NULL                     |
| XGOT_FACED           | FLOAT       | FLOAT   | Expected goals on target oddane na bramkarza                       | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- **Unikalny indeks:** `MATCH_ID`, `PLAYER_ID`, `TEAM_ID` (zapobiega duplikatom statystyk dla tego samego zawodnika w danym meczu)

**Sposób generowania danych do tabeli**:

Dane pobierane z internetu (**opta_scrapper.py**); kolumny Flashscore uzupełniają **scrapper.py** i **update_scraper.py**.

---

### FOOTBALL_POINT_ADJUSTMENTS

(Korekty punktowe drużyn w lidze i sezonie, niezależne od wyników meczów)


| POLE         | DOMENA       | ZAKRES | UWAGI                                                       | WARTOŚC DOMYŚLNA         |
| ------------ | ------------ | ------ | ----------------------------------------------------------- | ------------------------ |
| **ID**       | INT          | INT    | ID korekty                                                  | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE_ID*  | INT          | INT    | Klucz obcy, powiązanie z tabelą *leagues*                   | NULL                     |
| *SEASON_ID*  | INT          | INT    | Klucz obcy, powiązanie z tabelą *seasons*                   | NULL                     |
| *TEAM_ID*    | INT          | INT    | Klucz obcy, powiązanie z tabelą *teams*                     | NULL                     |
| POINTS_DELTA | INT          | INT    | Liczba punktów doliczanych albo odejmowanych drużynie       | NULL                     |
| REASON       | VARCHAR(255) | STRING | Powód korekty                                               | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)`
- Klucz obcy: `SEASON_ID` → `seasons(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- **Indeks:** `(LEAGUE_ID, SEASON_ID)` — odczyt korekt danej ligi i sezonu

**Sposób generowania danych do tabeli:**

Dane dodawane ręcznie.

---

### FOOTBALL_SPECIAL_ROUND_ADD

(rundy specjalne w piłce - dodatkowe informacje (głównie chodzi o puchary))


| POLE                   | DOMENA | ZAKRES | UWAGI                                                                                                                                                     | WARTOŚC DOMYŚLNA         |
| ---------------------- | ------ | ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**                 | INT    | INT    | ID dodatkowych danych meczowych w piłce                                                                                                                   | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*             | INT    | INT    | Klucz obcy, powiązanie z tabelą *matches*                                                                                                                 | NULL                     |
| OT                     | INT    | {0,1}  | Flaga, czy w meczu odbyła się dogrywka (teoretycznie z aktualną strukturą bazy to flaga zawsze będzie równa 1, jednak w przyszłości może się to zmienić!) | 1                        |
| PEN                    | INT    | {0,1}  | Flaga, czy w meczu odbyła się seria jedynastek                                                                                                            | 0                        |
| home_team_goals_post_ot | INT    | INT    | Liczba bramek strzelona przez drużynę gospodarzy podczas regularnego czasu gry                                                                            | NULL                     |
| away_team_goals_post_ot | INT    | INT    | Liczba bramek strzelona przez drużynę gości podczas regularnego czasu gry                                                                                 | NULL                     |
| home_team_pen_score    | INT    | INT    | Liczba trafionych karnych przez gospodarzy w ramach konkursu jedynastek                                                                                   | NULL                     |
| away_team_pen_score    | INT    | INT    | Liczba trafionych karnych przez gości w ramach konkursu jedynastek                                                                                        | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`

**Sposób generowania danych do tabeli**:

Dane do tabeli **BĘDĄ** (jeszcze aktualnie nie są) naliczane w ramach scrapperów (głównie **scrapper.py** oraz **update_scrapper.py**)

---

### FOOTBALL_TABLE_ZONES

(Strefy miejsc w tabeli piłkarskiej dla ligi i sezonu)


| POLE               | DOMENA      | ZAKRES | UWAGI                                                          | WARTOŚC DOMYŚLNA         |
| ------------------ | ----------- | ------ | -------------------------------------------------------------- | ------------------------ |
| **ID**             | INT         | INT    | ID strefy                                                      | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE_ID*        | INT         | INT    | Klucz obcy, powiązanie z tabelą *leagues*                      | NULL                     |
| *SEASON_ID*        | INT         | INT    | Klucz obcy, powiązanie z tabelą *seasons*                      | NULL                     |
| POSITION_FROM      | INT         | INT    | Pierwsze miejsce tabeli objęte strefą                          | NULL                     |
| POSITION_TO        | INT         | INT    | Ostatnie miejsce tabeli objęte strefą                          | NULL                     |
| ZONE_KIND          | VARCHAR(32) | STRING | Rodzaj strefy miejsca (puchar, awans albo spadek)              | NULL                     |
| BAND               | VARCHAR(16) | STRING | Pas tabeli, którego dotyczy strefa (góra albo dół)             | NULL                     |
| STAGE              | VARCHAR(32) | STRING | Dodatkowy etap strefy; puste, gdy miejsce nie ma takiego etapu | NULL                     |
| *TARGET_LEAGUE_ID* | INT         | INT    | Klucz obcy, liga docelowa strefy, powiązanie z tabelą *leagues* | NULL                     |
| SORT_ORDER         | INT         | INT    | Kolejność strefy w zestawie ligi i sezonu                      | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)`
- Klucz obcy: `SEASON_ID` → `seasons(ID)`
- Klucz obcy: `TARGET_LEAGUE_ID` → `leagues(ID)`
- **Unikalny indeks:** `(LEAGUE_ID, SEASON_ID, POSITION_FROM)` — jedna strefa od danego miejsca w lidze i sezonie
- **Indeks:** `(LEAGUE_ID, SEASON_ID)` — odczyt stref danej ligi i sezonu

**Sposób generowania danych do tabeli:**

Dane dodawane ręcznie.

---

### HOCKEY_MATCH_EVENTS

(zdarzenia występujące w danym meczu hokejowym)


| POLE        | DOMENA       | ZAKRES      | UWAGI                                                                                                                                                                         | WARTOŚC DOMYŚLNA         |
| ----------- | ------------ | ----------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**      | INT          | INT         | ID kuponu                                                                                                                                                                     | AUTOMATYCZNIE GENEROWANY |
| *EVENT_ID*  | INT          | INT         | Klucz obcy, powiązanie z tabelą *events*                                                                                                                                      | NULL                     |
| *MATCH_ID*  | INT          | INT         | Klucz obcy, powiązanie z tabelą *matches*                                                                                                                                     | NULL                     |
| *TEAM_ID*   | INT          | INT         | Klucz obcy, powiązanie z tabelą *teams*                                                                                                                                       | NULL                     |
| *PLAYER_ID* | INT          | INT         | Klucz obcy, powiązanie z tabelą *players*                                                                                                                                     | NULL                     |
| PERIOD      | INT          | {1,2,3,4,5} | Tercja, w której zdarzenie miało miejsce. Jeśli PERIOD = 4 to zdarzenie miało miejsce w dogrywce, jeśli 5 - w rzutach karnych                                                 | NULL                     |
| EVENT_TIME  | VARCHAR(9)   | <20:00:00   | Czas w tercji, w którym zdarzenie miało miejsce. W karnych rundy konwertowane są na czas w następujący sposób: 1 runda karnych -> 00:00:01, 2 runda karnych -> 00:00:02, etc. | NULL                     |
| PP_FLAG     | INT          | {0,1}       | Czy gol padł w przewadze? (1 - tak, 0 - nie)                                                                                                                                  | NULL                     |
| EN_FLAG     | INT          | {0,1}       | Czy gol padł do pustej bramki? (1 - tak, 0 - nie)                                                                                                                             | NULL                     |
| DESCRPTION  | VARCHAR(100) | STRING      | Opis zdarzenia (np. kto asystował)                                                                                                                                            | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `EVENT_ID` → `events(ID)`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`

**Sposób generowania danych do tabeli**:
Dane do tabeli dodawane są bezpośrednio przy pomocy modułu **nhl_all_scraper.py**

---

### HOCKEY_MATCH_PLAYER_STATS

(statystyki każdego gracza w danym meczu)


| POLE            | DOMENA      | ZAKRES     | UWAGI                                                                                                                                                                  | WARTOŚC DOMYŚLNA         |
| --------------- | ----------- | ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**          | INT         | INT        | ID statystyk danego zawodnika w danym meczu hokejowym                                                                                                                  | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*      | INT         | INT        | Klucz obcy, powiązanie z tabelą *matches*                                                                                                                              | NULL                     |
| *PLAYER_ID*     | INT         | INT        | Klucz obcy, powiązanie z tabelą *players*                                                                                                                              | NULL                     |
| *TEAM_ID*       | INT         | INT        | Klucz obcy, powiązanie z tabelą *teams*                                                                                                                                | NULL                     |
| GOALS           | INT         | >=0        | Liczba bramek strzelona przez hokeistę                                                                                                                                 | NULL                     |
| ASSISTS         | INT         | >=0        | Liczba asysty zdobyta przez hokeistę                                                                                                                                   | NULL                     |
| POINTS          | INT         | >=0        | Liczba punktów kanadyjskich (GOALS + ASSISTS)                                                                                                                          | NULL                     |
| PLUS_MINUS      | INT         | INT        | Indywidualna statystyka w hokeju na lodzie, która stanowi punktację liczoną za przebywanie na lodzie w momencie zdobycia (+) i straty gola (-) przez drużynę zawodnika | NULL                     |
| PENALTY_MINUTES | INT         | >=0        | Liczba minut spędzonych na ławce kar przez zawodnika                                                                                                                   | NULL                     |
| SOG             | INT         | >=0        | Liczba CELNYCH strzałów na bramkę                                                                                                                                      | NULL                     |
| BLOCKED         | INT         | >=0        | Liczba zablokowanych strzałów (zawodnik z pola)                                                                                                                        | NULL                     |
| SHOTS_ACC       | FLOAT       | [0,100]"%" | Celność strzałów                                                                                                                                                       | NULL                     |
| TURNOVERS       | INT         | >=0        | Liczba straconych "posiadań" przez zawodnika (utraty krążka wynikające z błędu własnego)                                                                               | NULL                     |
| STEALS          | INT         | >=0        | Liczba przechwytów                                                                                                                                                     | NULL                     |
| FACEOFF         | INT         | >=0        | Liczba wznowień, w których zawodnik brał udział                                                                                                                        | NULL                     |
| FACEOFF_WON     | INT         | >=0        | Liczba wznowień wygranych przez zawodnika                                                                                                                              | NULL                     |
| FACEOFF_ACC     | FLOAT       | [0,100]"%" | Skuteczność wznowień                                                                                                                                                   | NULL                     |
| HITS            | INT         | >=0        | Liczba legalnych uderzeń wykonanych przez gracza                                                                                                                       | NULL                     |
| TOI             | VARCHAR(9)  | >=0        | Czas spędzony przez gracza na lodzie (TOI = Time On Ice)                                                                                                               | NULL                     |
| SHOTS_AGAINST   | INT         | >=0        | Liczba strzałów oddanych przez przeciwników na bramkę danego zawodnika (TYLKO BRAMKARZE)                                                                               | NULL                     |
| SHOTS_SAVED     | INT         | >=0        | Liczba obronionych strzałów (TYLKO BRAMKARZE)                                                                                                                          | NULL                     |
| SAVES_ACC       | INT         | >=0        | Skuteczność obron (TYLKO BRAMKARZE)                                                                                                                                    | NULL                     |
| TOI_STR         | VARCHAR(10) | STRING     | Prezentacja TOI w formie stringa (były problemy z formtowaniem więc załatwiłem to przez dodatkową kolumnę, nieoptymalnie, ale na razie niech będzie)                   | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- **Unikalny indeks**: `MATCH_ID`, `PLAYER_ID` (zapobiega duplikatom statystyk dla tego samego zawodnika w danym meczu)

**Sposób generowania danych do tabeli**:
Dane do tabeli dodawane są bezpośrednio przy pomocy modułu **nhl_all_scraper.py**

---

### HOCKEY_MATCH_ROSTERS

(dodatkowe statystyki specyficzne dla meczu hokejowego)


| POLE        | DOMENA     | ZAKRES            | UWAGI                                                                                                              | WARTOŚC DOMYŚLNA         |
| ----------- | ---------- | ----------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------ |
| **ID**      | INT        | INT               | ID dodatkowych statystyk hokejowych dla danego meczu                                                               | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*  | INT        | INT               | Klucz obcy, powiązanie z tabelą *matches*                                                                          | NULL                     |
| *PLAYER_ID* | INT        | INT               | Klucz obcy, powiązanie z tabelą *players*                                                                          | NULL                     |
| *TEAM_ID*   | INT        | INT               | Klucz obcy, powiązanie z tabelą *teams*                                                                            | NULL                     |
| POSITION    | VARCHAR(5) | {G, D, LW, C, RW} | Pozycja zawodnika na lodzie (G - bramkarz, D - obrońca, LW - lewy skrzydłowy, C - środkowy, RW - prawy skrzydłowy) | NULL                     |
| LINE        | INT        | {1,2,3,4}         | Linia, w której gra zawodnik                                                                                       | NULL                     |
| NUMBER      | INT        | [0, 99]           | Numer na koszulce zawodnika                                                                                        | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- **Unikalny indeks**: `MATCH_ID`, `PLAYER_ID` (zapobiega duplikatom składu dla tego samego zawodnika w danym meczu)

**Sposób generowania danych do tabeli**:

Dane do tabeli dodawane są bezpośrednio przy pomocy modułu **nhl_all_scraper.py**

---

### HOCKEY_MATCHES_ADD

(dodatkowe statystyki specyficzne dla meczu hokejowego)


| POLE                   | DOMENA | ZAKRES  | UWAGI                                                                                                                     | WARTOŚC DOMYŚLNA         |
| ---------------------- | ------ | ------- | ------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**                 | INT    | INT     | ID dodatkowych statystyk hokejowych dla danego meczu                                                                      | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*             | INT    | INT     | Klucz obcy, powiązanie z tabelą *matches*                                                                                 | NULL                     |
| OT                     | INT    | {0,1}   | Czy była dogrywka? (0 - nie, 1 - tak)                                                                                     | NULL                     |
| SO                     | INT    | {0,1}   | Czy były rzuty karne (0 - nie, 1 - tak, tylko sezon zasadniczy)                                                           | NULL                     |
| home_team_pp_goals     | INT    | >= 0    | Liczba bramek zdobytych w przewadze przez drużynę gospodarzy                                                              | NULL                     |
| away_team_pp_goals     | INT    | >= 0    | Liczba bramek zdobytych w przewadze przez drużynę gości                                                                   | NULL                     |
| home_team_sh_goals     | INT    | >= 0    | Liczba bramek zdobytych w osłabieniu przez drużynę gospodarzy                                                             | NULL                     |
| away_team_sh_goals     | INT    | >= 0    | Liczba bramek zdobytych w osłabieniu przez drużynę gości                                                                  | NULL                     |
| home_team_shots_acc    | FLOAT  | [0,100] | Skuteczność strzałów drużyny gospodarzy liczona jako liczba bramek dzielona na liczbę strzałów celnych                    | NULL                     |
| away_team_shots_acc    | FLOAT  | [0,100] | Skuteczność strzałów drużyny gości liczona jako liczba bramek dzielona na liczbę strzałów celnych                         | NULL                     |
| home_team_saves        | INT    | >= 0    | Liczba strzałów obronionych przez gospodarzy                                                                              | NULL                     |
| away_team_saves        | INT    | >= 0    | Liczba strzałów obronionych przez gości                                                                                   | NULL                     |
| home_team_saves_acc    | FLOAT  | [0,100] | Skuteczność obron drużyny gospodarzy liczona jako liczba obron dzielona na liczbę strzałów celnych                        | NULL                     |
| away_team_saves_acc    | FLOAT  | [0,100] | Skuteczność obron drużyny gości liczona jako liczba obron dzielona na liczbę strzałów celnych                             | NULL                     |
| home_team_pp_acc       | FLOAT  | [0,100] | Skuteczność gier w przewadze drużyny gospodarzy liczona jako liczba strzelonych bramek w przewadze przez liczbę przewag   | NULL                     |
| away_team_pp_acc       | FLOAT  | [0,100] | Skuteczność gier w przewadze drużyny gości liczona jako liczba strzelonych bramek w przewadze przez liczbę przewag        | NULL                     |
| home_team_pk_acc       | FLOAT  | [0,100] | Skuteczność gier w osłabieniu drużyny gospodarzy liczona jako liczba straconych bramek w osłabieniu przez liczbę osłabień | NULL                     |
| away_team_pk_acc       | FLOAT  | [0,100] | Skuteczność gier w osłabieniu drużyny gości liczona jako liczba straconych bramek w osłabieniu przez liczbę osłabień      | NULL                     |
| home_team_faceoffs     | INT    | >= 0    | Liczba wygranych wznowień przez gospodarzy                                                                                | NULL                     |
| away_team_faceoffs     | INT    | >= 0    | Liczba wygranych wznowień przez gości                                                                                     | NULL                     |
| home_team_faceoffs_acc | FLOAT  | [0,100] | Skuteczność wygranych wznowień przez gospodarzy                                                                           | NULL                     |
| away_team_faceoffs_acc | FLOAT  | [0,100] | Skuteczność wygranych wznowień przez gości                                                                                | NULL                     |
| home_team_hits         | INT    | >= 0    | Liczba uderzeń wykonanych przez gospodarzy                                                                                | NULL                     |
| away_team_hits         | INT    | >= 0    | Liczba uderzeń wykonanych przez gości                                                                                     | NULL                     |
| home_team_to           | INT    | >= 0    | Liczba strat popełnionych przez gospodarzy                                                                                | NULL                     |
| away_team_to           | INT    | >= 0    | Liczba strat popełnionych przez gości                                                                                     | NULL                     |
| home_team_en           | INT    | >= 0    | Liczba goli zdobytych na pustą bramkę (en - empty net) przez gospodarzy                                                   | NULL                     |
| away_team_en           | INT    | >= 0    | Liczba goli zdobytych na pustą bramkę (en - empty net) przez gości                                                        | NULL                     |
| OTwinner               | INT    | {1,2,3} | Wynik dogrywki (1 - gospodarz wygrał, 2 - gość wygrał, 3 - rozstrzygnięcie dopiero w karnych)                             | NULL                     |
| SOwinner               | INT    | {0,1,2} | Wynik karnych (0 - brak karnych, 1 - gospdoarz wygrał, 2 - gość wygrał)                                                   | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`

**Sposób generowania danych do tabeli**:

Dane do tabeli dodawane są bezpośrednio przy pomocy modułu **nhl_all_scraper.py**

---

### HOCKEY_PREDICTION_RUNS

(Snapshot prawdopodobieństw rynków drużynowych dla jednego etapu predykcji meczu)


| POLE                   | DOMENA      | ZAKRES           | UWAGI                                              | WARTOŚĆ DOMYŚLNA         |
| ---------------------- | ----------- | ---------------- | -------------------------------------------------- | ------------------------ |
| **ID**                 | INT         | INT              | ID snapshotu                                       | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*             | INT         | INT              | Klucz obcy, powiązanie z tabelą *matches*          | NULL                     |
| *MODEL_ID*             | INT         | INT              | Klucz obcy, powiązanie z tabelą *models*           | NULL                     |
| STAGE                  | VARCHAR(20) | {initial, final} | Etap predykcji                                     | NOT NULL                 |
| MARKET_PROBABILITIES   | JSON        | JSON             | Snapshot prawdopodobieństw rynków                  | NULL                     |
| CREATED_AT             | TIMESTAMP   | DATETIME         | Czas zapisu snapshotu                              | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `MODEL_ID` → `models(ID)`
- **Unikalny indeks:** `(MATCH_ID, MODEL_ID, STAGE)` — jeden snapshot etapu na mecz i model
- Indeks: `idx_hockey_prediction_runs_match_id` (`MATCH_ID`)
- Indeks: `idx_hockey_prediction_runs_model_id` (`MODEL_ID`)

**Sposób generowania danych do tabeli:**

Tabela zostaje w bazie. Moduł predykcji meczów NHL jej nie zapisuje i nie czyta.

---

### HOCKEY_PROBABLE_LINEUPS

(Skład drużyny hokejowej na jej najbliższy mecz)


| POLE                | DOMENA      | ZAKRES                 | UWAGI                                              | WARTOŚĆ DOMYŚLNA              |
| ------------------- | ----------- | ---------------------- | -------------------------------------------------- | ----------------------------- |
| **ID**              | INT         | INT                    | ID wiersza składu                                  | AUTOMATYCZNIE GENEROWANY      |
| *MATCH_ID*          | INT         | INT                    | Klucz obcy, powiązanie z tabelą *matches*          | NULL                          |
| *TEAM_ID*           | INT         | INT                    | Klucz obcy, powiązanie z tabelą *teams*            | NULL                          |
| *PLAYER_ID*         | INT         | INT                    | Klucz obcy, powiązanie z tabelą *players*          | NULL                          |
| POSITION            | VARCHAR(5)  | {G, D, LW, C, RW}      | Pozycja na lodzie                                  | NULL                          |
| LINE                | INT         | {1, 2, 3, 4}           | Linia w grze równowartej                           | NULL                          |
| PP_UNIT             | INT         | {0, 1, 2}              | Jednostka gry w przewadze                          | NULL                          |
| IS_STARTING_GOALIE  | INT         | {0, 1}                 | Czy bramkarz jest starterem (1 - tak)              | NULL                          |
| CONFIDENCE          | FLOAT       | [0, 1]                 | Udział zawodnika w ostatnich składach              | NULL                          |
| START_PROBABILITY   | FLOAT       | [0, 1]                 | Prawdopodobieństwo startu bramkarza                | NULL                          |
| SOURCE              | VARCHAR(20) | {MODEL, EXTERNAL, CONFIRMED} | Źródło składu                                | NOT NULL                      |
| CREATED_AT          | TIMESTAMP   | DATETIME               | Czas utworzenia wiersza                            | CURRENT_TIMESTAMP             |
| UPDATED_AT          | TIMESTAMP   | DATETIME               | Czas ostatniej zmiany wiersza                      | CURRENT_TIMESTAMP ON UPDATE   |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- **Unikalny indeks:** `(TEAM_ID, PLAYER_ID)` — jeden bieżący wiersz zawodnika w drużynie
- Indeks: `idx_hockey_probable_lineups_match_id` (`MATCH_ID`)
- Indeks: `idx_hockey_probable_lineups_player_id` (`PLAYER_ID`)

**Sposób generowania danych do tabeli:**

Tabela zostaje w bazie. Moduł predykcji meczów NHL jej nie zapisuje i nie czyta. Skład na mecz bierze z `hockey_rosters`.

---

### HOCKEY_ROSTERS

(aktualne składy drużyn hokejowych)


| POLE        | DOMENA     | ZAKRES            | UWAGI                                                                                                                                                                              | WARTOŚC DOMYŚLNA         |
| ----------- | ---------- | ----------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**      | INT        | INT               | ID przewidywane składu                                                                                                                                                             | AUTOMATYCZNIE GENEROWANY |
| *PLAYER_ID* | INT        | INT               | Klucz obcy, powiązanie z tabelą *players*                                                                                                                                          | NULL                     |
| *TEAM_ID*   | INT        | INT               | Klucz obcy, powiązanie z tabelą *teams*                                                                                                                                            | NULL                     |
| LINE        | INT        | {1,2,3,4}         | Linia, w której gra zawodnik                                                                                                                                                       | NULL                     |
| NUMBER      | INT        | [0, 99]           | Numer na koszulce zawodnika                                                                                                                                                        | NULL                     |
| POSITION    | VARCHAR(5) | {G, D, LW, C, RW} | Pozycja zawodnika na lodzie (G - bramkarz, D - obrońca, LW - lewy skrzydłowy, C - środkowy, RW - prawy skrzydłowy)                                                                 | NULL                     |
| PP          | INT        | {0, 1, 2}         | Czy zawodnik jest przypisany do gry w przewadze? (1 - przypisany do pierwszej linii przewagi (1PP), 2 - przypisany do drugiej linii przewagi (PP2), 0 - nieprzypisany do przewagi) | NULL                     |
| IS_INJURED  | INT        | {0, 1}            | Czy zawodnik jest kontuzjowany? (0 - nie, 1 - tak)                                                                                                                                 | NULL                     |
| INJURY_STATUS | VARCHAR(30) | STRING          | Krótki status kontuzji                                                                                                                                                             | NULL                     |
| INJURY_NOTE | VARCHAR(200) | STRING          | Notatka o kontuzji                                                                                                                                                                 | NULL                     |
| UPDATED_AT  | TIMESTAMP  | DATETIME          | Czas ostatniej zmiany wiersza                                                                                                                                                      | CURRENT_TIMESTAMP ON UPDATE |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- **Unikalny indeks:** `PLAYER_ID, TEAM_ID` (zapobiega duplikatom graczy w składzie drużyny)

**Sposób generowania danych do tabeli**:

Dane pobierane od NHL (bieżący skład drużyny, w tym status kontuzji). Predykcja meczu czyta tę tabelę: bramkarz linii 1 broni, bramkarz linii 2 jest rezerwowym, linia 0 i kontuzjowani zostają poza składem.

---

### HOCKEY_TEAM_ARENAS

(Współrzędne i strefa czasowa lodowiska drużyny hokejowej)


| POLE       | DOMENA      | ZAKRES | UWAGI                                         | WARTOŚĆ DOMYŚLNA         |
| ---------- | ----------- | ------ | --------------------------------------------- | ------------------------ |
| ***TEAM_ID*** | INT      | INT    | Klucz główny i obcy, powiązanie z tabelą *teams* | NOT NULL              |
| LATITUDE   | FLOAT       | FLOAT  | Szerokość geograficzna lodowiska, stopnie północne | NULL                  |
| LONGITUDE  | FLOAT       | FLOAT  | Długość geograficzna lodowiska, stopnie wschodnie | NULL                  |
| TIMEZONE   | VARCHAR(40) | STRING | Strefa czasowa lodowiska w nazwie IANA        | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `TEAM_ID`
- Klucz obcy: `TEAM_ID` → `teams(ID)`

**Sposób generowania danych do tabeli:**

Dane dodawane ręcznie.

---

### LEAGUES

(spis analizowanych lig)


| POLE                | DOMENA      | ZAKRES                | UWAGI                                                                                    | WARTOŚC DOMYŚLNA         |
| ------------------- | ----------- | --------------------- | ---------------------------------------------------------------------------------------- | ------------------------ |
| **ID**              | INT         | INT                   | ID ligi                                                                                  | AUTOMATYCZNIE GENEROWANY |
| *SPORT_ID*          | INT         | INT                   | Klucz obcy, powiązanie z tabelą *sports*                                                 | NULL                     |
| *COUNTRY*           | INT         | INT                   | Klucz obcy, powiązanie z tabelą *countries*                                              | NULL                     |
| *CURRENT_SEASON_ID* | INT         | INT                   | Klucz obcy, powiązanie z tabelą *seasons*                                                | NULL                     |
| NAME                | VARCHAR(45) | STRING                | Nazwa drużyny w języku polskim                                                           | NULL                     |
| LAST_UPDATE         | DATETIME    | DATE                  | Ostatnia aktualizacja danych ligowych (jakichkolwiek, nawet fauli w meczu X)             | NULL                     |
| ACTIVE              | INT         | {0, 1}                | Czy liga aktualnie analizowana przez system? (0 - nie, 1 - tak)                          | NULL                     |
| TIER                | INT         | {1, 2, 100, 101, 102} | Poziom rozgrywky ligi (100 - Liga Mistrzów, 101 - Liczba Europy, 102 - Liga Konferencji) | NULL                     |
| HAS_PLAYER_STATS    | INT         | {0, 1}                | Czy liga posiada statystyki zawodników? (0 - nie, 1 - tak)                                    | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `SPORT_ID` → `sports(ID)`
- Klucz obcy: `COUNTRY` → `countries(ID)`
- Klucz obcy: `CURRENT_SEASON_ID` → `seasons(ID)`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### MATCHES

(wszystkie analizowane mecze)


| POLE            | DOMENA     | ZAKRES               | UWAGI                                                                                                                                                                                                                                                                                                                                                                          | WARTOŚC DOMYŚLNA         |
| --------------- | ---------- | -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------ |
| **ID**          | INT        | INT                  | ID meczu                                                                                                                                                                                                                                                                                                                                                                       | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE*        | INT        | INT                  | Klucz obcy, powiązanie z tabelą *leagues*                                                                                                                                                                                                                                                                                                                                      | NULL                     |
| *SEASON*        | INT        | INT                  | Klucz obcy, powiązanie z tabelą *seasons*                                                                                                                                                                                                                                                                                                                                      | NULL                     |
| *HOME_TEAM*     | INT        | INT                  | Klucz obcy, powiązanie z tabelą *teams*                                                                                                                                                                                                                                                                                                                                        | NULL                     |
| *AWAY_TEAM*     | INT        | INT                  | Klucz obcy, powiązanie z tabelą *teams*                                                                                                                                                                                                                                                                                                                                        | NULL                     |
| *SPORT_ID*      | INT        | INT                  | Klucz obcy, powiązanie z tabelą *sports*                                                                                                                                                                                                                                                                                                                                       | NULL                     |
| GAME_DATE       | DATETIME   | DATETIME             | Termin rozgrywanego meczu                                                                                                                                                                                                                                                                                                                                                      | NULL                     |
| ROUND           | INT        | [0,100] ^ [900,1000] | Runda, w ramach której rozgegrano mecz. Runda 100 jako runda specjalna dla lig, które nie posiadają jednoznacznego podziału na rundy (NHL, MLS). Rundy od 900 to rundy specjalne zawierające informację o momencie fazy pucharowej, w której mecz został rozegrany (wsparcie dla meczów max 1/32 finału, BO7). Dokładny opis znajduje się w komentarzu do pola w bazie danych. | NULL                     |
| RESULT          | VARCHAR(1) | {'X', '0', '1', '2'} | Wynik spotkania ('0' - brak rezultatu w bazie / jeszcze nie rozegrano, '1' - gospodarz wygrał, '2' - gość wygrał, 'X' - remis )                                                                                                                                                                                                                                                | NULL                     |
| HOME_TEAM_GOALS | INT        | INT                  | Liczba bramek zdobyta przez gospodarza                                                                                                                                                                                                                                                                                                                                         | NULL                     |
| AWAY_TEAM_GOALS | INT        | INT                  | Liczba bramek zdobyta przez gościa                                                                                                                                                                                                                                                                                                                                             | NULL                     |
| HOME_TEAM_XG    | FLOAT      | >=0.00               | Współczynnik expected goals(xG) dla drużyny gospodarza                                                                                                                                                                                                                                                                                                                         | NULL                     |
| AWAY_TEAM_XG    | FLOAT      | >=0.00               | Współczynnik expected goals(xG) dla drużyny gościa                                                                                                                                                                                                                                                                                                                             | NULL                     |
| HOME_TEAM_BP    | INT        | INT                  | Posiadanie piłki gospodarza                                                                                                                                                                                                                                                                                                                                                    | NULL                     |
| AWAY_TEAM_BP    | INT        | INT                  | Posiadanie piłki gościa                                                                                                                                                                                                                                                                                                                                                        | NULL                     |
| HOME_TEAM_SC    | INT        | INT                  | Liczba strzałów (wszystkich) gospodarza                                                                                                                                                                                                                                                                                                                                        | NULL                     |
| AWAY_TEAM_SC    | INT        | INT                  | Liczba strzałów (wszystkich) gościa                                                                                                                                                                                                                                                                                                                                            | NULL                     |
| HOME_TEAM_SOG   | INT        | INT                  | Liczba strzałów NA BRAMKĘ gospodarza                                                                                                                                                                                                                                                                                                                                           | NULL                     |
| AWAY_TEAM_SOG   | INT        | INT                  | Liczba strzałów NA BRAMKĘ gościa                                                                                                                                                                                                                                                                                                                                               | NULL                     |
| HOME_TEAM_FK    | INT        | INT                  | Liczba rzutów wolnych wykonanych przez gospodarza                                                                                                                                                                                                                                                                                                                              | NULL                     |
| AWAY_TEAM_FK    | INT        | INT                  | Liczba rzutów wolnych wykonanych przez gościa                                                                                                                                                                                                                                                                                                                                  | NULL                     |
| HOME_TEAM_CK    | INT        | INT                  | Liczba rzutów rożnych wykonanych przez gospodarza                                                                                                                                                                                                                                                                                                                              | NULL                     |
| AWAY_TEAM_CK    | INT        | INT                  | Liczba rzutów rożnych wykonanych przez gościa                                                                                                                                                                                                                                                                                                                                  | NULL                     |
| HOME_TEAM_OFF   | INT        | INT                  | Liczba spalonych popełnionych przez gospodarza                                                                                                                                                                                                                                                                                                                                 | NULL                     |
| AWAY_TEAM_OFF   | INT        | INT                  | Liczba spalonych popełnionych przez gościa                                                                                                                                                                                                                                                                                                                                     | NULL                     |
| HOME_TEAM_FOULS | INT        | INT                  | Liczba fauli popełnionych przez gospodarza                                                                                                                                                                                                                                                                                                                                     | NULL                     |
| AWAY_TEAM_FOULS | INT        | INT                  | Liczba fauli popełnionych przez gościa                                                                                                                                                                                                                                                                                                                                         | NULL                     |
| HOME_TEAM_YC    | INT        | INT                  | Liczba żółtych kartek gospodarza                                                                                                                                                                                                                                                                                                                                               | NULL                     |
| AWAY_TEAM_YC    | INT        | INT                  | Liczba żółtych kartek gościa                                                                                                                                                                                                                                                                                                                                                   | NULL                     |
| HOME_TEAM_RC    | INT        | INT                  | Liczba czerwonych kartek gospodarza                                                                                                                                                                                                                                                                                                                                            | NULL                     |
| AWAY_TEAM_RC    | INT        | INT                  | Liczba czerwonych kartek gościa                                                                                                                                                                                                                                                                                                                                                | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEAGUE` → `leagues(ID)`
- Klucz obcy: `SEASON` → `seasons(ID)`
- Klucz obcy: `HOME_TEAM` → `teams(ID)`
- Klucz obcy: `AWAY_TEAM` → `teams(ID)`
- Klucz obcy: `SPORT_ID` → `sports(ID)`
- **Unikalny indeks:** `(HOME_TEAM, AWAY_TEAM, GAME_DATE)` – nie mogą istnieć dwa różne mecze w tym samym momencie dla
tych samych druzyn

**Sposób generowania danych do tabeli**:

Dane do tabeli dodawwane w ramach wszystkich scrapperów dotyczących meczów (**scrapper.py**, **scrapper_wrapper.py**, **nhl_all_scrapper.py** )

---

### MATCH_MODEL_ASSESSMENTS

(Oceny meczów po fakcie z modeli assessment)


| POLE                             | DOMENA       | ZAKRES  | UWAGI                                                                                                                                                         | WARTOŚC DOMYŚLNA         |
| -------------------------------- | ------------ | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**                           | INT          | INT     | ID oceny                                                                                                                                                      | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*                       | INT          | INT     | Klucz obcy, powiązanie z tabelą *matches*                                                                                                                     | NOT NULL                 |
| *MODEL_ID*                       | INT          | INT     | Klucz obcy, powiązanie z tabelą *models* (musi być aktywny przy zapisie)                                                                                      | NOT NULL                 |
| MODEL_VERSION                    | VARCHAR(64)  | STRING  | Wersja artefaktu / konfiguracji modelu (np. `1.0.0`)                                                                                                           | NOT NULL                 |
| SPORT_ID                         | INT          | INT     | Sport meczu (denormalizacja z kontekstu modelu; spójność z `matches.sport_id`)                                                                                | NOT NULL                 |
| ASSESSMENT_TYPE                  | VARCHAR(64)  | STRING  | Typ oceny (np. `PLAYED_BETTER`); pozwala rozróżnić kolejne rodziny assessmentów                                                                               | NOT NULL                 |
| HOME_PLAYED_BETTER_PROBABILITY   | FLOAT        | [0, 1]  | Prawdopodobieństwo, że gospodarz zagrał lepiej                                                                                                                | NOT NULL                 |
| DRAW_PROBABILITY                 | FLOAT        | [0, 1]  | Prawdopodobieństwo remisu jakości gry                                                                                                                         | NOT NULL                 |
| AWAY_PLAYED_BETTER_PROBABILITY   | FLOAT        | [0, 1]  | Prawdopodobieństwo, że gość zagrał lepiej                                                                                                                     | NOT NULL                 |
| FINAL_ASSESSMENT                 | VARCHAR(32)  | STRING  | Wybrana etykieta końcowa (`HOME_PLAYED_BETTER` / `DRAW` / `AWAY_PLAYED_BETTER`)                                                                               | NOT NULL                 |
| CONFIDENCE                       | FLOAT        | [0, 1]  | Różnica między najwyższym a drugim prawdopodobieństwem (pewnność decyzji)                                                                                     | NULL                     |
| DOMINANCE_SCORE                  | FLOAT        | FLOAT   | Surowy score dominacji gospodarza z labelera (ważona różnica feature’ów)                                                                                      | NULL                     |
| FEATURE_SNAPSHOT                 | JSON         | JSON    | Snapshot feature’ów użytych przy ocenie (audyt / debug)                                                                                                       | NULL                     |
| ARTIFACT_PATH                    | VARCHAR(255) | STRING  | Ścieżka do katalogu artefaktów modelu użytego przy ocenie                                                                                                     | NULL                     |
| CREATED_AT                       | TIMESTAMP    | DATETIME| Data utworzenia wiersza                                                                                                                                       | CURRENT_TIMESTAMP        |
| UPDATED_AT                       | TIMESTAMP    | DATETIME| Data ostatniej aktualizacji (upsert)                                                                                                                          | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)` (`fk_match_model_assessments_match`)
- Klucz obcy: `MODEL_ID` → `models(ID)` (`fk_match_model_assessments_model`)
- **Unikalny indeks:** `unique_match_model_assessment` (`MATCH_ID`, `MODEL_ID`, `MODEL_VERSION`, `ASSESSMENT_TYPE`)
- Indeks: `idx_match_model_assessments_match_id` (`MATCH_ID`)
- Indeks: `idx_match_model_assessments_model_id` (`MODEL_ID`)

**Sposób generowania danych do tabeli:**

Dane wyliczane przez pipeline ML i zapisywane do bazy.

---

### MODELS

(lista stworzonych modeli predykcyjnych)


| POLE       | DOMENA      | ZAKRES | UWAGI                                                                                                          | WARTOŚC DOMYŚLNA         |
| ---------- | ----------- | ------ | -------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**     | INT         | INT    | Klucz główny, automatycznie generowany                                                                         | AUTOMATYCZNIE GENEROWANE |
| NAME       | VARCHAR(50) | STRING | Nazwa modelu predykcyjnego                                                                                     | NULL                     |
| ACTIVE     | INT         | {0, 1} | Flaga aktywności modelu (0 - nieaktywny, 1 - aktywny). Tylko aktywne modele są używane do generowania zakładów | NULL                     |
| *SPORT_ID* | INT         | INT    | Klucz obcy, powiązanie z tabelą *sports*                                                                       | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Indeks unikalny: `ID_UNIQUE` (`ID`)
- Klucz obcy: `SPORT_ID` → `sports(ID)` (ograniczenie `MODELS_SPORTS`)
- Indeks: `MODELS_SPORTS_idx` (`SPORT_ID`)

**Sposób generowania danych do tabeli**:

Dane dodawane ręcznie przy konfiguracji nowych modeli.

---

### MODEL_SHADOW_PREDICTIONS

(Predykcje modeli poza publikacją)


| POLE         | DOMENA    | ZAKRES   | UWAGI                                     | WARTOŚC DOMYŚLNA         |
| ------------ | --------- | -------- | ----------------------------------------- | ------------------------ |
| **ID**       | INT       | INT>0    | ID predykcji                              | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*   | INT       | INT>0    | Klucz obcy, powiązanie z tabelą *matches* | brak                     |
| *EVENT_ID*   | INT       | INT>0    | Klucz obcy, powiązanie z tabelą *events*  | brak                     |
| *MODEL_ID*   | INT       | INT>0    | Klucz obcy, powiązanie z tabelą *models*  | brak                     |
| VALUE        | FLOAT     | [0, 100] | Prawdopodobieństwo zdarzenia w procentach | brak                     |
| CREATED_AT   | TIMESTAMP | TIMESTAMP | Czas utworzenia wiersza                  | CURRENT_TIMESTAMP        |
| UPDATED_AT   | TIMESTAMP | TIMESTAMP | Czas ostatniej zmiany wiersza            | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)` (ograniczenie `fk_msp_match`)
- Klucz obcy: `EVENT_ID` → `events(ID)` (ograniczenie `fk_msp_event`)
- Klucz obcy: `MODEL_ID` → `models(ID)` (ograniczenie `fk_msp_model`)
- **Unikalny indeks:** `uq_model_shadow_predictions` (`MATCH_ID`, `EVENT_ID`, `MODEL_ID`) — jedna predykcja modelu dla zdarzenia w meczu
- Indeks: `idx_model_shadow_predictions_model` (`MODEL_ID`)
- Indeks: `fk_msp_event` (`EVENT_ID`)

**Sposób generowania danych do tabeli:**

Dane wyliczane przez pipeline predykcji.

---

### MODEL_TRAINING_RUNS

(Audyt przebiegów trenowania i ewaluacji modeli)


| POLE                 | DOMENA       | ZAKRES  | UWAGI                                                                                          | WARTOŚC DOMYŚLNA         |
| -------------------- | ------------ | ------- | ---------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**               | INT          | INT     | ID przebiegu                                                                                   | AUTOMATYCZNIE GENEROWANY |
| *MODEL_ID*           | INT          | INT     | Klucz obcy, powiązanie z tabelą *models*                                                       | NOT NULL                 |
| MODEL_VERSION        | VARCHAR(64)  | STRING  | Wersja modelu powiązana z przebiegiem                                                          | NOT NULL                 |
| RUN_TYPE             | VARCHAR(32)  | STRING  | Typ przebiegu (np. `train`, `evaluate`)                                                        | NOT NULL                 |
| ARTIFACT_PATH        | VARCHAR(255) | STRING  | Ścieżka katalogu artefaktów (joblib/JSON)                                                      | NOT NULL                 |
| CONFIG_PATH          | VARCHAR(255) | STRING  | Ścieżka pliku konfiguracji treningu / ewaluacji                                                | NOT NULL                 |
| TRAINING_STARTED_AT  | TIMESTAMP    | DATETIME| Start przebiegu                                                                                | NULL                     |
| TRAINING_FINISHED_AT | TIMESTAMP    | DATETIME| Koniec przebiegu                                                                               | NULL                     |
| METRICS              | JSON         | JSON    | Metryki jakości (accuracy, log-loss, Brier, calibration itd.)                                  | NULL                     |
| FEATURE_COLUMNS      | JSON         | JSON    | Lista kolumn feature’ów użytych w przebiegu                                                    | NOT NULL                 |
| DATA_FILTERS         | JSON         | JSON    | Filtry zbioru danych (np. kohorta xG, `required_columns`, `sport_id`)                          | NULL                     |
| CREATED_AT           | TIMESTAMP    | DATETIME| Data utworzenia wiersza audytu                                                                 | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MODEL_ID` → `models(ID)` (`fk_model_training_runs_model`)
- Indeks: `idx_model_training_runs_model_id` (`MODEL_ID`)

**Sposób generowania danych do tabeli:**

Dane wyliczane przez pipeline ML (opcjonalny audyt przebiegów trenowania / ewaluacji).

---

### ODDS

(pobrane kursy dla danego meczu dla danego zdrarzenia)


| POLE        | DOMENA | ZAKRES | UWAGI                                                | WARTOŚC DOMYŚLNA         |
| ----------- | ------ | ------ | ---------------------------------------------------- | ------------------------ |
| **ID**      | INT    | INT    | ID dodatkowych statystyk hokejowych dla danego meczu | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*  | INT    | INT    | Klucz obcy, powiązanie z tabelą *matches*            | NULL                     |
| *BOOKMAKER* | INT    | INT    | Klucz obcy, powiązanie z tabelą *bookmakers*         | NULL                     |
| *EVENT*     | INT    | INT    | Klucz obcy, powiązanie z tabelą *events*             | NULL                     |
| ODDS        | FLOAT  | >= 1   | Kurs dla danego wpisu                                | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `BOOKMAKER` → `bookmakers(ID)`
- Klucz obcy: `EVENT` → `events(ID)`
- **Unikalny indeks:** `(MATCH_ID, BOOKMAKER, EVENT)` – gwarantuje unikalność zakładu dla każdego meczu, bukmachera oraz zdarzenia (bez sensu tu byłyby duplikaty)

**Sposób generowania danych do tabeli**:

Dane pobierane z internetu (kursy bukmacherskie, moduł **odds_scrapper.py**): kursy NHL z dogrywką i karnymi to zdarzenia, których nazwa kończy się na `(OT/SO)` (zwycięzca meczu, powyżej/poniżej 5.5 i 6.5, handicap ±1.5, gole drużyny 2.5 i 3.5).

---

### PLAYER_PREDICTIONS

(Prawdopodobieństwa statystyk zawodnika w meczu)


| POLE            | DOMENA    | ZAKRES   | UWAGI                                                         | WARTOŚĆ DOMYŚLNA         |
| --------------- | --------- | -------- | ------------------------------------------------------------- | ------------------------ |
| **ID**          | INT       | INT      | ID predykcji                                                  | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID*      | INT       | INT      | Klucz obcy, powiązanie z tabelą *matches*                     | NULL                     |
| *PLAYER_ID*     | INT       | INT      | Klucz obcy, powiązanie z tabelą *players*                     | NULL                     |
| *TEAM_ID*       | INT       | INT      | Klucz obcy, powiązanie z tabelą *teams*                       | NULL                     |
| *MODEL_ID*      | INT       | INT      | Klucz obcy, powiązanie z tabelą *models*                      | NULL                     |
| *EVENT_ID*      | INT       | INT      | Klucz obcy, powiązanie z tabelą *events* (linia powyżej)      | NULL                     |
| LINE            | FLOAT     | FLOAT    | Linia statystyki                                             | NULL                     |
| EXPECTED_VALUE  | FLOAT     | FLOAT    | Oczekiwana wartość statystyki                                 | NULL                     |
| PROBABILITY     | FLOAT     | [0, 100] | Prawdopodobieństwo przekroczenia linii, w procentach         | NULL                     |
| CREATED_AT      | TIMESTAMP | DATETIME | Czas utworzenia wiersza                                       | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `MODEL_ID` → `models(ID)`
- Klucz obcy: `EVENT_ID` → `events(ID)`
- **Unikalny indeks:** `(MATCH_ID, PLAYER_ID, MODEL_ID, EVENT_ID, LINE)` — jedna predykcja na mecz, zawodnika, model, zdarzenie i linię
- Indeks: `idx_player_predictions_match_id` (`MATCH_ID`)
- Indeks: `idx_player_predictions_player_id` (`PLAYER_ID`)
- Indeks: `idx_player_predictions_team_id` (`TEAM_ID`)
- Indeks: `idx_player_predictions_model_id` (`MODEL_ID`)
- Indeks: `idx_player_predictions_event_id` (`EVENT_ID`)

**Sposób generowania danych do tabeli:**

Dane wyliczane przez pipeline ML.

---

### PLAYER_PROPS_LINES

(Linie bukmacherskie na zdarzenia zawodników w meczu)


| POLE           | DOMENA | ZAKRES | UWAGI                                                                  | WARTOŚC DOMYŚLNA         |
| -------------- | ------ | ------ | ---------------------------------------------------------------------- | ------------------------ |
| **ID**         | INT    | INT    | ID linii                                                               | AUTOMATYCZNIE GENEROWANY |
| *PLAYER_ID*    | INT    | INT    | Klucz obcy, powiązanie z tabelą *players*                              | NULL                     |
| *MATCH_ID*     | INT    | INT    | Klucz obcy, powiązanie z tabelą *matches*                              | NULL                     |
| *TEAM_ID*      | INT    | INT    | Klucz obcy, powiązanie z tabelą *teams*                                | NULL                     |
| *EVENT_ID*     | INT    | INT    | Klucz obcy, powiązanie z tabelą *events*                               | NULL                     |
| *BOOKMAKER_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *bookmakers*                           | NULL                     |
| LINE           | FLOAT  | FLOAT  | Linia na zdarzenie zawodnika (`-1` = brak danych)                      | -1                       |
| ODDS           | FLOAT  | >= 1   | Kurs dla danej linii (`-1` = brak danych)                              | -1                       |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Klucz obcy: `EVENT_ID` → `events(ID)`
- Klucz obcy: `BOOKMAKER_ID` → `bookmakers(ID)`
- **Unikalny indeks:** `(PLAYER_ID, MATCH_ID, EVENT_ID, BOOKMAKER_ID)` — jedna linia na zawodnika, mecz, zdarzenie i bukmachera

**Sposób generowania danych do tabeli**:

Dane pobierane z internetu (kursy bukmacherskie na zdarzenia zawodników, obecnie NHL).

---

### PLAYER_NAME_MAPPINGS

(mapowania nazw zawodników dla różnych bukmacherów)


| POLE                  | DOMENA       | ZAKRES   | UWAGI                                                                                          | WARTOŚC DOMYŚLNA            |
| --------------------- | ------------ | -------- | ---------------------------------------------------------------------------------------------- | --------------------------- |
| **ID**                | INT          | INT      | Klucz główny, automatycznie generowany                                                         | AUTOMATYCZNIE GENEROWANE    |
| *PLAYER_ID*           | INT          | INT      | Klucz obcy, powiązanie z tabelą *players*                                                      | NULL                        |
| *BOOKMAKER_ID*        | INT          | INT      | Klucz obcy, powiązanie z tabelą *bookmakers*                                                   | NULL                        |
| BOOKMAKER_FIRST_NAME  | VARCHAR(45)  | STRING   | Imię zawodnika używane przez bukmachera                                                        | NULL                        |
| BOOKMAKER_LAST_NAME   | VARCHAR(45)  | STRING   | Nazwisko zawodnika używane przez bukmachera                                                    | NULL                        |
| BOOKMAKER_COMMON_NAME | VARCHAR(100) | STRING   | Znormalizowana pełna nazwa zawodnika (imię + nazwisko) używana do wyszukiwania i dopasowywania | NULL                        |
| CREATED_AT            | TIMESTAMP    | DATETIME | Data utworzenia rekordu                                                                        | CURRENT_TIMESTAMP           |
| UPDATED_AT            | TIMESTAMP    | DATETIME | Data ostatniej aktualizacji rekordu                                                            | CURRENT_TIMESTAMP ON UPDATE |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `BOOKMAKER_ID` → `bookmakers(ID)`
- **Unikalny indeks**: `(BOOKMAKER_ID, PLAYER_ID)` (zapobiega duplikatom mapowań tego samego zawodnika dla danego bukmachera)
- **Indeks**: `(BOOKMAKER_ID, BOOKMAKER_COMMON_NAME)` (optymalizacja wyszukiwania zawodników po znormalizowanej nazwie)

**Sposób generowania danych do tabeli**:

Dane pobierane z internetu i uzupełniane przy dopasowaniu nazw zawodników do bukmachera.

---

### PLAYERS

(lista graczy)


| POLE              | DOMENA      | ZAKRES            | UWAGI                                                                                                                                                     | WARTOŚC DOMYŚLNA         |
| ----------------- | ----------- | ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID**            | INT         | INT               | ID zawodnika                                                                                                                                              | AUTOMATYCZNIE GENEROWANY |
| *CURRENT_CLUB*    | INT         | INT               | Klucz obcy, powiązanie z tabelą *teams*                                                                                                                   | NULL                     |
| *CURRENT_COUNTRY* | INT         | INT               | Klucz obcy, powiązanie z tabelą *countries*                                                                                                               | NULL                     |
| *SPORTS_ID*       | INT         | INT               | Klucz obcy, powiązanie z tabelą *sports*                                                                                                                  | NULL                     |
| FIRST_NAME        | VARCHAR(45) | STRING            | Imię zawodnika                                                                                                                                            | NULL                     |
| LAST_NAME         | VARCHAR(45) | STRING            | Nazwisko zawodnika                                                                                                                                        | NULL                     |
| COMMON_NAME       | VARCHAR(60) | STRING            | Nazwisko +_ Pierwsza litera imienia zawodnika (jeśli są powtórki - istnieją wyjątki, które ciężko umieścić w tabeli - należy sprawdzić samemu w źródłach) | NULL                     |
| POSITION          | VARCHAR(5)  | {G, D, LW, C, RW} | Pozycja zawodnika na lodzie (G - bramkarz, D - obrońca, LW - lewy skrzydłowy, C - środkowy, RW - prawy skrzydłowy)                                        | NULL                     |
| EXTERNAL_ID       | VARCHAR(20) | STRING            | ID zawodnika w NHL API                                                                                                                                    | NULL                     |
| EXTERNAL_FLASH_ID | VARCHAR(20) | STRING            | ID zawodnika na Flashscore; zapis przy jednym kandydacie w meczu i drużynie                                                                              | NULL                     |
| ACTIVE            | INT         | {0, 1}            | Flaga, czy gracz jest aktywny (0 - nie, 1 - tak)                                                                                                          | 1                        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `CURRENT_CLUB` → `teams(ID)`
- Klucz obcy: `CURRENT_COUNTRY` → `countries(ID)`
- Klucz obcy: `SPORTS_ID` → `sports(ID)`

**Sposób generowania danych do tabeli**:

Dane do tabeli wprowadzane AKTUALNIE jedynie przy pomocy modułu **nhl_get_players.py** (w przyszłości planowane rozszerzenie o inne sporty i inne moduły)

---

### PREDICTIONS

(WSZYSTKIE predykcje dla każdego zdarzenia)


| POLE       | DOMENA | ZAKRES | UWAGI                                     | WARTOŚC DOMYŚLNA         |
| ---------- | ------ | ------ | ----------------------------------------- | ------------------------ |
| **ID**     | INT    | INT>0  | ID zawodnika                              | AUTOMATYCZNIE GENEROWANY |
| *MATCH_ID* | INT    | INT>0  | Klucz obcy, powiązanie z tabelą *matches* | NULL                     |
| *EVENT_ID* | INT    | INT>0  | Klucz obcy, powiązanie z tabelą *events*  | NULL                     |
| *MODEL_ID* | INT    | INT>0  | Klucz obcy, powiązanie z tabelą *models*  | NULL                     |
| VALUE      | FLOAT  | [0,100] | Prawdopodobieństwo zdarzenia w procentach | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `EVENT_ID` → `events(ID)`
- Klucz obcy: `MODEL_ID` → `models(ID)`
- **Unikalny indeks:** `(MATCH_ID, EVENT_ID, MODEL_ID)` – gwarantuje unikalność predykcji dla każdego zdarzenia w danym meczu i modelu

**Sposób generowania danych do tabeli**:

Dane naliczane w ramach modułu **main.py**

---

### SCHEDULE

(Terminarz sezonu piłkarskiego)


| POLE       | DOMENA | ZAKRES | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| ---------- | ------ | ------ | --------------------------------------------------------------------- | ------------------------ |
| **ID**     | INT    | INT    | ID wpisu terminarza                                                   | AUTOMATYCZNIE GENEROWANY |
| MATCH_ID   | INT    | INT    | Opcjonalne powiązanie z `matches(ID)` — bez FK. `NULL` = jeszcze nie zlinkowane | NULL                     |
| LEAGUE     | INT    | INT    | Id ligi — powiązanie logiczne z `leagues(ID)`, bez FK                 | NULL                     |
| SEASON     | INT    | INT    | Id sezonu — powiązanie logiczne z `seasons(ID)`, bez FK               | NULL                     |
| HOME_TEAM  | INT    | INT    | Id gospodarza — powiązanie logiczne z `teams(ID)`, bez FK             | NULL                     |
| AWAY_TEAM  | INT    | INT    | Id gościa — powiązanie logiczne z `teams(ID)`, bez FK                 | NULL                     |
| ROUND      | INT    | INT    | Numer kolejki. Brak kolumny `game_date`                               | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `match_schedule_UNQ (LEAGUE, SEASON, HOME_TEAM, AWAY_TEAM, ROUND)`
- Brak FK do `leagues` / `seasons` / `teams` / `matches`

**Sposób generowania danych do tabeli:**

Dane dodawane ręcznie.

---

### SCHEMA_MIGRATIONS

(Księga wykonanych wersji schematu bazy)


| POLE        | DOMENA       | ZAKRES   | UWAGI                                  | WARTOŚC DOMYŚLNA |
| ----------- | ------------ | -------- | -------------------------------------- | ---------------- |
| **VERSION** | VARCHAR(32)  | STRING   | Identyfikator wersji migracji          | brak             |
| FILENAME    | VARCHAR(255) | STRING   | Nazwa pliku, z którego pochodzi wersja | brak             |
| CHECKSUM    | CHAR(64)     | STRING   | Skrót SHA-256 pliku migracji           | brak             |
| APPLIED_AT  | DATETIME     | DATETIME | Czas zapisu wersji w księdze           | brak             |


**Ograniczenia/Indeksy:**

- Klucz główny: `VERSION`
- Brak kluczy obcych i ograniczeń wartości

**Sposób generowania danych do tabeli:**

Dane wstawiane przez runner migracji schematu.

---

### SCRAPER_EVENTS

(Dziennik zdarzeń scrapperów: start, koniec i usterki przebiegu)


| POLE        | DOMENA       | ZAKRES   | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ----------- | ------------ | -------- | -------------------------------------------------- | ------------------------ |
| **ID**      | INT          | INT      | ID zdarzenia                                       | AUTOMATYCZNIE GENEROWANY |
| OCCURRED_AT | TIMESTAMP    | DATETIME | Czas zapisu zdarzenia                              | CURRENT_TIMESTAMP        |
| RUN_ID      | CHAR(36)     | STRING   | Identyfikator jednego przebiegu                    | NOT NULL                 |
| PROCESS     | VARCHAR(64)  | STRING   | Nazwa przebiegu scrapera                           | NOT NULL                 |
| SEVERITY    | VARCHAR(16)  | STRING   | Waga zdarzenia                                     | NOT NULL                 |
| CODE        | VARCHAR(64)  | STRING   | Kod zdarzenia                                      | NOT NULL                 |
| MESSAGE     | VARCHAR(512) | STRING   | Krótki opis zdarzenia                              | NOT NULL                 |
| DETAIL      | TEXT         | STRING   | Dodatkowy opis, zwykle treść wyjątku               | NULL                     |
| SPORT_ID    | INT          | INT      | Sport, którego dotyczy zdarzenie                   | NULL                     |
| LEAGUE_ID   | INT          | INT      | Liga, której dotyczy zdarzenie                     | NULL                     |
| SEASON_ID   | INT          | INT      | Sezon, którego dotyczy zdarzenie                   | NULL                     |
| MATCH_ID    | INT          | INT      | Mecz, którego dotyczy zdarzenie                    | NULL                     |
| PLAYER_ID   | INT          | INT      | Zawodnik, którego dotyczy zdarzenie                | NULL                     |
| SOURCE_URL  | VARCHAR(512) | STRING   | Adres strony, przy której powstało zdarzenie       | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Brak kluczy obcych i ograniczeń CHECK
- Indeks: `idx_scraper_events_occurred` (`OCCURRED_AT`)
- Indeks: `idx_scraper_events_severity_occurred` (`SEVERITY`, `OCCURRED_AT`)
- Indeks: `idx_scraper_events_process_occurred` (`PROCESS`, `OCCURRED_AT`)
- Indeks: `idx_scraper_events_match` (`MATCH_ID`)
- Indeks: `idx_scraper_events_run` (`RUN_ID`)

**Sposób generowania danych do tabeli:**

Dane pobierane z internetu (scrapper w trybie zapisu).

---

### SEASONS

(Tabela z sezonami)


| POLE   | DOMENA      | ZAKRES | UWAGI                                                                                                                                                  | WARTOŚC DOMYŚLNA         |
| ------ | ----------- | ------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------ |
| **ID** | INT         | INT    | ID sezonu                                                                                                                                              | AUTOMATYCZNIE GENEROWANY |
| YEARS  | VARCHAR(10) | STRING | Lata sezonu, zawsze w tej samej formie: Rok startu + "/" + dwie ostatnie cyfry następnego roku (wyjątek dla sezonów typu 2099/2100)(przykład: 2024/25) | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### SEASON_PROJECTION_RUNS

(Cache przebiegów Monte Carlo projekcji końca sezonu)


| POLE               | DOMENA      | ZAKRES                                      | UWAGI                                           | WARTOŚC DOMYŚLNA         |
| ------------------ | ----------- | ------------------------------------------- | ----------------------------------------------- | ------------------------ |
| **ID**             | INT         | INT                                         | ID runu                                         | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE_ID*        | INT         | INT                                         | Klucz obcy, powiązanie z tabelą *leagues*       | NULL                     |
| *SEASON_ID*        | INT         | INT                                         | Klucz obcy, powiązanie z tabelą *seasons*       | NULL                     |
| MODE               | VARCHAR(32) | {'from_now', 'from_season_start'}           | Tryb symulacji                                  | NULL                     |
| STATUS             | VARCHAR(16) | {'RUNNING', 'SUCCEEDED', 'FAILED'}          | Status przebiegu                                | NULL                     |
| MODEL_NAME         | VARCHAR(128)| STRING                                      | Nazwa modelu użytego w runie                    | NULL                     |
| MODEL_VERSION      | VARCHAR(64) | STRING                                      | Wersja modelu                                   | NULL                     |
| ARTIFACT_HASH      | VARCHAR(64) | STRING                                      | Hash artefaktu modelu                           | NULL                     |
| N_TRIALS           | INT         | INT                                         | Liczba triali Monte Carlo                       | NULL                     |
| SEED               | INT         | INT                                         | Seed generatora liczb losowych                  | NULL                     |
| FIXED_MATCHES      | INT         | >=0                                         | Liczba spotkań ze stałym wynikiem               | NULL                     |
| SIMULATED_MATCHES  | INT         | >=0                                         | Liczba spotkań losowanych                       | NULL                     |
| INPUT_FINGERPRINT  | VARCHAR(64) | STRING                                      | Skrót wejścia (terminarz + opcjonalne wyniki)   | NULL                     |
| STARTED_AT         | TIMESTAMP   | TIMESTAMP                                   | Start runu                                      | NULL                     |
| COMPLETED_AT       | TIMESTAMP   | TIMESTAMP                                   | Koniec runu; `NULL` przy statusie `RUNNING`     | NULL                     |
| ERROR_MESSAGE      | TEXT        | STRING                                      | Komunikat błędu przy `FAILED`; `NULL` przy sukcesie | NULL                 |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)`
- Klucz obcy: `SEASON_ID` → `seasons(ID)`
- Indeks: `idx_season_projection_runs_lookup (LEAGUE_ID, SEASON_ID, MODE, STATUS, COMPLETED_AT)`

**Sposób generowania danych do tabeli:**

Dane wyliczane przez skrypt projekcji końca sezonu.

---

### SEASON_PROJECTION_TEAM_ROWS

(Statystyki drużyn w ramach udanego runu projekcji)


| POLE                         | DOMENA | ZAKRES | UWAGI                                              | WARTOŚC DOMYŚLNA |
| ---------------------------- | ------ | ------ | -------------------------------------------------- | ---------------- |
| ***RUN_ID***                 | INT    | INT    | Część PK; klucz obcy do *season_projection_runs*   | NULL             |
| ***TEAM_ID***                | INT    | INT    | Część PK; klucz obcy do *teams*                    | NULL             |
| CURRENT_POSITION             | INT    | >=1    | Aktualna pozycja w tabeli                          | NULL             |
| CURRENT_POINTS               | INT    | >=0    | Aktualna liczba punktów                            | NULL             |
| EXPECTED_POSITION            | DOUBLE | >=1    | Średnia końcowa pozycja po trialach                | NULL             |
| MOST_LIKELY_POSITION         | INT    | >=1    | Najbardziej prawdopodobna pozycja końcowa          | NULL             |
| POSITION_MIN                 | INT    | >=1    | Najlepsza pozycja w próbce                         | NULL             |
| POSITION_MAX                 | INT    | >=1    | Najgorsza pozycja w próbce                         | NULL             |
| EXPECTED_POINTS              | DOUBLE | >=0    | Średnia końcowych punktów                          | NULL             |
| POINTS_VARIANCE              | DOUBLE | >=0    | Wariancja punktów                                  | NULL             |
| POINTS_STDDEV                | DOUBLE | >=0    | Odchylenie standardowe punktów                     | NULL             |
| POINTS_P05                   | DOUBLE | >=0    | 5. percentyl punktów                               | NULL             |
| POINTS_P50                   | DOUBLE | >=0    | Mediana punktów                                    | NULL             |
| POINTS_P95                   | DOUBLE | >=0    | 95. percentyl punktów                              | NULL             |
| POINTS_MIN                   | DOUBLE | >=0    | Minimum punktów w próbce                           | NULL             |
| POINTS_MAX                   | DOUBLE | >=0    | Maksimum punktów w próbce                          | NULL             |
| EXPECTED_GOAL_DIFFERENCE     | DOUBLE | DOUBLE | Średnia końcowa różnica bramek                     | NULL             |
| POSITION_PROBABILITIES_JSON  | JSON   | JSON   | Rozkład prawdopodobieństw pozycji                  | NULL             |


**Ograniczenia/Indeksy:**

- Klucz główny: `(RUN_ID, TEAM_ID)`
- Klucz obcy: `RUN_ID` → `season_projection_runs(ID)` ON DELETE CASCADE
- Klucz obcy: `TEAM_ID` → `teams(ID)`
- Indeks: `idx_season_projection_team_rows_team (TEAM_ID)`

**Sposób generowania danych do tabeli:**

Dane wyliczane razem z udanym runem projekcji.

---

### SPECIAL_ROUNDS

(Tabela z nazwami rund specjalnych)


| POLE   | DOMENA      | ZAKRES | UWAGI                                                                                                          | WARTOŚC DOMYŚLNA         |
| ------ | ----------- | ------ | -------------------------------------------------------------------------------------------------------------- | ------------------------ |
| **ID** | INT         | INT    | ID rundy specjalnej                                                                                            | AUTOMATYCZNIE GENEROWANY |
| NAME   | VARCHAR(45) | STRING | Nazwa rundy specjalnej (np. finał, mecz numer 1). Rundy specjalne wspierają wszystkie typy rozgrywek aż do BO5 | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`

**Sposób generowania danych do tabeli**:

Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### SPORTS

(Tabela z analizowanymi sportami)


| POLE   | DOMENA      | ZAKRES | UWAGI                   | WARTOŚC DOMYŚLNA         |
| ------ | ----------- | ------ | ----------------------- | ------------------------ |
| **ID** | INT         | INT    | ID sportu               | AUTOMATYCZNIE GENEROWANY |
| NAME   | VARCHAR(45) | STRING | Nazwa zwyczajowa sportu | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`

**Sposób generowania danych do tabeli**:
Aktualne dane do tabeli zostały dodane **ręcznie** w ramach jednorazowego wgrania predefiniowanego skryptu

---

### TEAMS

(Tabela z drużynami)


| POLE       | DOMENA      | ZAKRES | UWAGI                                                                                | WARTOŚC DOMYŚLNA         |
| ---------- | ----------- | ------ | ------------------------------------------------------------------------------------ | ------------------------ |
| **ID**     | INT         | INT    | ID drużyny                                                                           | AUTOMATYCZNIE GENEROWANY |
| *COUNTRY*  | INT         | INT    | Klucz obcy, powiązanie z tabelą *countries*                                          | NULL                     |
| *SPORT_ID* | INT         | INT    | Klucz obcy, powiązanie z tabelą *sports*                                             | NULL                     |
| NAME       | VARCHAR(50) | STRING | Nazwa drużyn                                                                         | NULL                     |
| SHORTCUT   | VARCHAR(5)  | STRING | Skrótowa nazwa drużyny (z reguły nie więcej niż 3 litery, aczkolwiek bywają wyjątki) | NULL                     |
| OPTA_NAME  | VARCHAR(45) | STRING | Nazwa drużyny w serwisie OPTA                                                 | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `COUNTRY` → `countries(ID)`
- Klucz obcy: `SPORT_ID` → `sports(ID)`
- **Unikalny indeks:** `(NAME, COUNTRY)` – gwarantuje, że nie mogą istnieć dwie drużyny o tej samej nazwie w jednym kraju.

**Sposób generowania danych do tabeli:**

Dane do tabeli dodawane ręcznie bądź w ramach pobierania nowych meczów (np. **scrapper.py**)

---

### TIPSTER_BANKROLLS

(Kapitał startowy i wielkość jednostki typerów)


| POLE             | DOMENA       | ZAKRES   | UWAGI                                                         | WARTOŚC DOMYŚLNA                         |
| ---------------- | ------------ | -------- | ------------------------------------------------------------- | ---------------------------------------- |
| ***USER_ID***    | INT          | INT      | Klucz główny i klucz obcy do *users*                          | NULL                                     |
| CURRENCY         | VARCHAR(3)   | STRING   | Kod waluty kapitału                                           | NULL                                     |
| INITIAL_CAPITAL  | DECIMAL(12,2)| DECIMAL  | Kapitał startowy                                              | NULL                                     |
| UNIT_SIZE        | DECIMAL(12,2)| DECIMAL  | Wielkość jednej jednostki                                     | NULL                                     |
| UPDATED_AT       | DATETIME     | DATETIME | Moment ostatniej zmiany wiersza                               | CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP |


**Ograniczenia/Indeksy:**

- Klucz główny: `USER_ID`
- Klucz obcy: `USER_ID` → `users(ID)`

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### TIPSTER_COUPON_LEG_EVENTS

(Typy katalogu wchodzące w zdarzenie kuponu)


| POLE         | DOMENA | ZAKRES | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ------------ | ------ | ------ | -------------------------------------------------- | ------------------------ |
| **ID**       | INT    | INT    | ID powiązania                                      | AUTOMATYCZNIE GENEROWANY |
| *LEG_ID*     | INT    | INT    | Klucz obcy, powiązanie z tabelą *tipster_coupon_legs* | NULL                  |
| *EVENT_ID*   | INT    | INT    | Klucz obcy, powiązanie z tabelą *events*           | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `LEG_ID` → `tipster_coupon_legs(ID)` **ON DELETE CASCADE**
- Klucz obcy: `EVENT_ID` → `events(ID)`
- **Unikalny indeks:** `(LEG_ID, EVENT_ID)` — jeden typ katalogu w zdarzeniu kuponu
- Indeks: `idx_tipster_coupon_leg_events_event` (`EVENT_ID`)

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### TIPSTER_COUPON_LEGS

(Zdarzenia na kuponach typerów)


| POLE           | DOMENA       | ZAKRES        | UWAGI                                                      | WARTOŚC DOMYŚLNA         |
| -------------- | ------------ | ------------- | ---------------------------------------------------------- | ------------------------ |
| **ID**         | INT          | INT           | ID zdarzenia na kuponie                                    | AUTOMATYCZNIE GENEROWANY |
| *COUPON_ID*    | INT          | INT           | Klucz obcy, powiązanie z tabelą *tipster_coupons*          | NULL                     |
| *MATCH_ID*     | INT          | INT           | Klucz obcy, powiązanie z tabelą *matches*                  | NULL                     |
| ODDS           | DECIMAL(12,4)| DECIMAL       | Kurs zdarzenia (przy kilku typach meczu — kurs łączony)    | NULL                     |
| *BOOKMAKER_ID* | INT          | INT / NULL    | Klucz obcy, powiązanie z tabelą *bookmakers*               | NULL                     |
| SOURCE         | VARCHAR(32)  | STRING        | Źródło kursu zdarzenia                                     | NULL                     |
| OUTCOME        | TINYINT(1)   | {0,1} / NULL  | `NULL` otwarta, 0 przegrana, 1 wygrana                     | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `COUPON_ID` → `tipster_coupons(ID)` **ON DELETE CASCADE**
- Klucz obcy: `MATCH_ID` → `matches(ID)`
- Klucz obcy: `BOOKMAKER_ID` → `bookmakers(ID)`
- **Unikalny indeks:** `(COUPON_ID, MATCH_ID)` — co najwyżej jedno zdarzenie na mecz w kuponie
- Indeks: `idx_tipster_coupon_legs_coupon` (`COUPON_ID`)

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### TIPSTER_COUPONS

(Kupony typerów)


| POLE              | DOMENA       | ZAKRES       | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ----------------- | ------------ | ------------ | -------------------------------------------------- | ------------------------ |
| **ID**            | INT          | INT          | ID kuponu                                          | AUTOMATYCZNIE GENEROWANY |
| *USER_ID*         | INT          | INT          | Klucz obcy, powiązanie z tabelą *users*            | NULL                     |
| STAKE_AMOUNT      | DECIMAL(12,2)| DECIMAL      | Stawka kuponu w walucie kapitału                   | NULL                     |
| STAKE_UNITS       | DECIMAL(12,4)| DECIMAL / NULL | Stawka w jednostkach, gdy podano w jednostkach  | NULL                     |
| STAKE_INPUT_MODE  | VARCHAR(16)  | STRING       | Tryb wprowadzania stawki                           | NULL                     |
| COMBINED_ODDS     | DECIMAL(12,4)| DECIMAL      | Iloczyn kursów zdarzeń kuponu                      | NULL                     |
| SETTLED           | TINYINT(1)   | {0,1}        | 0 = otwarty, 1 = rozliczony                        | 0                        |
| OUTCOME           | TINYINT(1)   | {0,1} / NULL | `NULL` otwarty, 0 przegrany, 1 wygrany             | NULL                     |
| PROFIT            | DECIMAL(12,2)| DECIMAL / NULL | Zysk albo strata po rozliczeniu                  | NULL                     |
| CREATED_AT        | DATETIME     | DATETIME     | Moment utworzenia kuponu                           | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `USER_ID` → `users(ID)`
- Indeks: `idx_tipster_coupons_user_settled` (`USER_ID`, `SETTLED`)
- Indeks: `idx_tipster_coupons_user_created` (`USER_ID`, `CREATED_AT`)

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### TRANSFERS

(Zapis transferów zawodników między klubami)


| POLE          | DOMENA | ZAKRES | UWAGI                                     | WARTOŚC DOMYŚLNA         |
| ------------- | ------ | ------ | ----------------------------------------- | ------------------------ |
| **ID**        | INT    | INT    | ID transferu                              | AUTOMATYCZNIE GENEROWANY |
| *PLAYER_ID*   | INT    | INT    | Klucz obcy, powiązanie z tabelą *players* | NULL                     |
| *OLD_TEAM_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *teams*   | NULL                     |
| *NEW_TEAM_ID* | INT    | INT    | Klucz obcy, powiązanie z tabelą *teams*   | NULL                     |
| *SEASON_ID*   | INT    | INT    | Klucz obcy, powiązanie z tabelą *seasons* | NULL                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Klucz obcy: `PLAYER_ID` → `players(ID)`
- Klucz obcy: `OLD_TEAM_ID` → `teams(ID)`
- Klucz obcy: `NEW_TEAM_ID` → `teams(ID)`
- Klucz obcy: `SEASON_ID` → `seasons(ID)`

**Sposób generowania danych do tabeli**:  

Dane do tabeli dodawane AKTUALNIE tylko w ramach **nhl_get_players.py** (potencjalne rozszerzenia wkrótce)

---

### TYPER_LONG_TERM_MARKETS

(Rynki długoterminowe Typera)


| POLE                       | DOMENA       | ZAKRES          | UWAGI                                                                | WARTOŚC DOMYŚLNA         |
| -------------------------- | ------------ | --------------- | -------------------------------------------------------------------- | ------------------------ |
| **ID**                     | INT          | INT             | ID rynku                                                             | AUTOMATYCZNIE GENEROWANY |
| *LEAGUE_ID*                | INT          | INT             | Klucz obcy, powiązanie z tabelą *leagues*                            | NULL                     |
| *SEASON_ID*                | INT          | INT             | Klucz obcy, powiązanie z tabelą *seasons*                            | NULL                     |
| MARKET_KEY                 | VARCHAR(64)  | STRING          | Stabilny klucz rynku w lidze i sezonie                               | NULL                     |
| TITLE                      | VARCHAR(160) | STRING          | Tytuł rynku                                                          | NULL                     |
| DESCRIPTION                | VARCHAR(512) | STRING          | Opis zasad punktacji                                                 | NULL                     |
| SELECTION_SIZE             | INT          | INT > 0         | Wymagana liczba drużyn w wyborze                                     | NULL                     |
| POINTS_PER_CORRECT         | DECIMAL(6,2) | >= 0            | Stawka punktowa za zgodność wyboru                                   | NULL                     |
| SETTLED_AT                 | DATETIME     | DATETIME / NULL | Moment zatwierdzenia wyniku; `NULL` dopóki nierozliczony             | NULL                     |
| *SETTLED_BY*               | INT          | INT / NULL      | Klucz obcy, powiązanie z tabelą *users*; `NULL` dopóki nierozliczony | NULL                     |
| *CREATED_BY*               | INT          | INT             | Klucz obcy, powiązanie z tabelą *users* (twórca rynku)               | NULL                     |
| CREATED_AT                 | DATETIME     | DATETIME        | Moment utworzenia wiersza                                            | CURRENT_TIMESTAMP        |
| UPDATED_AT                 | DATETIME     | DATETIME        | Moment ostatniej zmiany wiersza                                      | CURRENT_TIMESTAMP        |
| MARKET_KIND                | VARCHAR(32)  | STRING          | Rodzaj rynku                                                         | ranked_team_table        |
| SCORING_KIND               | VARCHAR(32)  | STRING          | Rodzaj punktacji rynku                                               | zone_and_position        |
| TOP_ZONE_SIZE              | INT          | INT             | Rozmiar górnej strefy tabeli (`-1` = nieużywane)                     | -1                       |
| BOT_ZONE_SIZE              | INT          | INT             | Rozmiar dolnej strefy tabeli (`-1` = nieużywane)                     | -1                       |
| POINTS_PER_EXACT_POSITION  | DECIMAL(6,2) | DECIMAL(6,2)    | Stawka punktowa za zgodność pozycji                                  | 0.00                     |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `uq_typer_lt_markets_league_season_key` (`LEAGUE_ID`, `SEASON_ID`, `MARKET_KEY`)
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `SEASON_ID` → `seasons(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `CREATED_BY` → `users(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `SETTLED_BY` → `users(ID)` **ON DELETE RESTRICT**
- **CHECK:** `chk_typer_lt_markets_size` — `SELECTION_SIZE > 0`
- **CHECK:** `chk_typer_lt_markets_points` — `POINTS_PER_CORRECT >= 0`
- **CHECK:** `chk_typer_lt_markets_settled` — `SETTLED_AT` i `SETTLED_BY` są jednocześnie `NULL` albo jednocześnie niepuste

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (administrator).

---

### TYPER_LONG_TERM_PICK_CHANGES

(Audyt zmian wyborów długoterminowych Typera)


| POLE                       | DOMENA       | ZAKRES          | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| -------------------------- | ------------ | --------------- | --------------------------------------------------------------------- | ------------------------ |
| **ID**                     | INT          | INT             | ID wpisu audytu                                                       | AUTOMATYCZNIE GENEROWANY |
| *MARKET_ID*                | INT          | INT             | Klucz obcy, powiązanie z tabelą *typer_long_term_markets*             | NULL                     |
| *USER_ID*                  | INT          | INT             | Klucz obcy, powiązanie z tabelą *users* (właściciel zestawu)          | NULL                     |
| *CHANGED_BY*               | INT          | INT             | Klucz obcy, powiązanie z tabelą *users* (użytkownik, który zapisał zestaw) | NULL                 |
| PREVIOUS_TEAM_IDS          | VARCHAR(512) | CSV / NULL      | CSV `team_id` sprzed zapisu, bez spacji, w kolejności zapisu; `NULL` przy pierwszym wyborze | NULL                 |
| NEW_TEAM_IDS               | VARCHAR(512) | CSV / NULL      | CSV `team_id` po zapisie, bez spacji, w kolejności zapisu; `NULL` gdy zapis nie dotyczy drużyn | NULL                 |
| CHANGED_AT                 | DATETIME     | DATETIME        | Moment zapisu albo realnej zmiany zestawu                             | CURRENT_TIMESTAMP        |
| PREVIOUS_SUBJECT_TEXT      | VARCHAR(160) | STRING / NULL   | Wpisany tekst sprzed zapisu; `NULL` przy pierwszym wyborze albo gdy wiersz nie jest tekstem | NULL                 |
| NEW_SUBJECT_TEXT           | VARCHAR(160) | STRING / NULL   | Wpisany tekst po zapisie; `NULL` gdy zapis nie dotyczy tekstu         | NULL                     |
| PREVIOUS_IS_TEXT_CORRECT   | TINYINT      | 0 / 1 / NULL    | Flaga TAK/NIE sprzed zapisu (`1` = TAK, `0` = NIE); `NULL` przy pierwszym wyborze albo gdy wiersz nie jest TAK/NIE | NULL |
| NEW_IS_TEXT_CORRECT        | TINYINT      | 0 / 1 / NULL    | Flaga TAK/NIE po zapisie (`1` = TAK, `0` = NIE); `NULL` gdy zapis nie dotyczy TAK/NIE | NULL |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- Indeks: `idx_typer_lt_chg_market_user_at` (`MARKET_ID`, `USER_ID`, `CHANGED_AT`)
- Indeks: `idx_typer_lt_chg_user_at` (`USER_ID`, `CHANGED_AT`)
- Indeks: `idx_typer_lt_chg_by_at` (`CHANGED_BY`, `CHANGED_AT`)
- Klucz obcy: `MARKET_ID` → `typer_long_term_markets(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `USER_ID` → `users(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `CHANGED_BY` → `users(ID)` **ON DELETE RESTRICT**
- **CHECK:** `chk_typer_lt_chg_prev_ids` — `PREVIOUS_TEAM_IDS IS NULL OR PREVIOUS_TEAM_IDS REGEXP '^[0-9]+(,[0-9]+)*$'`
- **CHECK:** `chk_typer_lt_chg_new_ids` — `NEW_TEAM_IDS REGEXP '^[0-9]+(,[0-9]+)*$'`

**Sposób generowania danych do tabeli:**

Dane wyliczane przez aplikację przy zapisie zestawu (pierwszy zapis oraz każda realna zmiana).

---

### TYPER_LONG_TERM_PICKS

(Bieżące wybory użytkowników na rynkach długoterminowych)


| POLE                     | DOMENA       | ZAKRES        | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| ------------------------ | ------------ | ------------- | --------------------------------------------------------------------- | ------------------------ |
| **ID**                   | INT          | INT           | ID wiersza wyboru                                                     | AUTOMATYCZNIE GENEROWANY |
| *MARKET_ID*              | INT          | INT           | Klucz obcy, powiązanie z tabelą *typer_long_term_markets*             | NULL                     |
| *USER_ID*                | INT          | INT           | Klucz obcy, powiązanie z tabelą *users*                               | NULL                     |
| *TEAM_ID*                | INT          | INT / NULL    | Klucz obcy, powiązanie z tabelą *teams*; `NULL` gdy wybór nie dotyczy drużyny | NULL               |
| POSITION                 | INT          | INT           | Pozycja w uporządkowanym wyborze (`-1` = brak pozycji)                | -1                       |
| SUBJECT_TEXT             | VARCHAR(160) | STRING / NULL | Wpisany tekst (np. imię i nazwisko); `NULL` gdy wiersz nie jest tekstem | NULL                   |
| SUBJECT_TEXT_NORMALIZED  | VARCHAR(160) | STRING / NULL | Znormalizowana forma `SUBJECT_TEXT` (spacje, wielkość liter); `NULL` gdy brak tekstu | NULL |
| IS_TEXT_CORRECT          | TINYINT      | 0 / 1 / NULL  | Flaga TAK/NIE (`1` = TAK, `0` = NIE); `NULL` gdy wiersz nie jest TAK/NIE | NULL                 |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `uq_typer_lt_picks_market_user_team` (`MARKET_ID`, `USER_ID`, `TEAM_ID`) — jedna drużyna na użytkownika i rynek
- **Unikalny indeks:** `uq_typer_lt_picks_market_user_pos` (`MARKET_ID`, `USER_ID`, `POSITION`) — jedna pozycja na użytkownika i rynek
- **Unikalny indeks:** `uq_typer_lt_picks_market_user_text` (`MARKET_ID`, `USER_ID`, `SUBJECT_TEXT_NORMALIZED`) — jeden znormalizowany tekst na użytkownika i rynek
- Indeks: `idx_typer_lt_picks_user` (`USER_ID`)
- Klucz obcy: `MARKET_ID` → `typer_long_term_markets(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `USER_ID` → `users(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `TEAM_ID` → `teams(ID)` **ON DELETE RESTRICT**

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### TYPER_LONG_TERM_RESULTS

(Zatwierdzony wynik rynku długoterminowego)


| POLE                     | DOMENA       | ZAKRES        | UWAGI                                                                 | WARTOŚC DOMYŚLNA         |
| ------------------------ | ------------ | ------------- | --------------------------------------------------------------------- | ------------------------ |
| **ID**                   | INT          | INT           | ID wiersza zatwierdzonego wyniku                                      | AUTOMATYCZNIE GENEROWANY |
| *MARKET_ID*              | INT          | INT           | Klucz obcy, powiązanie z tabelą *typer_long_term_markets*             | NULL                     |
| *TEAM_ID*                | INT          | INT / NULL    | Klucz obcy, powiązanie z tabelą *teams*; `NULL` gdy wynik nie dotyczy drużyny | NULL               |
| POSITION                 | INT          | INT           | Pozycja w zatwierdzonym zestawie (`-1` = brak pozycji)                | -1                       |
| SUBJECT_TEXT             | VARCHAR(160) | STRING / NULL | Zatwierdzony tekst w formie wpisanej przez administratora; `NULL` gdy wiersz nie jest tekstem | NULL |
| SUBJECT_TEXT_NORMALIZED  | VARCHAR(160) | STRING / NULL | Znormalizowana forma `SUBJECT_TEXT` (spacje, wielkość liter); `NULL` gdy brak tekstu | NULL |
| IS_TEXT_CORRECT          | TINYINT      | 0 / 1 / NULL  | Zatwierdzona flaga TAK/NIE (`1` = TAK, `0` = NIE); `NULL` gdy wiersz nie jest TAK/NIE | NULL |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `uq_typer_lt_results_market_team` (`MARKET_ID`, `TEAM_ID`) — jedna drużyna na rynek
- **Unikalny indeks:** `uq_typer_lt_results_market_pos` (`MARKET_ID`, `POSITION`) — jedna pozycja na rynek
- **Unikalny indeks:** `uq_typer_lt_results_market_text` (`MARKET_ID`, `SUBJECT_TEXT_NORMALIZED`) — jeden znormalizowany tekst na rynek
- Klucz obcy: `MARKET_ID` → `typer_long_term_markets(ID)` **ON DELETE RESTRICT**
- Klucz obcy: `TEAM_ID` → `teams(ID)` **ON DELETE RESTRICT**

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (administrator przy rozliczeniu rynku).

---

### USER_FAVORITE_LEAGUES

(Ulubione ligi użytkowników)


| POLE            | DOMENA   | ZAKRES   | UWAGI                                              | WARTOŚC DOMYŚLNA  |
| --------------- | -------- | -------- | -------------------------------------------------- | ----------------- |
| ***USER_ID***   | INT      | INT      | Część klucza głównego; klucz obcy do *users*       | NULL              |
| ***LEAGUE_ID*** | INT      | INT      | Część klucza głównego; klucz obcy do *leagues*     | NULL              |
| CREATED_AT      | DATETIME | DATETIME | Moment dodania ligi do ulubionych                  | CURRENT_TIMESTAMP |


**Ograniczenia/Indeksy:**

- Klucz główny złożony: (`USER_ID`, `LEAGUE_ID`)
- Klucz obcy: `USER_ID` → `users(ID)` **ON DELETE CASCADE**
- Klucz obcy: `LEAGUE_ID` → `leagues(ID)` **ON DELETE CASCADE**
- Indeks: `idx_user_favorite_leagues_league` (`LEAGUE_ID`)

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### USER_PREFERENCES

(Preferencje UI konta — relacja 1:1 z `users`)


| POLE              | DOMENA      | ZAKRES                | UWAGI                                         | WARTOŚC DOMYŚLNA  |
| ----------------- | ----------- | --------------------- | --------------------------------------------- | ----------------- |
| ***USER_ID***     | INT         | INT                   | Klucz główny i klucz obcy do *users*          | NULL              |
| THEME             | ENUM        | {system, dark, light} | Preferencja schematu kolorów                  | system            |
| TEAM_NAME_DISPLAY | VARCHAR(15) | STRING                | Sposób wyświetlania nazw drużyn w UI          | full              |
| UPDATED_AT        | DATETIME    | DATETIME              | Moment ostatniego zapisu                      | CURRENT_TIMESTAMP |


**Ograniczenia/Indeksy:**

- Klucz główny: `USER_ID`
- Klucz obcy: `USER_ID` → `users(ID)` **ON DELETE CASCADE**

**Sposób generowania danych do tabeli:**

Dane wstawiane przez aplikację (użytkownicy).

---

### USERS

(Konta użytkowników aplikacji)


| POLE          | DOMENA       | ZAKRES | UWAGI                                              | WARTOŚC DOMYŚLNA         |
| ------------- | ------------ | ------ | -------------------------------------------------- | ------------------------ |
| **ID**        | INT          | INT    | ID użytkownika                                     | AUTOMATYCZNIE GENEROWANY |
| UUID          | VARCHAR(50)  | STRING | Publiczny identyfikator konta                      | NULL                     |
| USERNAME      | VARCHAR(50)  | STRING | Login                                              | NULL                     |
| PASSWORD_HASH | VARCHAR(255) | STRING | Hash bcrypt hasła                                  | NULL                     |
| DISPLAY_NAME  | VARCHAR(50)  | STRING | Nazwa wyświetlana w UI                             | NULL                     |
| IS_ACTIVE     | TINYINT      | {0,1}  | 1 = konto aktywne, 0 = zablokowane                 | 1                        |
| IS_ADMIN      | TINYINT(1)   | {0,1}  | 1 = administrator, 0 = zwykły użytkownik           | 0                        |
| IS_SYSTEM     | TINYINT(1)   | {0,1}  | 0 = konto interaktywne, 1 = konto systemowe        | 0                        |
| FIRST_LOGIN   | TINYINT      | {0,1}  | 1 = wymagana zmiana danych po pierwszym logowaniu  | 0                        |
| CREATED_AT    | DATETIME     | DATETIME | Data utworzenia konta                            | CURRENT_TIMESTAMP        |
| UPDATED_AT    | DATETIME     | DATETIME | Data ostatniej aktualizacji                      | CURRENT_TIMESTAMP        |


**Ograniczenia/Indeksy:**

- Klucz główny: `ID`
- **Unikalny indeks:** `USERNAME`
- **Unikalny indeks:** `UUID`

**Sposób generowania danych do tabeli:**

Dane dodawane ręcznie.
