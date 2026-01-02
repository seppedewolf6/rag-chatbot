## Stappenplan lokaal runnen - AI chatbot

## Stap 1: Login met token 
```bash
docker login registry.gitlab.com
```
Je krijgt nu prompts om in te vullen. Hier vul je onze token credentials in:
```
Username: AI-chatbot
Password: gldt-tF2YNLBsL9zUYs4yyxLX
```

## Stap 2: Run de container
Zet de docker-compose file in een leeg project van PyCharm. Vergeet ook niet in de root een map "data" te maken met daarin de init.sql file. Dit is nodig om de structuur van de database te definieren.
Vervolgens run je deze command:
```bash
docker-compose up -d 
```

## Stap 3: Verifieer dat het Werkt
Open je browser en ga naar:
```
http://localhost:3334/docs
```

## Stap 4: Pull embedding model
```bash
docker exec -it ollama ollama pull nomic-embed-text
```

## Stap 5: Pull LLM model
```bash
docker exec -it ollama ollama pull gemma3:4b
```

## Stap 6: Upload document testen:
1. Open web-browser en surf naar http://localhost:3334/docs (UI van Swagger)
2. Druk op POST /upload-document 
3. Klik op try it out (rechts)
4. Upload een PDF 
5. Kies welk model je wilt gebruiken (gemini / ollama) 
6. Geef je api key mee
7. Default is ollama

## Stap 7: Chatten met de bot
1. Open web-browser en surf naar http://localhost:3334/docs (UI van Swagger)
2. Druk op POST /chat
3. Klik op try it out (rechts)
4. Vul api key van je team in
5. Vul een geldige json in zoals hieronder:
```json
{
  "question": "string",
  "team_number": 0,
  "game_name": "string",
  "user_id": "string",
  "model_provider": "gemini"
}
```
6. Druk op execute
7. Je zou nu een antwoord van de bot moeten krijgen