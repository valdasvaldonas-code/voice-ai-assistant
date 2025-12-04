# ⚡ n8n Quick Start - 5 Minutes Setup

Greičiausias būdas paleisti Voice AI su n8n.

## 🎯 Pasirinkite variantą:

### ✅ Variantas 1: Hybrid (GREIČIAUSIAS - 2 min)

**Naudoja jūsų esamą FastAPI backend + n8n proxy**

```bash
# 1. Įdiekite n8n (jei neturite)
npm install n8n -g

# 2. Paleiskite n8n
n8n start &

# 3. Paleiskite FastAPI backend
cd backend && python main.py &

# 4. Atverkite n8n
# Browser: http://localhost:5678
```

**Import workflow:**
1. n8n UI → Workflows → Import from File
2. Pasirinkite: `n8n/voice-ai-assistant-hybrid.json`
3. Click "Save" → "Activate"
4. Done! ✅

**Webhook URL:** `http://localhost:5678/webhook/voice-query-proxy`

---

### ✅ Variantas 2: Full n8n (Vizualus - 10 min)

**Viskas n8n, atminčiai Google Sheets**

#### Step 1: Sukurti Google Sheet
1. Eikite: https://sheets.google.com
2. Create new: "Voice AI Memories"
3. Add sheet: "Memories"
4. Add headers (row 1):
   - A1: `user_id`
   - B1: `content`
   - C1: `timestamp`
5. Copy Spreadsheet ID iš URL

#### Step 2: n8n Setup
```bash
# Paleisti n8n
n8n start

# Browser: http://localhost:5678
```

#### Step 3: Configure Credentials

**OpenAI:**
1. Settings → Credentials → Add Credential
2. Select: "OpenAI API"
3. Enter API Key: `sk-proj-...`
4. Save

**Google Sheets:**
1. Settings → Credentials → Add Credential
2. Select: "Google Sheets OAuth2 API"
3. Follow OAuth flow
4. Save

#### Step 4: Import & Configure

1. Import: `n8n/voice-ai-assistant-full.json`
2. Settings → Environment Variables:
   ```
   GOOGLE_SHEET_ID=your_spreadsheet_id_here
   ```
3. Kiekviename node (su raktuku) → Select credential
4. Activate workflow ✅

---

### ✅ Variantas 3: Gemini (NEMOKAMA - 10 min)

**Google Gemini LLM (FREE tier!)**

Same kaip Variantas 2, bet:

1. Import: `n8n/voice-ai-assistant-gemini.json`
2. Environment variables:
   ```
   GEMINI_API_KEY=your_gemini_key_here
   GOOGLE_SHEET_ID=your_spreadsheet_id_here
   ```
3. Done! ✅

**Gemini API key:** https://aistudio.google.com/app/apikey

---

## 🧪 Testuoti n8n Workflow

### Method 1: n8n Test Mode

1. Click "Webhook" node
2. Click "Listen for Test Event"
3. Send request:

```bash
curl -X POST http://localhost:5678/webhook-test/voice-query \
  -F "audio=@test_audio.webm"
```

### Method 2: Production Mode

1. Activate workflow
2. Copy Production URL
3. Update frontend `app.js`:

```javascript
const API_BASE_URL = 'http://localhost:5678/webhook';
```

---

## 🔗 Frontend Integration

**Pakeisti tik 1 eilutę** `frontend/app.js`:

```javascript
// Before
const API_BASE_URL = 'http://localhost:8000';

// After (Hybrid)
const API_BASE_URL = 'http://localhost:5678/webhook';

// Endpoint paths:
// - Hybrid: /voice-query-proxy
// - Full: /voice-query
// - Gemini: /voice-query-gemini
```

---

## 📊 n8n UI Overview

```
┌─────────────────────────────────────────┐
│  n8n - Voice AI Assistant Workflow      │
├─────────────────────────────────────────┤
│                                         │
│  [Webhook] → [Whisper STT] → [Check]   │
│                                 ↓       │
│                            [IF Remember?]
│                             ↙     ↘     │
│                        [Save]  [Load]   │
│                             ↘     ↙     │
│                            [Merge]      │
│                                ↓        │
│                            [LLM]        │
│                                ↓        │
│                            [TTS]        │
│                                ↓        │
│                          [Response]     │
│                                         │
└─────────────────────────────────────────┘
```

**Click any node** → See input/output data!

---

## 🎯 Quick Commands

```bash
# Start n8n
n8n start

# Start with custom port
n8n start --tunnel

# Docker
docker run -it --rm --name n8n -p 5678:5678 n8nio/n8n

# With environment file
n8n start --env-file .env
```

---

## ✅ Checklist

- [ ] n8n įdiegtas ir veikia (port 5678)
- [ ] Workflow importuotas
- [ ] Credentials sukonfigūruoti
- [ ] Google Sheets sukurtas (jei naudojate)
- [ ] Environment variables nustatyti
- [ ] Workflow activated
- [ ] Test request sėkmingas
- [ ] Frontend atnaujintas (API_BASE_URL)

---

## 🔥 Pro Tips

1. **Use "Execute Workflow" button** → Test whole workflow
2. **Click nodes** → See what data passes through
3. **Add "Set" node** → Debug data transformations
4. **Use expressions** → Dynamic values: `{{ $json.field }}`
5. **Enable "Save Executions"** → See history

---

## 🚀 Next Steps

Once working:

1. **Add notifications** → Slack node after response
2. **Add analytics** → Google Sheets for logging
3. **Add scheduling** → Daily summary emails
4. **Explore integrations** → 400+ available!

---

## 🐛 Troubleshooting

**Workflow doesn't trigger?**
- Check webhook URL (test vs production)
- Ensure workflow is activated (green toggle)

**Credential errors?**
- Re-authenticate Google Sheets
- Check OpenAI API key validity

**Google Sheets not saving?**
- Verify spreadsheet ID
- Check sheet name: "Memories"
- Ensure columns A, B, C exist

**Need help?**
- n8n Docs: https://docs.n8n.io
- Community: https://community.n8n.io

---

## 💡 Why n8n?

✅ **Visual** - See your automation flow
✅ **Self-hosted** - Own your data
✅ **400+ integrations** - Connect anything
✅ **Free & Open Source** - No vendor lock-in
✅ **Easy debugging** - Click nodes to inspect
✅ **Scalable** - From hobby to enterprise

---

**Ready to automate!** 🎉

Import workflow → Configure → Test → Done! ✅
