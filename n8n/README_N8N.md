# 🔄 n8n Integration Guide

Šis dokumentas aprašo kaip integruoti Voice AI Assistant su n8n automation platform.

## 📦 Kas yra n8n?

n8n - tai atviro kodo workflow automation įrankis, kuris leidžia vizualiai sukurti automatizacijas su 400+ integacijomis (panašus į Zapier, bet self-hosted ir galingesnis).

## 🎯 3 Workflow variantai

Sukūriau **3 skirtingus workflow** failus:

### 1. **Full Native n8n** (`voice-ai-assistant-full.json`)
**Naudoja:** Pure n8n nodes, Google Sheets atminčiai

**Workflow:**
```
Webhook → OpenAI Whisper → Check Memory → Google Sheets (save/load)
→ OpenAI GPT → OpenAI TTS → Response
```

**Privalumai:**
- ✅ Vizuali workflow vizualizacija
- ✅ n8n built-in error handling
- ✅ Lengva debugginti
- ✅ 400+ integracijų prieiga

**Minusai:**
- ❌ Reikia sukurti Google Sheets
- ❌ Šiek tiek sudėtingesnis setup

---

### 2. **Hybrid** (`voice-ai-assistant-hybrid.json`)
**Naudoja:** n8n kaip proxy, jūsų FastAPI backend

**Workflow:**
```
Webhook → HTTP Request (FastAPI) → Process → Analytics → Response
```

**Privalumai:**
- ✅ Naudoja esamą FastAPI kodą
- ✅ Lengviausias setup (2 min)
- ✅ Galima pridėti analytics, logging
- ✅ Best of both worlds

**Minusai:**
- ❌ Reikia, kad FastAPI backend'as veiktų

---

### 3. **Gemini Version** (`voice-ai-assistant-gemini.json`)
**Naudoja:** Google Gemini LLM (FREE!)

**Workflow:**
```
Webhook → OpenAI Whisper → Check Memory → Google Sheets
→ Google Gemini → OpenAI TTS → Response
```

**Privalumai:**
- ✅ Nemokamas Gemini LLM
- ✅ Pigiau nei OpenAI GPT
- ✅ Greitas

**Minusai:**
- ❌ Reikia Gemini API key

---

## 🚀 Setup Instructions

### Prieš pradedant:

1. **Įdiegti n8n**:
   ```bash
   # Option 1: Docker (Rekomenduojama)
   docker run -it --rm \
     --name n8n \
     -p 5678:5678 \
     -v ~/.n8n:/home/node/.n8n \
     n8nio/n8n

   # Option 2: NPM
   npm install n8n -g
   n8n start
   ```

2. **Atidaryti n8n**: http://localhost:5678

3. **Sukurti credentials**:
   - OpenAI API: Settings → Credentials → Add → OpenAI
   - Google Sheets: Settings → Credentials → Add → Google Sheets OAuth2

### Variantas 1: Full Native n8n

#### Step 1: Sukurti Google Sheets

