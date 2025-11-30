DROP TABLE IF EXISTS knowledge;


CREATE TABLE IF NOT EXISTS knowledge
(
    id        SERIAL PRIMARY KEY,
    source    VARCHAR(255),  -- <-- NIEUWE KOLOM TOEGEVOEGD
    category  VARCHAR(50), --Mag potentieel weg, wordt nu ingevuld met dummy data
    content   TEXT,
    embedding FLOAT8[]
);

-- -- Voorbeeld spelregels
-- INSERT INTO knowledge (category, content)
-- VALUES ('game:vier_op_een_rij', 'Je wint wanneer je vier schijven op een rij hebt.'),
--        ('game:vier_op_een_rij', 'Spelers laten om de beurt een schijf in een kolom vallen.'),
--        ('game:vier_op_een_rij', 'Het bord bestaat uit 6 rijen en 7 kolommen.'),
--        ('game:schaken', 'Het doel is de koning van de tegenstander schaakmat te zetten.'),
--        ('game:schaken', 'Elke speler heeft 16 stukken: koning, koningin, lopers, paarden, torens en pionnen.'),
--        ('game:schaken','Pionnen bewegen één vakje vooruit, behalve bij hun eerste zet, dan kunnen ze twee vakjes vooruit.'),
--        ('game:monopoly', 'Spelers kopen en verhandelen eigendommen om geld te verdienen.'),
--        ('game:monopoly', 'Het doel is al je tegenstanders failliet te laten gaan.'),
--        ('game:monopoly', 'Er zijn kans- en algemeen fonds-kaarten die effecten hebben op spelers.');
--
-- -- Voorbeeld platforminformatie
-- INSERT INTO knowledge (category, content)
-- VALUES ('platform', 'Je logt in via de login-knop rechtsboven met je gebruikersnaam en wachtwoord.'),
--        ('platform', 'Ga naar je profiel, klik op "Vrienden toevoegen" en zoek de gebruikersnaam van je vriend.'),
--        ('platform', 'Ga naar instellingen -> notificaties en kies de gewenste kanalen.'),
--        ('platform', 'Je kan je wachtwoord resetten via de "Wachtwoord vergeten"-link op de loginpagina.'),
--        ('platform', 'Bij problemen met inloggen, neem contact op met de support via support@example.com.'),
--        ('platform', 'Je kan je profiel personaliseren door een profielfoto en bio toe te voegen.'),
--        ('platform', 'De activiteit van je vrienden wordt weergegeven op je startpagina.'),
--        ('platform', 'Je kan meldingen per email of push notificatie aanpassen.'),
--        ('platform', 'Het platform heeft een zoekfunctie om spellen en gebruikers te vinden.');
