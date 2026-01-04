# Instructies: Google Gemini API Key aanmaken

Volg deze stappen om toegang te krijgen tot de Gemini API via Google AI Studio.

### 1. Inloggen
1. Ga naar [Google AI Studio](https://aistudio.google.com/).
2. Log in met je **Google-account** (Gmail of Google Workspace).
   - *Let op:* Als je een zakelijk Workspace-account gebruikt, moet je beheerder mogelijk eerst toegang tot "Google AI Studio" inschakelen.

### 2. De API Key aanmaken
1. Zodra je bent ingelogd, zie je linksboven een menu. Klik op de knop **"Get API key"** (sleutel icoontje).
2. Je komt nu op de API-sleutels pagina. Klik op de blauwe knop:
   - **"Create API key in new project"** (als dit je eerste keer is).
   - Of kies een bestaand Google Cloud Project als je dat al hebt.
3. Er verschijnt een pop-up met je nieuwe API-sleutel.

### 3. Sleutel opslaan en beveiligen
1. Klik op **"Copy"** om de sleutel te kopiëren.
2. **Belangrijk:** Sla deze sleutel direct op in je `.env` bestand van je project:
   ```env
   GEMINI_API_KEY=jouw_gekopieerde_sleutel_hier