# Documentatie: Chatbot Service

## Introductie
De Chatbot Service fungeert als de centrale intelligentie-hub van de applicatie. De service is gebouwd met **FastAPI** en maakt gebruik van een **RAG-architectuur** (Retrieval-Augmented Generation). Hiermee kan de chatbot vragen beantwoorden op basis van specifieke, geüploade documenten (zoals handleidingen van games).

De belangrijkste functionaliteiten zijn:
* **Document Processing:** PDF-bestanden omzetten in doorzoekbare vectoren.
* **Intelligente Chat:** Antwoorden genereren via LLM's (Ollama/OpenAI) met context-injectie.
* **Aanbevelingssysteem:** Gepersonaliseerde game-aanbevelingen op basis van gebruikersprofielen.
* **Performance Optimalisatie:** Een semantische cache die herhaalde vragen direct afhandelt zonder de LLM aan te roepen.

---
## 1. Security & Authenticatie
Om de integriteit van de service te waarborgen, is elk endpoint beveiligd met een API-key validatie. De logica hiervoor bevindt zich in `app/infrastructure/auth`.

* **Configuratie (`api_key_config`)**:
    * **Laden van keys:** Via `_load_keys` worden de toegestane API-keys ingeladen vanuit de `.env` omgeving.
    * **Team Mapping:** De `TEAM_ENV_MAPPING` koppelt specifieke keys aan teamnamen. Dit stelt de service in staat om per request te identificeren welk team de aanroep doet (multi-tenancy).
* **Validatie (`verify_api_key`)**:
    * Deze functie fungeert als een FastAPI *Dependency*.
    * Het controleert de `X-API-KEY` header. Indien de key ontbreekt of ongeldig is, wordt een `403 Forbidden` error teruggegeven. Bij succes wordt de naam van het geauthenticeerde team geretourneerd.

---



## 2. Uploaden van een PDF (`/upload-document`)
Deze methode vormt de basis van de kennisbank. Zonder geüploade documenten heeft de RAG-flow geen context om uit te putten.

### Procesverloop
Wanneer een gebruiker een PDF-bestand uploadt via het `/upload-document` endpoint, worden de volgende stappen doorlopen:

1. **Validatie**:
     * Er wordt direct gecontroleerd of het bestand daadwerkelijk een `.pdf` extensie heeft.

2. **Extractie & Chunking (`process_pdf_for_rag`)**:
    * **Extractie:** De PDF wordt ingelezen en de tekst wordt geëxtraheerd met behulp van de `pypdf` bibliotheek.
    * **Analyse:** De tekst van de eerste pagina (`first_page_text`) wordt apart geanalyseerd. Met de functie `extract_title_and_intro` worden de titel en inleiding geïdentificeerd om later metadata te genereren.
    * **Splitsing:** Met behulp van `langchain_text_splitters` wordt de volledige tekst opgesplitst in kleinere segmenten (**chunks**) via de methode `chunk_text_langchain`.
        * Deze methode gebruikt de `RecursiveCharacterTextSplitter` om tekst op een semantische manier op te delen.
        * Er wordt gewerkt met een **overlap** tussen de chunks om de context tussen opeenvolgende tekstblokken optimaal te behouden.
    * **Metadata Generatie:** De titel en introductie worden aan een LLM (Gemini of Ollama) meegegeven om de context te bepalen. Dit resulteert in twee scenario's:
        * **PDF over een game:** Metadata bevat de *titel* + *gamenaam* + *teamnummer*.
        * **PDF over het platform:** Metadata bevat de *titel* + de tag `"general"`.
    * **Resultaat:** De verwerkte chunks worden teruggegeven voor de volgende fase.

3. **Vector Embedding (`embed_text`)**:
   * Voor elke chunk wordt een metadata-string samengesteld (metadata + chunk_tekst).
   * Deze tekst wordt naar een embedding-model gestuurd, dat de tekst omzet in een numerieke vector (een lijst met getallen). Deze vector representeert de *betekenis* van de tekst.

4. **Database Opslag (`insert_knowledge_chunk`)**:
   * De bestandsnaam, metadata, tekst chunk en embedding vector worden opgeslagen in de database.
   * Als alle chunks succesvol zijn verwerkt, volgt een `db.commit()`. Bij een fout wordt een `rollback()` uitgevoerd om inconsistente data te voorkomen.

### Technische Specificaties
* **Endpoint:** `POST /upload-document`
* **Content-Type:** `multipart/form-data`
* **Belangrijkste parameters:**
    * `file`: Het fysieke PDF-bestand.
    * `provider`: De metadata provider (ollama / gemini).
* **Error Handling:**
    * `400`: Ongeldig bestandstype.
    * `422`: Tekstextractie mislukt.
    * `500`: Interne serverfout (inclusief database rollback).

---

## 3. Chat Functionaliteit (`/chat`)
Het `/chat` endpoint is het meest complexe onderdeel van de service. Het combineert intent-detectie, caching en RAG.

### Procesverloop
1. **Intent Detectie (Recommendations)**:
   * Er wordt eerst gecontroleerd of de vraag een verzoek om aanbevelingen is (`is_recommendation_question`).
   * Indien ja, wordt het `user_id` opgehaald en wordt er een API call gedaan (`fetch_recommendations(user_id)`) naar de recommendation service met de vraag voor recommendations voor deze specifieke user.
   * Daarna wordt er een antwoord samengesteld op basis van vooraf gedefinieerde templates. 
   * De response bevat een lijst van aanbevolen games.

