# JSON Structuur voor AI Bordspelplatform

## 1. Spellen (Games)

Elk spel wordt opgeslagen als één JSON-bestand in `data/games/`:

```json
{
  "name": "Dammen",
  "description": "Dammen is een bordspel voor twee spelers. Elke speler heeft 20 schijven. Spelers doen om de beurt een zet. Doel is alle stukken van de tegenstander te slaan of hem te blokkeren zodat hij geen zet meer kan doen. Online variant via virtueel bord.",
  "rules": [
    "Het dambord bestaat uit 8 rijen en 8 kolommen (64 velden). Enkel de donkere velden worden gebruikt. Hoekveld linksonder moet donker zijn. Spelers verplaatsen stukken diagonaal over donkere velden.",
    "Schijf: kan 1 vakje diagonaal vooruit bewegen. Kan vooruit en achteruit slaan. Schijf die overkant bereikt wordt dam. Tijdens meerslag die overkant passeert maar moet terug → blijft schijf.",
    "Dam: kan 1 of meerdere vakjes diagonaal vooruit/achteruit bewegen en slaan. Na slaan hoeft dam niet direct achter laatst geslagen stuk te staan.",
    "Startspel: wit begint altijd.",
    "Slaan verplicht. Meerslag gaat voor. Als dam en schijf evenveel stukken kunnen slaan, mag speler kiezen; damslag gaat niet automatisch voor.",
    "Pas na voltooien slag/meerslag mogen geslagen stukken van bord worden genomen.",
    "Tijdens slaan mag stuk niet twee keer over hetzelfde stuk springen, wel twee keer over hetzelfde lege veld.",
    "Aanraken is zetten: als een stuk wordt aangeraakt waarmee legale zet mogelijk is, moet hiermee zet uitgevoerd worden.",
    "Sportiviteit: fouten tegenstander melden en zet herstellen mag, of door spelen zonder correctie.",
    "Verlies: geen legale zet meer → verlies. Remise: niemand kan winnen, ook bij ongelijk aantal stukken.",
    "Bijzonderheden: meerslag = alle mogelijke slagen uitvoeren. Promotie = schijf overkant → dam."
  ]
}
```

Belangrijk:
name → uniek, verplicht.
description → optioneel.
rules → lijst van strings die de spelregels in volgorde bevat.

## 2. Platform informatie (PlatformInfo)

Platform JSON-bestanden bevatten configuratie, instructies, instellingen en andere informatie. Elk bestand wordt opgeslagen in data/platform/.

Voorbeeldbestand account.json:
```json
{
  "registratie": {
    "stappen": [
      "Ga naar de startpagina en klik op 'Account aanmaken'.",
      "Voer een geldig e-mailadres in.",
      "Kies een sterk wachtwoord.",
      "Bevestig je registratie via e-mail."
    ],
    "vereisten": {
      "minimale_leeftijd": "13 jaar",
      "wachtwoord_policy": [
        "Minimaal 10 tekens",
        "Minimaal één hoofdletter",
        "Minimaal één cijfer"
      ]
    }
  },
  "inloggen": {
    "methodes": [
      "E-mail en wachtwoord",
      "Google account",
      "Microsoft account"
    ]
  }
}

```

Belangrijk:
JSON kan meerdere niveaus van dicts en lijsten bevatten. 
Flattening: alle nested keys worden opgeslagen in de database als een enkele string met puntnotatie:
- registratie.stappen
- registratie.vereisten.minimale_leeftijd
- inloggen.methodes

Lijsten worden in de database opgeslagen als newline-separated strings in de value kolom.
Bestandsnaam is optioneel, dient vooral als referentie (account.json, navigation.json, settings.json, etc.).
Elk onderwerp (bijvoorbeeld registratie, navigatie, instellingen) kan een apart JSON-bestand zijn.

Tips voor toevoegen van nieuwe JSON-bestanden
- Games: één JSON per spel. Naam van bestand is optioneel, content moet name, optioneel description en rules bevatten.
- Platform info: één JSON per onderwerp. Gebruik duidelijke bestandsnamen (account.json, navigation.json, community.json, etc.).
- Flattening wordt automatisch gedaan bij seeding, dus nested dicts/lijsten hoeven niet aangepast te worden.

Unieke keys:
- Games → name
- Platform → key (geflattende key uit JSON)