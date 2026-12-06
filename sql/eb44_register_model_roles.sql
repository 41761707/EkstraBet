-- Pretendent Poisson V2. active = 0, żeby nie publikował przed awansem.
-- Rodzina idzie przez event_family_mappings (MIN), tak jak skład.
-- Zdarzenie 174 jest też w GOALS-6-CLASSES. MIN zostawia GOALS,
-- tę samą rodzinę co mistrz V1. Wynik 0:0 jest szukany po nazwie.
-- Plik uruchamia właściciel ręcznie. Nie jest migracją schematu.
-- Drugie uruchomienie dopisze kolejny wiersz models: nazwa nie jest unikalna.

INSERT INTO models (name, active, sport_id)
VALUES ('FOOTBALL_GOALS_POISSON_V2', 0, 1);

INSERT INTO event_model_families (
    model_id, event_family_id, status, status_changed_at)
SELECT m.id,
       (SELECT MIN(event_family_id)
        FROM event_family_mappings
        WHERE event_id = 1),
       'challenger',
       NOW()
FROM models m
WHERE m.name = 'FOOTBALL_GOALS_POISSON_V2';

INSERT INTO event_model_families (
    model_id, event_family_id, status, status_changed_at)
SELECT m.id,
       (SELECT MIN(event_family_id)
        FROM event_family_mappings
        WHERE event_id = 6),
       'challenger',
       NOW()
FROM models m
WHERE m.name = 'FOOTBALL_GOALS_POISSON_V2';

INSERT INTO event_model_families (
    model_id, event_family_id, status, status_changed_at)
SELECT m.id,
       (SELECT MIN(event_family_id)
        FROM event_family_mappings
        WHERE event_id = 8),
       'challenger',
       NOW()
FROM models m
WHERE m.name = 'FOOTBALL_GOALS_POISSON_V2';

INSERT INTO event_model_families (
    model_id, event_family_id, status, status_changed_at)
SELECT m.id,
       (SELECT MIN(event_family_id)
        FROM event_family_mappings
        WHERE event_id = 174),
       'challenger',
       NOW()
FROM models m
WHERE m.name = 'FOOTBALL_GOALS_POISSON_V2';

INSERT INTO event_model_families (
    model_id, event_family_id, status, status_changed_at)
SELECT m.id,
       (SELECT MIN(event_family_id)
        FROM event_family_mappings
        WHERE event_id = (
            SELECT MIN(id) FROM events WHERE name = '0:0')),
       'challenger',
       NOW()
FROM models m
WHERE m.name = 'FOOTBALL_GOALS_POISSON_V2';
