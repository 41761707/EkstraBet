# models/

Pipeline uczenia maszynowego, konfiguracje trenowania/predykcji, wagi modeli
i skrypty batchowe. Oddzielony od `api/routers/models.py`, który zwraca
**metadane modeli z bazy** (tabela `MODELS`), a nie pliki artefaktów.

## Odpowiedzialność

- Trenowanie, ewaluacja i batchowa ocena meczów (zapis do
  `match_model_assessments` dla modeli assessment; mistrz pisze
  przyszłe zdarzenia do `PREDICTIONS` / `FINAL_PREDICTIONS`,
  pretendent do `model_shadow_predictions`).
- Artefakty: joblib/JSON (i legacy `.h5`), configi training/prediction.
- Skrypty uruchamiane poza requestami HTTP (`models/scripts/model_runner.py`).

## Struktura

```
models/
├── pipeline/           # wspólny runner + feature/label/train/predict
├── configs/
│   ├── training/
│   └── prediction/
├── artifacts/
│   ├── dev/
│   └── release/
├── scripts/            # model_runner.py + bat wrappery
└── tests/
```

## Uruchomienie

```bash
python models/scripts/model_runner.py train --config models/configs/training/football_played_better_v1.json
python models/scripts/model_runner.py evaluate --config models/configs/training/football_played_better_v1.json
python models/scripts/model_runner.py assess-match --config models/configs/prediction/football_played_better_v1.json --match-id 12345 --write-db
python models/scripts/model_runner.py assess-batch --config models/configs/prediction/football_played_better_v1.json --season-id 12 --write-db
```

## Mistrz i pretendent

Rola modelu w rodzinie zdarzeń stoi w `event_model_families.status`:
`champion`, `challenger` albo `retired`. Pusty status zostawia dawne
zachowanie: `models.active = 1` jest mistrzem, reszta jest wycofana.

Mistrz zapisuje przyszłe mecze do `predictions` i, przy
`--select-finals`, do `final_predictions`. Pretendent zapisuje tylko
`model_shadow_predictions`. Hokej i koszykówka tą ścieżką nie idą.

Skład bierze tylko role `champion` i `challenger`. Model wycofany na
wszystkich swoich rodzinach wypada ze składu i dzienny `predict-batch`
jedzie dalej. Po awansie poprzedni mistrz jest zwyczajnie `retired`
i zostaje poza składem.

`ModelRoleError` powstaje wtedy, gdy model nadal jest w składzie
(mistrz albo pretendent na innej rodzinie) i emituje zdarzenie rodziny,
na której jest `retired`. Wyjątek leci z `persist_lineup_prediction`,
poza `try` przy meczu, i urywa całą komendę.

### Rejestracja

Po migracji V004 role wpisuje się ręcznym SQL. Obecni mistrzowie:

```sql
UPDATE event_model_families
SET status = 'champion', status_changed_at = NOW()
WHERE model_id IN (
    SELECT id FROM models
    WHERE name IN (
        'FOOTBALL_RESULT_V2',
        'FOOTBALL_BTTS_V2',
        'FOOTBALL_GOALS_POISSON_V1'));
```

Pretendent dochodzi osobnym blokiem (części B i C). `active = 0`,
żeby model nie publikował przed awansem. Rodzina idzie przez
`event_family_mappings`, nie przez stałe ID rodziny. Nazwa musi być
kluczem `models/configs/prediction/football_model_registry.json`
i nazwą w `models`.

```sql
INSERT INTO models (name, active, sport_id)
VALUES ('NAZWA_Z_REJESTRU', 0, 1);

INSERT INTO event_model_families (
    model_id, event_family_id, status, status_changed_at)
SELECT m.id,
       (SELECT MIN(event_family_id)
        FROM event_family_mappings
        WHERE event_id = <ID zdarzenia z configu>),
       'challenger',
       NOW()
FROM models m
WHERE m.name = 'NAZWA_Z_REJESTRU';
```

Kontrola piłki (`sport_id = 1`):

```sql
SELECT models.name, models.active,
       emf.event_family_id, emf.status
FROM event_model_families emf
JOIN models ON models.id = emf.model_id
WHERE models.sport_id = 1;
```

### Cień

Codzienny batch bierze skład z bazy. Wrapper dokleja `--auto-models`:

```bat
models\scripts\run_future_events.bat predict-batch --write-db --select-finals
```

To samo bez wrappera:

```bash
python models/scripts/model_runner.py predict-batch --auto-models --write-db --select-finals
```

`--auto-models` nie łączy się z `--result-config`, `--btts-config` ani
`--goals-config`. Jawne configi zostają przy `predict-batch-explicit`
i `predict-pair-explicit`.