2. **Game Detectie & Normalisatie**:
   * De service probeert de game-naam uit de vraag of request-json te extraheren (`extract_game_name_from_question`).
   * De vraag wordt genormaliseerd voor consistente verwerking.

3. **Semantic Caching (`get_cached_answer`)**:
   * De vraag wordt omgezet in een embedding. De database wordt doorzocht op gelijkaardige vragen die al eerder beantwoord zijn voor dit team en deze game.
   * **Cache HIT:** Het opgeslagen antwoord wordt direct teruggestuurd (besparing van LLM-kosten en tijd).
   * **Cache MISS:** De flow gaat door naar de RAG-fase.

4. **RAG Query & LLM Generatie**:
   * `rag_query` zoekt alle relevante chunks op door middel van teamnummer en gamenaam. 
        * In `sqlalchemy_repository` heb je de methode `get_context` die dient als een **1e filter** zodat je enkel de relevante chunks uit de database haalt.
        * Dit doet het door middel van de parameters: `game_name` & `team_number`
        * **Opmerking:** als de `game_name` niet aanwezig is dan denkt de methode dat de vraag gaat over het platform.
        * Na het ophalen van de nodige context wordt de vraag geëmbed. Vervolgens wordt voor elke chunk de cosine similarity berekend tussen de chunk zelf en de vraag. Hoe hoger deze score hoe meer ze met elkaar te maken hebben. Het resultaat is een top 6 en dit is de **2e filter**.
        * Als **3e filter** hebben we een reranker model die de resultaten van de cosine similarity nog eens vergelijkt met de vraag om de zoekruimte verder te verkleinen. Zo krijg je een veel nauwkeuriger antwoord die de top 3 chunks bevat.
   * De gevonden context wordt samen met de vraag naar de gekozen LLM gestuurd (`llm_service.get_answer`). 
   * Het nieuwe antwoord wordt opgeslagen in de cache/db en teruggestuurd naar de gebruiker.

### Technische Specificaties
* **Endpoint:** `POST /chat`
* **Body**:

```json
{
  "question": "string",
  "team_number": 0,
  "game_name": "string",
  "user_id": "string",
  "model_provider": "ollama"
}
```

* **Statuscodes:**
    * `200`: Succesvol antwoord gegenereerd.
    * `503`: AI-service (Ollama/OpenAI) niet bereikbaar.
    * `500`: Onverwachte fout.

---

## 4. Streaming Chat (`/chat/stream`)
Het `/chat/stream` endpoint biedt dezelfde intelligentie als de standaard chatfunctie, maar stuurt het antwoord in kleine stukjes (**chunks**) terug naar de client zodra ze worden gegenereerd. Dit verbetert de gebruikerservaring aanzienlijk bij langere antwoorden.



### Procesverloop & Logica
Deze methode volgt exact dezelfde stappen als de reguliere `/chat` methode voor de verwerking van de vraag:

1. **Intent Detectie & Recommendations**: Indien een aanbevelingsvraag wordt gedetecteerd, worden de games opgehaald. Het resultaat wordt via `stream_text` als een stream teruggegeven.
2. **Game Detectie & Normalisatie**: De service identificeert over welke game de vraag gaat en normaliseert de tekst.
3. **Semantic Cache Check**: Er wordt gezocht naar een bestaand embedding-antwoord. 
    * **Bij een HIT:** Het gecachte antwoord wordt gestreamd via `stream_cached_answer`.
    * **Bij een MISS:** De RAG-flow wordt gestart.
4. **RAG & Context Retrieval**: Relevante informatie wordt uit de database gehaald op basis van de gedetecteerde game of algemene ("general") informatie.

### Het Verschil: Streaming Generatie
Waar de standaard `/chat` wacht tot de volledige tekst klaar is, maakt deze methode gebruik van een `Generator` en de `StreamingResponse` van FastAPI:

* **Real-time output:** Via `llm_service.get_streaming_answer` worden tokens direct van de LLM doorgegeven aan de client.
* **Asynchrone Caching:** Terwijl het antwoord naar de gebruiker wordt gestreamd, bouwt de service de volledige tekst op in de variabele `full_answer`.
* **Post-Stream Opslag:** Pas nadat de stream volledig is afgerond, wordt de `store_cached_answer` functie aangeroepen om het volledige antwoord in de database op te slaan voor toekomstig gebruik.

### Technische Specificaties
* **Endpoint:** `POST /chat/stream`
* **Body**:
```json
{
  "question": "string",
  "team_number": 0,
  "game_name": "string",
  "user_id": "string",
  "model_provider": "ollama"
}
```
* **Response Type:** `text/plain` (StreamingResponse)
* **Voordeel:** Lagere "Time To First Token" (TTFT), waardoor de interface sneller aanvoelt voor de eindgebruiker.

---

## 5. Database schema

![IPJ3 klassediagram - AI-Chatbot - DB-schema.png](images/IPJ3%20klassediagram%20-%20AI-Chatbot%20-%20DB-schema.png)



