## Stappenplan lokaal runnen - AI chatbot





## Modellen pullen:
### 1. docker-compose up -d --build 
### 2. docker exec -it ollama ollama pull nomic-embed-text
### 3. docker exec -it ollama ollama pull gemma3:4b
## Document uploaden:
### 4. Open web-browser en surf naar http://localhost:8000/docs (UI van Swagger)
### 5. Druk op POST /upload-document
### 6. Klik op try it out (rechts)
### 7. Upload een PDF (Return code zou 200 moeten zijn)
### 8. Check in de db of er nieuwe rijen zijn toegevoegd
### 9. Dan kan je een http uitvoeren in de test_main_http