Dwóch mistrzów jednej rodziny albo brak mistrza kończy komendę przed
pierwszym meczem (`LineupError`, kod 1). Błąd predykcji jednego meczu,
wewnątrz `try`, jest pomijany. Zapis rodziny `retired` przy modelu,
który skład nadal trzyma, urywa całą komendę. Podgląd składu:

```bash
python models/scripts/model_runner.py model-lineup
```

### compare-models

Raport offline na zamrożonym oknie ze spec. `test_from` jest włączny,
`test_to` wyłączny (`game_date < test_to`). Ścieżka wyniku jest
w spec (`output_path`), nie w flagach CLI. W dostarczonym spec to
`models/artifacts/reports/eb44/offline_gate.json`. Ścieżki wewnątrz
spec są względem katalogu repozytorium.

```bash
python models/scripts/model_runner.py compare-models \
  --spec models/configs/evaluation/eb44_offline_gate.json
```

Raport ma metryki i decyzję bramki (`passed`, `recommended`). Sam
nie zmienia ról. Liga Mistrzów (liga 42) jest w historii cech, ale
wypada ze zbioru ocenianego, tak jak z `predict-batch`. Kandydat bez
artefaktu pada z etykietą kandydata,
zanim poleci odczyt meczów. Pretendent to kolejny wpis w `candidates`
tej samej rodziny raportu (`result`, `btts` albo `over_25`).

### shadow-report

Jedna rodzina, okno `[--date-from, --date-to)`. Mistrz jest czytany
z `predictions`, pretendent z `model_shadow_predictions`. Progi są
domyślne. Ta komenda nie bierze spec.

`--family` to `result`, `btts` albo `over_25`. To inne nazwy niż
w `event_families` (`REZULTAT`, `BTTS`, `OU`).

```bash
python models/scripts/model_runner.py shadow-report \
  --family result \
  --champion-model FOOTBALL_RESULT_V2 \
  --challenger-model NAZWA_Z_REJESTRU \
  --date-from 2026-11-10 \
  --date-to 2026-11-25 \
  --output models/artifacts/reports/eb44/shadow_result.json
```

Obie nazwy muszą być w rejestrze. Raport ma `passed` na wierzchu.
Kubełki goli i dokładny wynik nie mają własnej rodziny cienia.
Czytają raport `over_25`.

### promote-model

Najpierw `--dry-run`. Wypisuje plan i nie otwiera zapisu.

```bash
python models/scripts/model_runner.py promote-model \
  --model-name NAZWA_Z_REJESTRU \
  --event-family REZULTAT \
  --offline-report models/artifacts/reports/eb44/offline_gate.json \
  --shadow-report models/artifacts/reports/eb44/shadow_result.json \
  --dry-run
```

`--event-family` to nazwa z `event_families` dla piłki: `REZULTAT`,
`BTTS`, `OU`, `GOALS`, `EXACT`. Flagę powtarza się dla kolejnych
rodzin tego modelu. Dowód bez `--force` dotyczy tylko pierwszej
nazwy. `GOALS` i `EXACT` czytają raport `over_25`, tak jak `OU`.
Nazwa musi być dokładnie taka jak w bazie. Powtórzenie nazwy w jednej
komendzie jest błędem.

Wiersz promowanego modelu na tych rodzinach musi mieć zapisany status
`challenger` albo `retired`. `NULL` i `champion` odpadają.

Bez `--force` oba raporty muszą mieć `passed` równe `true` dla tego
modelu i rodziny pierwszej nazwy. Brak pliku, zły JSON albo
`passed: false` kończy się kodem 1. W komunikacie jest `offline`
albo `shadow`.

Zapis jest jedną transakcją: dotychczasowi mistrzowie tych rodzin
dostają `retired`, promowany model dostaje `champion`, potem
`models.active` jest przeliczane. Model zostaje aktywny, dopóki
choć jedna rodzina jest nadal efektywnym mistrzem. Po zapisie
komenda jeszcze raz czyta skład. Potem:

```bash
python models/scripts/model_runner.py model-lineup
```

Podgląd `/predictions/simulate` czyta skład raz na proces API.
Awans widać tam po restarcie API.

### Rollback

Powrót poprzedniego mistrza to promocja wiersza `retired`. Tego
modelu nie ma w decyzjach pretendenta, więc trzeba `--force`.
Flaga pomija oba raporty.

```bash
python models/scripts/model_runner.py promote-model \
  --model-name FOOTBALL_RESULT_V2 \
  --event-family REZULTAT \
  --force \
  --dry-run
```

Ten sam przebieg bez `--dry-run` zapisuje. Na końcu `model-lineup`.

### Sync na produkcję

`models` i `event_model_families` są słownikami. Zmiana istniejącego
wiersza (status, `active`) wchodzi na produkcję tylko z `--full-dict`.
Bez `--apply` skrypt jest podglądem i nic nie zapisuje.
`model_shadow_predictions` nie jest na liście synchronizacji i zostaje
w bazie matce.

