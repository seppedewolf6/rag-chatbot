-- ./data/init.sql
-- (optioneel) voeg hier raw SQL seeds toe; de Python seed in init_db.py doet al hetzelfde.


-- reset_db.sql

-- Zorg dat er geen foutmeldingen komen door foreign key constraints
SET session_replication_role = replica;

-- Verwijder alle data uit de child tabel eerst
TRUNCATE TABLE game_rules RESTART IDENTITY CASCADE;

-- Verwijder alle data uit de parent tabel
TRUNCATE TABLE games RESTART IDENTITY CASCADE;

TRUNCATE TABLE platform_info RESTART IDENTITY CASCADE;
-- Zet session replication role terug naar normaal
SET session_replication_role = DEFAULT;