1. Eikite į [Google Sheets](https://sheets.google.com)
2. Sukurkite naują spreadsheet: "Voice AI Memories"
3. Sukurkite sheet'ą vardu **"Memories"** su columns:
   - A: **user_id** (default: "default_user")
   - B: **content** (atminties tekstas)
   - C: **timestamp** (data/laikas)

4. Nukopijuokite **Spreadsheet ID** iš URL:
   ```
   https://docs.google.com/spreadsheets/d/[SPREADSHEET_ID]/edit
   ```

#### Step 2: Import workflow į n8n

1. n8n → Workflows → Import from File
2. Pasirinkite: `n8n/voice-ai-assistant-full.json`
3. Workflow importuotas!

#### Step 3: Konfigūruoti

1. **Pridėti environment variable**:
   ```bash
   # .env file arba n8n settings
   GOOGLE_SHEET_ID=your_spreadsheet_id_here
   ```

2. **Kiekviename node su "OpenAI" ar "Google Sheets"**:
   - Click node → Credentials → Select jūsų credentials

3. **Test workflow**:
   - Click "Webhook" node
   - Copy "Test URL"
   - Siųskite POST request su audio file

#### Step 4: Testuoti

```bash
# cURL testas
curl -X POST http://localhost:5678/webhook-test/voice-query \
  -F "audio=@test_audio.webm"
```

---

### Variantas 2: Hybrid (Greičiausias!)

#### Step 1: Paleisti FastAPI backend

```bash
# Jūsų esamas backend
cd backend
python main.py
```

#### Step 2: Import workflow

1. n8n → Import: `n8n/voice-ai-assistant-hybrid.json`
2. Paspauskite "HTTP Request" node
3. Įsitikinkite URL: `http://localhost:8000/api/voice-query`
4. Done! ✅

#### Step 3: Testuoti

```bash
curl -X POST http://localhost:5678/webhook/voice-query-proxy \
  -F "audio=@test_audio.webm"
```

---

### Variantas 3: Gemini

#### Step 1: Gauti Gemini API key

1. Eikite į: https://aistudio.google.com/app/apikey
2. Create API key
3. Copy key

#### Step 2: Pridėti į n8n environment

```bash
GEMINI_API_KEY=your_gemini_key_here
GOOGLE_SHEET_ID=your_spreadsheet_id_here
```

#### Step 3: Import ir testuoti

Same kaip Variantas 1, tik naudoja Gemini.

---

## 🔧 n8n Workflow Details

### Node Types Used:

| Node | Funkcija | Config |
|------|----------|--------|
| **Webhook** | Priima HTTP requests | POST method, path |
| **OpenAI** | STT, TTS, LLM | API key, model selection |
| **Google Sheets** | Memories storage | OAuth2, Sheet ID, range |
| **Code** | Custom JavaScript | Memory detection, formatting |
| **IF** | Conditional logic | Memory trigger check |
| **HTTP Request** | External API calls | FastAPI, Gemini API |
| **Respond to Webhook** | Return response | JSON format |

### JavaScript Code Nodes:

**Check Memory Command:**
```javascript
const userText = $input.item.json.text;
const triggers = ['remember that', 'atsimink kad'];
let shouldRemember = false;
let memoryContent = '';

for (const trigger of triggers) {
  if (userText.toLowerCase().includes(trigger)) {
    shouldRemember = true;
    const index = userText.toLowerCase().indexOf(trigger);
    memoryContent = userText.substring(index + trigger.length).trim();
    break;
  }
}

return {
  json: {
    userText, shouldRemember, memoryContent,
    timestamp: new Date().toISOString()
  }
};
```

---

## 🎨 Frontend Integration

Pakeiskite frontend `app.js` API_BASE_URL:

```javascript
// Before
const API_BASE_URL = 'http://localhost:8000';

// After (n8n webhook)
const API_BASE_URL = 'http://localhost:5678/webhook';

// Update endpoint
const response = await fetch(`${API_BASE_URL}/voice-query`, {
  method: 'POST',
  body: formData
});
```

---

## 📊 n8n Features You Get:

### 1. **Workflow Visualizacija**
- Drag & drop nodes
- See data flow
- Real-time debugging

### 2. **Built-in Monitoring**
- Execution history
- Error logs
- Performance metrics

### 3. **Error Handling**
- Retry logic
- Error workflows
- Notifications

### 4. **Integracijos** (400+)
- Slack notifications
- Email alerts
- Database logging
- CRM updates
- Calendar sync

### 5. **Scheduling**
- Cron jobs
- Interval triggers
- Webhook triggers

---

## 🔄 Extended Workflow Ideas

### Add Slack Notifications:
```
... → Format Response → Slack Node (notify user)
                     → Respond to Webhook
```

### Add Analytics:
```
... → Format Response → Google Sheets (log analytics)
                     → Airtable (save conversation)
                     → Respond to Webhook
```

### Add Multi-User:
```
Webhook → Authenticate User → Load User Memories → ...
```

### Add Email Summary:
```
... → Daily Summary (Schedule) → Gmail (send report)
```

---

## 🐛 Troubleshooting

### Workflow nepaleido?

1. **Check credentials**:
   - OpenAI API key valid?
   - Google Sheets OAuth configured?

2. **Check webhook URL**:
   - n8n → Webhook node → Production URL
   - Use correct URL in frontend

3. **Check Google Sheets**:
   - Sheet named "Memories"
   - Columns A, B, C setup
   - Correct spreadsheet ID

### Errors in execution?

1. **Click failed node** → See error message
2. **Check execution data** → What was passed?
3. **Test individual nodes** → Click "Execute Node"

### Audio issues?

- Ensure binary data passed correctly
- Check content-type: multipart/form-data
- Verify audio format: webm, wav, mp3

---

## 💡 Tips & Best Practices

1. **Use environment variables** for API keys (safer)
2. **Enable workflow saving** (version control)
3. **Add error workflows** (handle failures gracefully)
4. **Use execution data** (debug with real data)
5. **Test incrementally** (one node at a time)

---

## 🚀 Production Deployment

### n8n Cloud (Easiest)
- https://n8n.cloud
- $20/month
- No setup needed

### Self-Hosted (Docker)
```bash
docker-compose up -d
```

### Environment Variables
```env
N8N_BASIC_AUTH_ACTIVE=true
N8N_BASIC_AUTH_USER=admin
N8N_BASIC_AUTH_PASSWORD=your_password
WEBHOOK_URL=https://yourdomain.com/
```

---

## 📞 Next Steps

1. ✅ Import viena iš 3 workflow
2. ✅ Configure credentials
3. ✅ Test su cURL
4. ✅ Integrate su frontend
5. ✅ Explore papildomus nodes (Slack, Email, etc.)
6. ✅ Deploy to production

**Klausimų?** Check n8n docs: https://docs.n8n.io

---

**Sukurta su ❤️ Voice AI Assistant + n8n** 🚀
