-- =============================================================================
-- Ręczne domknięcie kolejki football_player_flash_unmatched
-- =============================================================================
-- Skrypt do ręcznego uruchomienia na bazie przez operatora.
-- To nie jest migracja. Nie uruchamiaj go przez apply.
--
-- Użycie:
--   1. Uruchom zapytania 1 i 2. Wybierz wiersz kolejki i players.id
--      z boxscore tego meczu i tej drużyny.
--   2. Ustaw @queue_id i @resolved_player_id, potem uruchom UPDATE.
--   3. Opcjonalnie ustaw @alias_key i dopisz alias na kolejne mecze.
--   4. Przenieś zapamiętane statystyki:
--        python apply_flashscore_queue.py
--      z katalogu scrapper_code/Pilka.
--
-- alias_key to znormalizowana nazwa Flashscore: małe litery, bez
-- polskich znaków, kropek i myślników. Przykład: 'Katsantonis A.'
-- daje 'katsantonis a'.
-- =============================================================================


-- -----------------------------------------------------------------------------
-- 1. Otwarta kolejka z kandydatami
-- -----------------------------------------------------------------------------
SELECT
    q.id AS queue_id,
    q.match_id,
    q.team_id,
    t.name AS team_name,
    q.flash_name,
    q.flash_id,
    q.shirt_number,
    q.position,
    q.reason,
    q.candidate_player_ids,
    q.minutes_played,
    q.flashscore_rating,
    q.created_at
FROM football_player_flash_unmatched q
JOIN teams t ON t.id = q.team_id
WHERE q.resolved_player_id IS NULL
ORDER BY q.match_id, q.team_id, q.flash_name;


-- -----------------------------------------------------------------------------
-- 2. Boxscore Opta wybranego meczu — ustaw @match_id z zapytania 1
-- -----------------------------------------------------------------------------
SET @match_id = 0;

SELECT
    fps.player_id,
    fps.team_id,
    p.common_name,
    p.external_flash_id,
    fps.minutes_played,
    fps.position
FROM football_player_stats fps
JOIN players p ON p.id = fps.player_id
WHERE fps.match_id = @match_id
ORDER BY fps.team_id, p.common_name;


-- -----------------------------------------------------------------------------
-- 3. Ręczne przypisanie. resolved_player_id musi być w boxscore
--    tego meczu i tej drużyny.
-- -----------------------------------------------------------------------------
SET @queue_id = 0;
SET @resolved_player_id = 0;

UPDATE football_player_flash_unmatched q
JOIN football_player_stats fps
  ON fps.match_id = q.match_id
 AND fps.team_id = q.team_id
 AND fps.player_id = @resolved_player_id
SET q.resolved_player_id = @resolved_player_id
WHERE q.id = @queue_id
  AND q.resolved_player_id IS NULL;


-- -----------------------------------------------------------------------------
-- 4. Opcjonalny alias. Pomiń, gdy @alias_key zostaje puste.
-- -----------------------------------------------------------------------------
SET @alias_key = '';

INSERT INTO football_player_name_aliases (player_id, source, alias_key)
SELECT @resolved_player_id, 'flashscore', @alias_key
WHERE @alias_key <> ''
  AND @resolved_player_id <> 0
  AND NOT EXISTS (
      SELECT 1
      FROM football_player_name_aliases a
      WHERE a.source = 'flashscore'
        AND a.alias_key = @alias_key
  );


-- -----------------------------------------------------------------------------
-- 5. Weryfikacja po UPDATE
-- -----------------------------------------------------------------------------
SELECT
    q.id AS queue_id,
    q.match_id,
    q.team_id,
    q.flash_name,
    q.resolved_player_id,
    p.common_name AS resolved_name
FROM football_player_flash_unmatched q
LEFT JOIN players p ON p.id = q.resolved_player_id
WHERE q.id = @queue_id;