```bash
python scripts/sync/sync_local_to_prod.py --full-dict
python scripts/sync/sync_local_to_prod.py --full-dict --apply
```

### Meta-model po awansie

Nowy mistrz nie ma historii w `predictions`. Wiersze cienia nie są
kopiowane. Wycofany model schodzi z `active = 1` i wypada z puli.
Po zebraniu historii nowego mistrza:

1. `train-betting-meta`
2. `evaluate-betting-meta`
3. `predict-betting-meta`

Komendy i configi są w sekcji
[Meta-model wyboru zakładu (EB-18)](#meta-model-wyboru-zakładu-eb-18).
Gdy `metrics.json` nie przechodzi bramki strategii,
`predict-betting-meta` kończy się kodem 1 i nie zapisuje werdyktów.
Agent kuponowy zostaje przy własnym selektorze. Zmiana puli
meta-modelu to osobne zadanie.

## Projekcja końca sezonu (`simulate-season`)

Monte Carlo nad tabelą `schedule` (nie `matches`). Wynik trafia do cache
`season_projection_runs` / `season_projection_team_rows`. Endpoint HTTP tylko
odczytuje cache — bez TensorFlow w request path.

### Tryby

| Mode | Zachowanie |
|------|------------|
| `from_now` | Podpięte `match_id` z `result <> '0'` = wynik stały; reszta losowana |
| `from_season_start` | Ignoruje `match_id`; wszystkie mecze losowane |

Oba tryby startują standings od dnia 0 sezonu; cechy/ratingi mają warm-start
z historii `game_date < season_anchor`.

### CLI

```bash
python models/scripts/model_runner.py simulate-season \
  --goals-config models/configs/prediction/football_goals_poisson_v1.json \
  --league-id 1 --season-id 13 --mode from_now --trials 2000 --seed 42

# wrapper Windows (wstrzykuje goals-config)
models\scripts\run_future_events.bat simulate-season --league-id 1 --season-id 13 --mode from_now --trials 2000 --seed 42
```

Wymagania: kompletny `schedule` (`N*(N-1)` dla double RR, `round < 900`),
liga piłkarska, artefakt Poissona. Niekompletny terminarz → run `FAILED`,
API bez gotowej projekcji (404).

Fingerprint wejścia unieważnia cache przy zmianie `schedule` lub korekcie
wyniku w `matches` (sama `game_date` nie wpływa). API zwraca wtedy ostatni
`SUCCEEDED` z `is_stale=true`.

### Budżet wydajności (SZP-89)

Referencja: liga 1 / sezon 13 (N=18, 306 fixture’ów), `n_trials=2000`,
seed 42, model `FOOTBALL_GOALS_POISSON_V1` — zmierzony wall ~**3079 s
(~51 min)** (`season_projection_runs.id=5`).

| Limit | Wartość | Status |
|-------|---------|--------|
| Wall (scheduler) | **≤ 6158 s (2× pomiar)** | zatwierdzony (`APPROVED_WALL_SECONDS_LIMIT`) |
| Peak RSS | **≤ 4096 MiB** | **niepomierzony** interim ceiling (`PEAK_RSS_LIMIT_IS_MEASURED=false`); run id=5 nie zapisał RSS |
| Soft budget mock | ≤ 180 s / ≤ 2048 MiB @ 100 triali | pomiar ~77 s / ~144 MiB |

Stałe: `models/pipeline/simulation/perf_budget.py`.

Aby zatwierdzić RSS: uruchom `simulate-season` (CLI zwraca `wall_seconds`
i `peak_rss_mb`), wpisz pomiar do `REFERENCE_PEAK_RSS_MB`, ustaw
`PEAK_RSS_LIMIT_IS_MEASURED=true` i limit (np. 2× pomiar).

Opt-in harness (mock predictor, pełna liga + porównanie trybów):

```bash
# domyślny pytest pomija ten plik
set EKSTRABET_SEASON_PERF=1
set EKSTRABET_SEASON_PERF_TRIALS=100
python -m pytest models/tests/test_season_simulation_performance.py -s
```

Porównanie trybów w harnessie: N=8 z early rounds `is_fixed=True` —
`FROM_NOW` ma `fixed_matches > 0` i mniej wierszy inferencji niż
`FROM_SEASON_START`. Na produkcji sensowny A/B wymaga zlinkowanych
`schedule.match_id`.
### Odbiór ręczny (UI)

1. `/leagues/{leagueId}` — ekspander projekcji **pod** „Tabele ligowe”.
2. Przed otwarciem: brak requestu projekcji (Network).
3. Pierwsze otwarcie: loading → tabela (`expected_position`, xPts, SD, P05–P95).
4. Brak runu: stan empty/404; błąd sieci: error; `is_stale`: banner świeżości.
5. Istniejące standings i preview meczu bez regresji.

## Odświeżanie statystyk (`refresh-statistics`)

Idempotentny cykl batchowy: generuje/aktualizuje automatyczne `bets` dla
rynków z kursami, potem rozlicza `final_predictions.outcome` (wszystkie
rodziny) oraz `bets.outcome` (tylko rynki kursowe).

### Co robi cykl

| Etap | Zakres | Efekt |
|------|--------|--------|
| Generowanie zakładów | Nieskończone mecze + FP + najlepszy kurs z `odds` | Upsert `bets` (kurs, EV); bez resetu `outcome` |
| Backfill zakładów (`--backfill` + scope) | Zakończone mecze w zakresie ligi/sezonu/dat | Upsert historycznych `bets` dla statystyk |
| Settlement FP | Wszystkie obsługiwane rodziny (1X2, BTTS, O/U, GOALS, EXACT) | Ustawia `final_predictions.outcome` gdy `NULL` |
| Settlement bets | Tylko event_id **1, 2, 3, 6, 8, 12, 172** | Ustawia `bets.outcome` gdy `NULL` |

GOALS / EXACT: tylko `final_predictions.outcome`. Brak kursu = brak wiersza
w `bets` (oczekiwane, bez ostrzeżenia).

### Semantyka i EV

- `outcome`: `NULL` oczekujący, `0` nietrafiony, `1` trafiony.
- `predictions.value` w skali **0–100**.
- EV: `round((value / 100) * odds - 1, 4)` — ten sam wzór co backend.
- Najlepszy kurs: `odds DESC`, potem `odds.id ASC`.
- Idempotencja: zapis tylko przy `outcome IS NULL`, upsert zakładów, indeks
  `unique_model_bet(match_id, event_id, model_id)`.

### Dry-run vs zapis

Domyślnie **dry-run** (żadnych zapisów). Zapis wymaga `--write-db`.

Flagi zakresu (`--league-id`, `--season-id`, `--match-id`, `--date-from`,
`--date-to`) filtrują **tylko generowanie zakładów**. Settlement zawsze
opróżnia wszystkie oczekujące FP i zakłady rynków kursowych — **chyba że**
użyjesz `--preview` (wtedy te same filtry obejmują też settlement).

```bash
# Dry-run (bezpieczny podgląd raportu JSON na stdout)
python models/scripts/model_runner.py refresh-statistics

# Dry-run z filtrem generowania zakładów
python models/scripts/model_runner.py refresh-statistics --match-id 120084
python models/scripts/model_runner.py refresh-statistics --league-id 1 --date-from 2026-07-27 --date-to 2026-07-28

# Preview: próbka planowanych zapisów (before/after); scope obejmuje settlement
python models/scripts/model_runner.py refresh-statistics --match-id 120084 --preview
python models/scripts/model_runner.py refresh-statistics --match-id 120084 --preview --preview-limit 20

# Zapis (bieżące, nieskończone mecze)
python models/scripts/model_runner.py refresh-statistics --write-db

# Backfill historycznych bets w zakresie dat (wymaga scope + --backfill)
python models/scripts/model_runner.py refresh-statistics --write-db --backfill --date-from 2026-07-01 --date-to 2026-07-27
python models/scripts/model_runner.py refresh-statistics --write-db --backfill --season-id 12 --league-id 1
```

Domyślnie generowanie zakładów **pomija mecze zakończone** (`result` w
`1/X/2`). Flaga `--backfill` zdejmuje ten filtr, ale wymaga co najmniej
jednego filtra zakresu (`--league-id`, `--season-id`, `--match-id`,
`--date-from`, `--date-to`).

`--preview` jest wyłącznie trybem podglądu (koliduje z `--write-db`). W JSON
pojawia się `preview` (lista planowanych upsertów/`SET outcome`) oraz
`preview_truncated` gdy próbek było więcej niż limit.

Sukces: exit code `0` + raport JSON. Błąd bazy/transakcji: log na stderr,
exit code `1`, rollback partii.

### Windows Task Scheduler

Wrapper przekazuje argumenty i kod wyjścia:

```bat
models\scripts\run_model_statistics.bat --write-db
```

### Smoke test (idempotencja)

1. `--preview` dla zakończonego meczu (`result` w `1/X/2`) i przyszłego —
   sprawdź `preview` (planowane `outcome` / upserty EV).
2. `--write-db`.
3. Ponowne uruchomienie: `generated` / `settled` / `updated` dla już
   rozliczonych rekordów powinny spaść do zera (brak dodatkowych zmian).

## Uwagi implementacyjne (PLAYED_BETTER)

Dwa komplementarne modele:

| Model | Config | Trening (filtr xG) | Feature'y / label xG |
|---|---|---|---|
| `FOOTBALL_PLAYED_BETTER_V1` | `football_played_better_v1` | `require_positive_xg=true` | tak |
| `FOOTBALL_PLAYED_BETTER_NOXG_V1` | `football_played_better_noxg_v1` | `exclude_positive_xg=true` | nie |

- **Filtr xG w repository:** tylko przy `train` / `evaluate` (dobór danych
  uczących). Sterowany `require_positive_xg` / `exclude_positive_xg`.
  `xG <= 0` traktowane jako brak danych (NaN).
- **Assess:** bez filtra xG — ten sam mecz można odpalić na V1 i NOXG
  (porównanie wpływu xG). NOXG po prostu ignoruje kolumny xG w features.
  V1 nadal wymaga dodatnich xG w feature builderze (`required_columns`).
- **Soft targets:** labeler liczy soft probabilities; `SklearnTrainer` mapuje
  je na hard label + `sample_weight` (sklearn nie uczy się bezpośrednio na
  soft `y`).
- **Evaluate:** metryki obejmują m.in. Brier score per klasa i uproszczony
  reliability summary (`calibration_reliability`).

## Meta-model wyboru zakładu (EB-18)

Meta-model czyta istniejące `predictions` i `odds`. Dla jednej pary
zapisuje `bet` albo `no_bet` oraz skalibrowane prawdopodobieństwo.
Nie kopiuje `predictions.value` ani kursu i nie prowadzi salda.
Werdykt dostaje tylko predykcja z `final_predictions`, czyli najwyższy
procent rodziny. Trening i ewaluacja dalej widzą obie strony rynku.

### Trzy uruchomienia

1. `train-betting-meta` uczy artefakt na zakończonych meczach, zapisuje
   oba odciski i raport. Nie wstawia wierszy do `betting_recommendations`.
2. `predict-betting-meta` ładuje ten artefakt i dopisuje werdykty par
   z kickoffem późniejszym niż `--as-of`, których ten `model_fingerprint`
   jeszcze nie ma i których predykcja jest finałem rodziny. Modelu nie
   uczy. Nowa predykcja w `predictions` nie uruchamia treningu. Łapie
   ją kolejne wywołanie tej komendy.
3. EB-9 czyta wiersze `decision = bet`, których `model_fingerprint` jest
   równy odciskowi z `meta.json` gotowego artefaktu i których predykcja
   jest finałem rodziny. Starszy bet na drugiej stronie zostaje w tabeli
   i nie wchodzi do kuponu. Predyktora nie importuje i `model.joblib`
   nie ładuje. Stawkę opublikowanego kuponu i saldo zostawia przy sobie
   oraz przy EB-11.

Gdy `metrics.json` nie spełnia bramki ze strategii (`max_brier`,
`max_reliability_error`, `min_roi`), `predict-betting-meta` kończy się
kodem 1 i nie otwiera zapisu. EB-9 nie dostaje wtedy wierszy tej tabeli
i zostaje przy własnym selektorze. `--allow-unready` na
`predict-betting-meta` zapisuje werdykty mimo bramki. Ta sama flaga na
`publish-coupon-agent` bierze z nich `decision = bet`. Bez flagi agent
zostaje przy własnym selektorze.

### Filtr modeli

Pula jest filtrem odczytu. Wchodzi model piłki nożnej
(`sports.name` z configu strategii, obecnie `Piłka nożna`) z
`models.active = 1`, poza nazwami z `excluded_model_names`:
`FOOTBALL_PLAYED_BETTER_V1` i `FOOTBALL_PLAYED_BETTER_NOXG_V1`.
Te dwa zapisują ocenę po meczu do `match_model_assessments`.
Filtr czyta flagę i nazwę z bazy, a nie stałą listę modeli wynikowych.
Dla wielu bukmacherów zostaje jeden kurs: `odds DESC`, potem `id ASC`.

### Dwa odciski

Oba pola są w `meta.json`.

| Pole | Skrót | Rozjazd |
|------|--------|---------|
| `feature_schema_fingerprint` | SHA-256 posortowanej listy nazw kolumn cech | Inferencja staje. Ta sama lista kolumn przepuszcza nowy mecz. |
| `model_fingerprint` | SHA-256 surowych bajtów `model.joblib`, 64 znaki hex | Predykcja staje, gdy plik nie zgadza się z `meta.json`. |

Nowy trening zmienia bajty `model.joblib`, więc dostaje nowy
`model_fingerprint` i własne wiersze. Poprzednie werdykty zostają.
Ponowna predykcja tym samym plikiem istniejącego wiersza nie zmienia.
Skrót kolumn do klucza tabeli nie wchodzi.

`betting_recommendations` trzyma jeden werdykt na
`(prediction_id, odds_id, model_fingerprint)`. Kolumny:
[db_documentation/db_documentation.md](../db_documentation/db_documentation.md).

### Komendy

- Trening i splity: `models/configs/training/football_betting_meta_v1.json`
- Próg, pula i bramka: `models/configs/prediction/football_betting_strategy_v1.json`

`--artifact-dir` jest jawny. JSON go nie zawiera. Dataset, trening,
ewaluacja i backtest biorą kickoff od 1970-01-01 do chwili uruchomienia.
Mecz bez etykiety wypada z datasetu. Backtest zostawia plik modelu
bez zmian. Gdy par nie starcza na train, calibration i test, raport
nadal ma baseline, a meta-model wraca w nim jako błąd.

```bash
python models/scripts/model_runner.py build-betting-dataset \
  --training-config models/configs/training/football_betting_meta_v1.json \
  --strategy-config models/configs/prediction/football_betting_strategy_v1.json

python models/scripts/model_runner.py train-betting-meta \
  --training-config models/configs/training/football_betting_meta_v1.json \
  --strategy-config models/configs/prediction/football_betting_strategy_v1.json \
  --artifact-dir models/artifacts/dev/football_betting_meta_v1

python models/scripts/model_runner.py evaluate-betting-meta \
  --training-config models/configs/training/football_betting_meta_v1.json \
  --strategy-config models/configs/prediction/football_betting_strategy_v1.json \
  --artifact-dir models/artifacts/dev/football_betting_meta_v1

python models/scripts/model_runner.py backtest-betting-strategy \
  --training-config models/configs/training/football_betting_meta_v1.json \
  --strategy-config models/configs/prediction/football_betting_strategy_v1.json \
  --artifact-dir models/artifacts/dev/football_betting_meta_v1

python models/scripts/model_runner.py predict-betting-meta \
  --strategy-config models/configs/prediction/football_betting_strategy_v1.json \
  --artifact-dir models/artifacts/dev/football_betting_meta_v1 \
  --as-of 2026-10-24T22:00:00

python models/scripts/model_runner.py predict-betting-meta \
  --strategy-config models/configs/prediction/football_betting_strategy_v1.json \
  --artifact-dir models/artifacts/dev/football_betting_meta_v1 \
  --as-of 2026-10-24T22:00:00 \
  --allow-unready
```

`--as-of` jest naiwnym czasem ISO. Sama data oznacza północ.
Komend `snapshot-odds` i `settle-betting-strategy` nie ma.

Procedura publikacji kuponów agentów jest niżej, w sekcji
[Agenci kuponowi (EB-9, EB-52)](#agenci-kuponowi-eb-9-eb-52).

## Agenci kuponowi (EB-9, EB-52)

Komenda `publish-coupon-agent` publikuje kupony trzech kont z
`backend/services/coupon_agent_config.py` (`AGENTS`). Nie woła HTTP
i nie czyta JWT, więc działa przy włączonym `AUTH`. Baza to `DB_*`
tego procesu (`get_db_connection()`). Nie ma flagi środowiska,
ścieżki bazy ani pliku do późniejszego importu.

| Konto | Nogi | Noga min | Iloczyn | Mecze dnia, żeby w ogóle grać |
|---|---|---|---|---|
| `agent-kuponowy` | 1–4 | 1.50 | do 6.00 | 8 |
| `agent-single` | dokładnie 1 | 2.30 | 2.30–6.00 | 4 |
| `agent-double` | dokładnie 2 | 1.50 | 2.30–6.00 | 4 |

Pula to dzisiejsza doba `Europe/Warsaw`: piłka, wystawiona predykcja
plus kurs, mecz jeszcze nierozpoczęty. Okno kandydatów to
`[now, następna północ Warszawy)`. Jutrzejszy mecz nie wchodzi.
Mecz już rozpoczęty nie wchodzi do puli gry, nawet gdy wszedł do
licznika dnia.

Licznik dnia to liczba piłkarskich meczów doby z co najmniej jednym
wierszem `odds`, także już rozpoczętych i zakończonych. Brak kursu
wyłącza mecz z licznika. Liczba kuponów dnia zależy od tego licznika.
Sufit to 5 kuponów na agenta na dobę.

| Mecze dnia | `agent-kuponowy` | `agent-single` i `agent-double` |
|---|---|---|
| 0–3 | 0 | 0 |
| 4–7 | 0 | 1 |
| 8–19 | 1 | 1 |
| 20–29 | 1 | 2 |
| 30–39 | 1 | 3 |
| 40–49 | 2 | 4 |
| 50–59 | 2 | 5 |
| 60–89 | 3 | 5 |
| 90–119 | 4 | 5 |
| 120+ | 5 | 5 |

Jedno uruchomienie składa tyle kuponów, ile pozwala limit dnia, albo
do pierwszego `no_bet`. To samo zdarzenie `(match_id, event_id)` nie
wraca na drugi kupon tego agenta tego dnia. Ten sam mecz może wrócić
z innym zdarzeniem. Różni agenci mogą zagrać to samo zdarzenie.
Jedna noga na mecz zostaje wewnątrz jednego kuponu. Bet builder nie
jest zaimplementowany.

Domyślnie komenda **zapisuje**. `--dry-run` loguje zdarzenia i score
i nie robi INSERT. W jednym dry-runie pętla i tak zdejmuje zdarzenia
w pamięci, żeby pokazać cały komplet dnia. Kolejność jest zawsze ta
sama: najpierw dry-run, potem zapis.

Statusy:

- `published` — w tym przebiegu zapisano co najmniej jeden nowy kupon.
  Dry-run też zwraca `published`, bez insertu.
- `already_published` — agent ma już dziś tyle kuponów, ile wynosi
  limit, albo dobicie się nie udało, a kupon z wcześniejszego
  przebiegu już jest.
- `no_bet` — limit dnia wynosi 0 albo selektor nie złożył pierwszego
  kuponu i agent nie ma dziś żadnego.
- `missing_user` — brak konta albo wiersza `tipster_bankrolls`.

Gdy agent ma już 1 z 2 dozwolonych kuponów, przebieg dobija drugi i
kończy się `published`. Drugie uruchomienie po wyczerpaniu limitu
kończy się `already_published`, bez dopisania kuponu.

Kod 0: każdy agent ma `published`, `already_published` albo `no_bet`.
Kod 1: błąd I/O albo `missing_user`. Przy `--all` (albo bez
`--username`, co znaczy to samo) brak jednego konta nie przerywa
pozostałych; kod 1 jest na końcu.

`--username NAME` publikuje jedno konto. Brak tego konta albo jego
wiersza `tipster_bankrolls` to `missing_user` i kod 1, zero kuponów.

Pula bez gotowego artefaktu EB-18 zostaje przy własnym selektorze.
`--allow-unready` zwęża pulę do zapisanych `bet` także wtedy, gdy
raport nie przechodzi bramki. Agent nie importuje predyktora i nie
ładuje `model.joblib`. Agent gra wyłącznie wystawioną predykcję
komputera. Jeśli model nie wytypował zdarzenia, agent go nie bierze.

### Konta systemowe

Konta zakłada się ręcznie na każdej bazie: lokal, test, produkcja.
Migracje nie niosą wierszy. Sync nie kopiuje `users` ani
`tipster_bankrolls`. Sam deploy obrazu nie utworzy `agent-single`
ani `agent-double`.

Każde konto ma `is_system=1`, `is_admin=0`, `is_active=1`,
`first_login=0` i `display_name` równe nazwie konta. Bankroll:
`currency='PLN'`, `initial_capital=1000.00`, `unit_size=5.00`,
jak `agent-kuponowy`. Hash bcrypt wstawia właściciel przy seedzie.
Konta nie służą do logowania człowieka. Hasła nie wpisuje się do
gita. Brak konta albo bankrolla daje `missing_user`.

### Lokal i baza testowa

`DB_*` z `.env` albo ze środowiska bazy testowej. To nie jest produkcja.

```bash
python models/scripts/model_runner.py publish-coupon-agent --dry-run
python models/scripts/model_runner.py publish-coupon-agent --dry-run --allow-unready
python models/scripts/model_runner.py publish-coupon-agent
python models/scripts/model_runner.py publish-coupon-agent --username agent-single --dry-run
python models/scripts/model_runner.py publish-coupon-agent --username agent-double --dry-run
```

### Produkcja

Ta sama komenda, na VPS, w katalogu repozytorium, w kontenerze `api`
z [compose.production.yml](../compose.production.yml). Obraz musi być
zbudowany z kodu EB-52. Port `3306` zostaje zamknięty. Kontener jest
read-only: proces czyta kod z obrazu i pisze SQL do usługi `mysql`
(`DB_HOST=mysql`, `TZ=Europe/Warsaw`). Log idzie na stdout. Konto SQL
to użytkownik z `/etc/ekstrabet/api.env`, ten sam co API. Drugiego
użytkownika MySQL pod agenta nie ma.

Nie uruchamiać agenta z laptopa przez tunel ani z hasłem produkcyjnym
w lokalnym `.env`.

```bash
docker compose -f compose.production.yml exec -T api \
  python models/scripts/model_runner.py publish-coupon-agent --dry-run

docker compose -f compose.production.yml exec -T api \
  python models/scripts/model_runner.py publish-coupon-agent
```

Zanim padnie zapis bez `--dry-run`:

1. Obraz `api` na VPS jest zbudowany z kodu EB-52. Sam plik na laptopie
   nie wystarcza.
2. Na tej samej bazie są trzy konta z `AGENTS` (`agent-kuponowy`,
   `agent-single`, `agent-double`, każde `is_system=1`) i wiersze
   `tipster_bankrolls`. Sync ich nie dowiezie. Brak konta daje
   `missing_user`, kod 1 i zero kuponów tego konta. Konta zakłada
   się raz, ręcznie, na tej bazie.
3. Na produkcji są przyszłe `final_predictions` i `odds`. Pusta pula
   albo za mało meczów dnia daje `no_bet`, kod 0, bez insertu. To
   stan danych. Predykcji nie dociągamy z laptopa. Najpierw własny
   przebieg modeli na VPS, potem ponowny dry-run.
4. Dry-run: w logu nazwy kont, zdarzenia, liczba nóg, iloczyn i score,
   w bazie bez zmian.
5. Uruchomienie bez `--dry-run`.
6. Kontrola `https://<produkcja>/profile/agent-kuponowy`,
   `/profile/agent-single` i `/profile/agent-double`. Pusty stan
   to „Historia pojawi się po kuponach tego konta systemowego.”
   Ranking `/typers` liczy kupon dopiero po rozliczeniu.
7. Powtórka tego samego dnia (strefa kontenera to `Europe/Warsaw`)
   po wyczerpaniu limitu daje `already_published`, bez dopisania
   kuponu.

### Synchronizacja na produkcję

Agent i predykcja meta-modelu lecą na bazie lokalnej. Pełny przebieg
`scripts/sync/sync_local_to_prod.py` przenosi na produkcję
`betting_recommendations` (cała tabela, upsert po `id`).

Skrypt `scripts/sync/sync_local_to_prod.py` pomija `users`, `tipster_bankrolls`,
`tipster_coupons`, `tipster_coupon_legs` i `tipster_coupon_leg_events`.
Kupony kont systemowych wgrywa
`scripts/sync/sync_local_coupons_to_prod.py`: po nazwie konta, bez
kopiowania `id` kuponu. `--username agent-single` i
`--username agent-double` działają tak samo jak `agent-kuponowy`.
Trzy konta i ich bankrolle muszą już być na produkcji. Kierunek jest
jeden: lokal do produkcji.

## Starting XI piłkarski (wejście przyszłego LINEUP_V2)

EB-51 zapisuje historyczny skład rozegranego meczu piłkarskiego
z Flashscore. Request HTTP tych tabel nie uzupełnia i nie woła
Flashscore. `source` w `football_match_lineups` jest zawsze
`post_match`. Przewidywane składy przed meczem tu nie wchodzą.

Przyszły trening `LINEUP_V2` bierze jedenastkę z
`football_match_lineup_players`:

- `is_starter = 1`
- `player_id IS NOT NULL`

Cechą meczu jest wtedy skład, nie tożsamość klubu. Wiersz bez
`player_id` zostaje w tabeli dla GUI i kolejki dopasowania, ale
do treningu V2 nie wchodzi.

Minuty i pozycję V2 czyta z `minutes_played` i `position` tego
samego wiersza. Scraper kopiuje je z boxscore EB-50
(`football_player_stats`). Gdy boxscore nie ma pozycji, a skład
oznaczył bramkarza `(B)`, na składzie zostaje `GK`. Innej pozycji
ze strony składów scraper nie zgaduje. `minute_on` i `minute_off`
to minuta zmiany, nie pełny czas gry.

Formacja (`football_match_lineups.formation`) zostaje wizualna,
tak jak w LINEUP_V1: służy do rozmieszczenia slotów na boisku
i nie jest cechą modelu.

Ten projekt nie trenuje LINEUP_V2 i nie zmienia treningu
LINEUP_V1. LINEUP_V1, opisany w planie lineup-aware, bierze
uczestników meczu z `football_player_stats`, nie starting XI.

Kolumny: [db_documentation/db_documentation.md](../db_documentation/db_documentation.md).

## Zasady importów

**Może importować:** `backend.config`, `backend.database`, moduły w `models/pipeline/`.

**Nie importuje:** `api/`, `frontend/`

**Nie jest importowany przez:** `api/` (poza metadanymi z DB), `frontend/`.

**Wyjątek (tylko lokalnie):** endpoint `POST /predictions/preview` może
załadować `models.pipeline` przez
`backend/services/prediction_preview_service.py`, wyłącznie gdy
`EKSTRABET_ML_PREVIEW=1`. Ścieżki `artifact_dir` w configach JSON są
względne względem roota repozytorium (`REPO_ROOT`), nie względem CWD procesu.

Pełna mapa: [docs/repository-structure.md](../docs/repository-structure.md).
