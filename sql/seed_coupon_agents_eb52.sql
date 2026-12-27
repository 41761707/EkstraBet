-- Skrypt do ręcznego uruchomienia na bazie przez właściciela.
-- Seed kont systemowych EB-52: agent-single i agent-double.
-- To nie jest migracja. Runner apply tego pliku nie czyta.
-- Agent tego pliku nie uruchamia. Sync users i tipster_bankrolls
-- nie kopiuje, więc ten sam skrypt trzeba puścić osobno na każdej bazie.
--
-- Przed INSERT użytkowników podmień oba placeholdery na hash bcrypt
-- (60 znaków, prefiks $2b$). Hash wygeneruj lokalnie, hasła nie
-- wpisuj do gita. Konta nie służą do logowania człowieka.
-- Przykład:
--   python -c "from backend.services.auth_service import hash_password; print(hash_password('TU_HASLO'))"
--
-- Ponowne uruchomienie nie dubluje użytkownika ani bankrolla.
-- Istniejącego wiersza nie nadpisuje: hash, uuid i kapitał zostają.

SET @agent_single_password_hash = 'REPLACE_WITH_BCRYPT_HASH_AGENT_SINGLE';
SET @agent_double_password_hash = 'REPLACE_WITH_BCRYPT_HASH_AGENT_DOUBLE';

START TRANSACTION;

-- Placeholder nie jest hashem. Gdy konta już są, INSERT i tak nic nie doda.
INSERT INTO users (
    username,
    password_hash,
    display_name,
    is_active,
    is_admin,
    is_system,
    first_login,
    uuid)
SELECT
    'agent-single',
    @agent_single_password_hash,
    'agent-single',
    1,
    0,
    1,
    0,
    UUID()
WHERE NOT EXISTS (
    SELECT 1
    FROM users
    WHERE username = 'agent-single')
  AND @agent_single_password_hash LIKE '$2%'
  AND CHAR_LENGTH(@agent_single_password_hash) = 60;

INSERT INTO users (
    username,
    password_hash,
    display_name,
    is_active,
    is_admin,
    is_system,
    first_login,
    uuid)
SELECT
    'agent-double',
    @agent_double_password_hash,
    'agent-double',
    1,
    0,
    1,
    0,
    UUID()
WHERE NOT EXISTS (
    SELECT 1
    FROM users
    WHERE username = 'agent-double')
  AND @agent_double_password_hash LIKE '$2%'
  AND CHAR_LENGTH(@agent_double_password_hash) = 60;

INSERT INTO tipster_bankrolls (
    user_id,
    currency,
    initial_capital,
    unit_size)
SELECT
    u.id,
    'PLN',
    1000.00,
    5.00
FROM users u
WHERE u.username IN ('agent-single', 'agent-double')
  AND NOT EXISTS (
    SELECT 1
    FROM tipster_bankrolls b
    WHERE b.user_id = u.id);

COMMIT;

-- Kontrola: dwa konta is_system=1 i dwa bankrolle 1000.00 / 5.00.
-- Pusty bankroll przy istniejącym userze znaczy, że get_by_username
-- nadal zwróci brak konta (INNER JOIN z tipster_bankrolls).
SELECT
    u.id,
    u.username,
    u.display_name,
    u.is_active,
    u.is_admin,
    u.is_system,
    u.first_login,
    b.currency,
    b.initial_capital,
    b.unit_size
FROM users u
LEFT JOIN tipster_bankrolls b ON b.user_id = u.id
WHERE u.username IN ('agent-single', 'agent-double')
ORDER BY u.username;
