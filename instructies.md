## Stappenplan runnen van AI-chatbot

1. docker-compose up -d --build
2. docker exec -it ollama ollama pull nomic-embed-text
3. docker exec -it ai_chatbot_app bash
4. python -m app.scripts.precompute_embeddings
5. http uitvoeren
