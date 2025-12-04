# 🎤 Voice AI Assistant - MVP

Interaktyvi balso asistentas su atmintimi, žiniatinklio paieška ir natūraliu pokalbiu.

## ✨ Funkcionalumas

### Core Features
- **🎙️ Balso įrašymas**: Įrašykite žinutes per mikrofoną
- **🗣️ STT (Speech-to-Text)**: Automatinis balso konvertavimas į tekstą
- **🤖 LLM Integration**: Protingi atsakymai naudojant OpenAI, Gemini ar kitus LLM
- **🔊 TTS (Text-to-Speech)**: AI atsakymai konvertuojami į garsą
- **🧠 Atmintis**: Išsaugokite svarbią informaciją sakydami "remember that..."
- **🔍 Web Search**: Automatinė interneto paieška faktiniams klausimams
- **💬 Pokalbio istorija**: Palaikomas pokalbio kontekstas

### Atminties funkcionalumas
- Pasakykite **"remember that [something]"** arba **"atsimink kad [kažkas]"** - sistema išsaugos informaciją
- Visos atmintys automatiškai pridedamos prie AI konteksto
- Galite peržiūrėti visas atmintis UI
- (Ateityje) Galite pamiršti atmintis naudojant "forget" komandą

### Web Search
- Sistema automatiškai atlieka paiešką, kai klausimai apie naujausią informaciją
- Paieškos rezultatai įtraukiami į AI kontekstą

## 📁 Projekto struktūra

```
voice-ai-assistant/
├── backend/
│   ├── main.py              # FastAPI aplikacija ir endpoint'ai
│   ├── memory_manager.py    # Atminties valdymas (JSON/DB)
│   ├── stt_adapter.py       # Speech-to-Text adapteris
│   ├── tts_adapter.py       # Text-to-Speech adapteris
│   ├── llm_adapter.py       # LLM integracija (OpenAI/Gemini/kt)
│   └── web_search.py        # Web search funkcionalumas
├── frontend/
│   ├── index.html           # Web UI
│   ├── styles.css           # Stiliai
│   └── app.js               # Frontend logika
├── static/                  # Audio failų saugykla
├── requirements.txt         # Python priklausomybės
├── .env.example            # Pavyzdinė konfigūracija
└── README.md               # Šis failas
```

## 🚀 Greitas startas

### 1. Reikalavimai

- **Python 3.8+**
- **Naršyklė** su mikrofono palaikymu (Chrome, Firefox, Edge)
- **API raktai** bent vienam provider'iui (žr. konfigūraciją žemiau)

### 2. Diegimas

#### a) Clone arba atsisiųskite projektą

```bash
cd voice-ai-assistant
```

#### b) Sukurkite Python virtualią aplinką

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

#### c) Įdiekite priklausomybes

```bash
pip install -r requirements.txt
```

### 3. Konfigūracija

#### a) Sukurkite `.env` failą

```bash
copy .env.example .env    # Windows
cp .env.example .env      # Linux/Mac
```

#### b) Įdėkite API raktus į `.env` failą

**Minimalus setup su OpenAI:**

```env
STT_PROVIDER=openai
TTS_PROVIDER=openai
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-api-key-here
```

**Setup su Google Gemini LLM:**

```env
STT_PROVIDER=openai
TTS_PROVIDER=openai
LLM_PROVIDER=gemini
OPENAI_API_KEY=sk-your-openai-key-here
GEMINI_API_KEY=your-gemini-key-here
```

**Papildoma web search (optional):**

```env
SEARCH_PROVIDER=serpapi
SERPAPI_KEY=your-serpapi-key-here
```

### 4. Paleiskite aplikaciją

#### a) Paleiskite backend serverį

```bash
cd backend
python main.py
```

Arba naudojant uvicorn tiesiogiai:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Backend'as bus pasiekiamas: `http://localhost:8000`

#### b) Paleiskite frontend'ą

Atverkite `frontend/index.html` naršyklėje arba naudokite paprastą HTTP serverį:

**Python HTTP serveris:**
```bash
# Python 3
python -m http.server 3000 --directory frontend

# Arba naudojant Python 2
python -m SimpleHTTPServer 3000
```

**Node.js HTTP serveris (jei turite Node.js):**
```bash
npx http-server frontend -p 3000
```

Frontend'as bus pasiekiamas: `http://localhost:3000`

### 5. Naudojimas

1. **Atverkite frontend'ą** naršyklėje (`http://localhost:3000`)
2. **Leiskite mikrofono prieigą** kai naršyklė paprašo
3. **Spauskite "Start Recording"** mygtukką
4. **Kalbėkite** į mikrofoną
5. **Spauskite "Stop Recording"** kai baigsite
6. **Laukite** - sistema:
   - Transkribuos jūsų žinutę
   - Patikrinks ar norite ką nors įsiminti
   - Generuos AI atsakymą
   - Konvertuos atsakymą į garsą
7. **Klausykitės** AI atsakymo (automatiškai atkuriamas)

#### Atminties naudojimas

Pasakykite:
- *"Remember that my favorite color is blue"*
- *"Atsimink kad mano gimtadienis yra sausio 15"*
- *"Remember that I work at Acme Corp"*

Vėliau AI prisimins šią informaciją pokalbiuose!

## 🔧 API Provider'ių pasirinkimas

### STT (Speech-to-Text)

| Provider | Setup | Privalumai |
|----------|-------|-----------|
| **OpenAI Whisper** | `STT_PROVIDER=openai` | Tikslus, daugiakalbis, paprastas |
| Google Cloud | `STT_PROVIDER=google` | Labai tikslus, greitas |
| Azure Speech | `STT_PROVIDER=azure` | Enterprise lygio |
| Local Whisper | `STT_PROVIDER=whisper-local` | Nemokamai, offline |

