## Stappenplan runnen van AI-chatbot

### Oude stappen
1. docker-compose up -d --build
2. docker exec -it ollama ollama pull nomic-embed-text
3. docker exec -it ai_chatbot_app bash
4. python -m app.scripts.precompute_embeddings
5. http uitvoeren

### Nieuwste stappen
1. docker-compose up -d --build
2. docker exec -it ollama ollama pull nomic-embed-text
3. Open web-browser en surf naar http://localhost:8000/docs (UI van Swagger)
4. Druk op POST /upload-document
5. Klik op try it out (rechts)
6. Upload een PDF (Return code zou 200 moeten zijn)
7. Check in de db of er nieuwe rijen zijn toegevoegd
8. Dan kan je een http uitvoeren in de test_main_http

