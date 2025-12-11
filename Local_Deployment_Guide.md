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

## Stap 2: Download de Docker Image
```bash
docker pull registry.gitlab.com/kdg-ti/integratieproject-j3/teams-25-26/team3/ai-chatbot:latest

```

## Stap 3: Start de Service
```bash
docker run -d -p 3334:8000 --name ai-chatbot-service registry.gitlab.com/kdg-ti/integratieproject-j3/teams-25-26/team3/ai-chatbot:latest
```

## Stap 4: Verifieer dat het Werkt
Open je browser en ga naar:
```
http://localhost:3334/docs
```

## Stap 5: Start alle containers
```bash
docker-compose up -d --build
```

## Stap 6: Pull embedding model
```bash
docker exec -it ollama ollama pull nomic-embed-text
```

## Stap 7: Pull LLM model
```bash
docker exec -it ollama ollama pull gemma3:4b
```

## Stap 8: Upload document testen:
1. Open web-browser en surf naar http://localhost:3334/docs (UI van Swagger)
2. Druk op POST /upload-document 
3. Klik op try it out (rechts)
4. Upload een PDF (Return code zou 200 moeten zijn)

## Stap 9: Chatten met de bot
1. Open web-browser en surf naar http://localhost:3334/docs (UI van Swagger)
2. Druk op POST /chat
3. Klik op try it out (rechts)
4. Vul een geldige json in zoals hieronder:
```json
{
  "question": "string",
  "team_number": 0,
  "game_name": "string"
}
```
5. Druk op execute
6. Je zou nu een antwoord van de bot moeten krijgen