### TTS (Text-to-Speech)

| Provider | Setup | Privalumai |
|----------|-------|-----------|
| **OpenAI TTS** | `TTS_PROVIDER=openai` | Natūralus, greitas, įperkamai |
| ElevenLabs | `TTS_PROVIDER=elevenlabs` | Labai natūralus, daugybė balsų |
| Google Cloud | `TTS_PROVIDER=google` | Aukšta kokybė |
| Azure Speech | `TTS_PROVIDER=azure` | Daug kalbų |

### LLM (Language Model)

| Provider | Setup | Privalumai |
|----------|-------|-----------|
| **OpenAI GPT** | `LLM_PROVIDER=openai` | Labai protingas, universalus |
| Google Gemini | `LLM_PROVIDER=gemini` | Nemokamai, greitas |
| Anthropic Claude | `LLM_PROVIDER=anthropic` | Labai protingas, saugus |
| Ollama (Local) | `LLM_PROVIDER=ollama` | Nemokamai, offline |

### Web Search

| Provider | Setup | Privalumai |
|----------|-------|-----------|
| **SerpAPI** | `SEARCH_PROVIDER=serpapi` | Paprastas, patikimas |
| Google Custom | `SEARCH_PROVIDER=google` | Oficialus Google API |
| Bing Search | `SEARCH_PROVIDER=bing` | Microsoft ekosistema |
| Brave Search | `SEARCH_PROVIDER=brave` | Privacy-focused |

## 📡 API Endpoints

### `POST /api/voice-query`
Pagrindinė endpoint'as balso užklausoms.

**Request:**
- `audio`: Audio failas (multipart/form-data)

**Response:**
```json
{
  "user_text": "What's the weather today?",
  "ai_text": "According to current information...",
  "audio_url": "/static/response_abc123.mp3"
}
```

### `GET /api/memories`
Gauti visas vartotojo atmintis.

**Response:**
```json
[
  {
    "content": "My favorite color is blue",
    "timestamp": "2025-01-15T10:30:00"
  }
]
```

### `POST /api/memories/forget`
Pamiršti atmintį pagal tekstą.

**Request:**
```json
{
  "text": "favorite color"
}
```

### `DELETE /api/conversation/clear`
Išvalyti pokalbio istoriją.

## 🔒 Saugumas (Production)

⚠️ **Šis MVP skirtas development'ui!** Prieš naudojant production'e:

1. **Įdiekite CORS taisykles**: Pakeiskite `allow_origins=["*"]` į konkrečius domenus
2. **Pridėkite autentifikaciją**: JWT arba session-based auth
3. **Rate limiting**: Apsisaugokite nuo API abuse
4. **API key validation**: Validuokite ir saugokite API raktus
5. **HTTPS**: Naudokite TLS sertifikatus
6. **Sanitizuokite input'us**: Apsisaugokite nuo injection atakų
7. **File upload limits**: Apribokite audio failų dydžius

## 🐛 Troubleshooting

### Backend nepasileido?

**Klaida: `ModuleNotFoundError`**
```bash
# Įsitikinkite, kad virtual environment aktyvuotas
pip install -r requirements.txt
```

**Klaida: `API key not set`**
- Patikrinkite, ar `.env` failas egzistuoja backend/ direktorijoje
- Įsitikinkite, kad API raktai teisingi

### Frontend neprisijungia prie backend'o?

**CORS klaida:**
- Įsitikinkite, kad backend'as paleistas (`http://localhost:8000`)
- Patikrinkite `API_BASE_URL` kintamąjį `frontend/app.js`

**Mikrofono prieiga neveikia:**
- Naudokite HTTPS arba `localhost`
- Patikrinkite naršyklės permissions
- Bandykite Chrome arba Firefox

### Audio neatkuriamas?

**Audio format problemos:**
- Patikrinkite, ar `static/` direktorija egzistuoja
- Įsitikinkite, kad backend'as turi write permissions
- Pabandykite kitą TTS provider'į

### Atmintys nesisaugo?

**JSON file klaidos:**
- Patikrinkite, ar backend'as turi write permissions
- Pažiūrėkite ar `memories.json` failas sukurtas backend/ direktorijoje
- Patikrinkite backend'o log'us

## 🚧 Ateities plėtros (Post-MVP)

- [ ] **Multi-user support**: Vartotojų autentifikacija ir sesijos
- [ ] **Google Sheets integration**: Atmintis saugojimas Google Sheets
- [ ] **Forget functionality**: "Forget that..." komandos
- [ ] **Voice activation**: Wake word ("Hey Assistant")
- [ ] **Conversation export**: Eksportuoti pokalbių istoriją
- [ ] **Custom voices**: Vartotojo pasirinkti TTS balsai
- [ ] **Mobile app**: React Native arba Flutter aplikacija
- [ ] **Multi-language**: Automatinis kalbos aptikimas
- [ ] **Sentiment analysis**: Emocinė analizė
- [ ] **Custom tools**: LLM function calling su papildomomis funkcijomis

## 📝 Licencija

MIT License - naudokite laisvai!

## 🤝 Contribution

Pull request'ai laukiami! Prašome:
1. Fork'inti projektą
2. Sukurti feature branch'ą
3. Commit'inti pakeitimus
4. Push'inti į branch'ą
5. Atidaryti Pull Request

## 📧 Kontaktai

Klausimams ar problemoms - atidarykite GitHub Issue.

---

**Sukurta su ❤️ naudojant FastAPI, OpenAI, ir Google Gemini**
