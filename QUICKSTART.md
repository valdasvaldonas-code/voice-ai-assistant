# 🚀 Quick Start Guide

Greičiausias būdas paleisti Voice AI Assistant projektą.

## ⚡ 5 Minute Setup

### Windows

1. **Atsisiųskite projektą**
   ```bash
   cd voice-ai-assistant
   ```

2. **Sukurkite `.env` failą**
   ```bash
   copy .env.example .env
   notepad .env
   ```

3. **Įdėkite OpenAI API raktą**
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

4. **Paleiskite aplikaciją**
   ```bash
   run.bat
   ```

5. **Atsidarys naršyklė** - ready! 🎉

### Linux/Mac

1. **Atsisiųskite projektą**
   ```bash
   cd voice-ai-assistant
   ```

2. **Sukurkite `.env` failą**
   ```bash
   cp .env.example .env
   nano .env  # arba vim, code, etc.
   ```

3. **Įdėkite OpenAI API raktą**
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

4. **Padarykite run.sh executable**
   ```bash
   chmod +x run.sh
   ```

5. **Paleiskite aplikaciją**
   ```bash
   ./run.sh
   ```

6. **Atsidarys naršyklė** - ready! 🎉

## 🔑 Kur gauti API raktus?

### OpenAI (Rekomenduojama pradžiai)
1. Eikite į [platform.openai.com](https://platform.openai.com)
2. Registruokitės / prisijunkite
3. Eikite į API keys
4. Create new secret key
5. Nukopijuokite raktą į `.env` failą

**Kaina**: ~$0.006 už Whisper STT minutę, ~$0.015 už TTS 1K simbolių, ~$0.15/$0.60 už GPT-4o-mini 1M tokenų

### Google Gemini (Nemokama alternatyva LLM)
1. Eikite į [aistudio.google.com](https://aistudio.google.com)
2. Prisijunkite su Google paskyra
3. Get API key
4. Įdėkite į `.env`:
   ```
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=your-key-here
   ```

**Kaina**: Nemokama iki 60 requests/minute!

## 🧪 Test without API keys

Jei neturite API raktų, galite testuoti su mock funkcijomis:

1. Modifikuokite `backend/main.py`:
   ```python
   # Import mock functions
   from stt_adapter import transcribe_mock
   from tts_adapter import synthesize_mock

   # In voice_query endpoint, replace:
   user_text = transcribe_mock(audio_bytes)  # Instead of transcribe_audio
   audio_data = synthesize_mock(ai_text)     # Instead of synthesize_speech
   ```

2. LLM vis tiek reikės (OpenAI arba Gemini)

## 📋 Checklist

Prieš pradedant:

- [ ] Python 3.8+ įdiegtas
- [ ] Git įdiegtas (jei clone'inate)
- [ ] Bent vienas API raktas (OpenAI arba Gemini)
- [ ] Naršyklė su mikrofono palaikymu
- [ ] Interneto prisijungimas

## ❓ Problemos?

### Backend nepasileido?
```bash
cd backend
pip install -r ../requirements.txt
python main.py
```

### Frontend neprisijungia?
- Patikrinkite ar backend veikia: [http://localhost:8000](http://localhost:8000)
- Turėtumėte matyti: `{"status":"ok","message":"Voice AI Assistant API is running"}`

### API klaidos?
- Patikrinkite `.env` failą
- Įsitikinkite, kad API raktas prasideda `sk-` (OpenAI)
- Patikrinkite balance: [platform.openai.com/account/usage](https://platform.openai.com/account/usage)

## 🎯 First Steps

Kai viskas veikia:

1. **Testuokite įrašymą**:
   - Click "Start Recording"
   - Pasakykite "Hello, how are you?"
   - Click "Stop Recording"

2. **Testuokite atmintį**:
   - Pasakykite "Remember that my name is John"
   - Paskui paklauskite "What's my name?"

3. **Testuokite web search**:
   - Paklauskite "What's the latest news about AI?"
   - (Reikia SERPAPI_KEY arba naudos mock)

## 📚 Daugiau info

- Pilnas README: [README.md](README.md)
- API dokumentacija: [http://localhost:8000/docs](http://localhost:8000/docs) (kai backend'as veikia)
- Troubleshooting: [README.md#troubleshooting](README.md#troubleshooting)

---

**Smagaus naudojimo!** 🚀
