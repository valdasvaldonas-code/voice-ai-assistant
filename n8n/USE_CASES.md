# 🎯 n8n Use Cases & Examples

Realūs scenarijai kaip išplėsti Voice AI sistemą su n8n.

## 📋 Table of Contents

1. [Slack Integration](#1-slack-integration)
2. [Email Summaries](#2-email-summaries)
3. [CRM Integration](#3-crm-integration)
4. [Multi-User Support](#4-multi-user-support)
5. [Analytics Dashboard](#5-analytics-dashboard)
6. [Meeting Assistant](#6-meeting-assistant)
7. [Smart Home Control](#7-smart-home-control)
8. [Customer Support](#8-customer-support)

---

## 1. 💬 Slack Integration

**Use Case:** Pranešimai į Slack po kiekvienos voice užklausos

### Workflow:
```
Voice Query → Process → Slack Message → Response
```

### n8n Setup:

**Add Slack node after "Format Response":**

```javascript
// Slack Node Configuration
{
  "channel": "#voice-ai-logs",
  "text": `New voice query processed:

👤 User: {{ $json.user_text }}
🤖 AI: {{ $json.ai_text }}
⏰ Time: {{ $now }}
  `
}
```

**Benefits:**
- ✅ Team visibility
- ✅ Real-time monitoring
- ✅ Quick issue detection

---

## 2. 📧 Email Summaries

**Use Case:** Dieninė pokalbių santrauka į email

### Workflow:
```
Schedule (Daily 18:00) → Fetch Conversations → Format → Gmail
```

### n8n Setup:

**1. Schedule Trigger:**
- Cron: `0 18 * * *` (6 PM daily)

**2. Code Node - Fetch Today's Data:**
```javascript
const today = new Date().toISOString().split('T')[0];
const conversations = [/* fetch from DB/Sheets */];

const summary = conversations.map(c =>
  `- ${c.time}: "${c.user_text}" → "${c.ai_text}"`
).join('\n');

return {
  json: {
    subject: `Voice AI Summary - ${today}`,
    body: `Today's conversations:\n\n${summary}`
  }
};
```

**3. Gmail Node:**
- To: your@email.com
- Subject: `{{ $json.subject }}`
- Body: `{{ $json.body }}`

---

## 3. 🏢 CRM Integration

**Use Case:** Automatiškai kurti CRM records klientų užklausoms

### Workflow:
```
Voice Query → Extract Intent → Create Lead (Salesforce/HubSpot)
```

### n8n Setup:

**Code Node - Extract Intent:**
```javascript
const userText = $json.user_text;
const aiText = $json.ai_text;

// Simple intent detection
let intent = 'general';
if (userText.includes('buy') || userText.includes('purchase')) {
  intent = 'sales';
} else if (userText.includes('problem') || userText.includes('issue')) {
  intent = 'support';
}

return {
  json: {
    lead_source: 'Voice AI',
    intent: intent,
    description: userText,
    response: aiText,
    status: 'new'
  }
};
```

**HubSpot/Salesforce Node:**
- Action: Create Contact/Lead
- Map fields from above

**Benefits:**
- ✅ Automatic lead capture
- ✅ Better customer tracking
- ✅ Sales team efficiency

---

## 4. 👥 Multi-User Support

**Use Case:** Skirtingi vartotojai, skirtingos atmintys

### Workflow:
```
Webhook (with user_id) → Load User Memories → Process → Save
```

### n8n Setup:

**1. Webhook expects:**
```json
{
  "audio": "<binary>",
  "user_id": "john@example.com"
}
```

**2. Google Sheets Structure:**
```
Sheet: Memories
Columns: user_id | content | timestamp
```

**3. Modified "Load Memories" query:**
```javascript
// Instead of loading all, filter by user_id
const userId = $('Webhook').item.json.user_id || 'default';

// Google Sheets: Add filter
// Range: Memories!A:C
// Additional filter: WHERE A = userId
```

**Benefits:**
- ✅ Personalized experience
- ✅ Privacy (separate memories)
- ✅ Multi-tenant ready

---

## 5. 📊 Analytics Dashboard

**Use Case:** Real-time dashboard su statistikomis

### Workflow:
```
Voice Query → Log to Airtable → Update Dashboard
```

### Data Structure (Airtable/Google Sheets):

| timestamp | user_text | ai_text | duration | tokens_used | cost |
|-----------|-----------|---------|----------|-------------|------|
| 2025-01-15 14:30 | "Hello" | "Hi there!" | 3.2s | 150 | $0.002 |

### n8n Setup:

**Code Node - Calculate Metrics:**
```javascript
const startTime = $('Webhook').item.json.timestamp;
const endTime = Date.now();
const duration = (endTime - startTime) / 1000;

// Estimate tokens (rough: 1 token ≈ 4 chars)
const userTokens = $json.user_text.length / 4;
const aiTokens = $json.ai_text.length / 4;
const totalTokens = userTokens + aiTokens;

// Estimate cost (GPT-4o-mini: $0.15/1M input, $0.60/1M output)
const cost = (userTokens * 0.15 + aiTokens * 0.60) / 1000000;

return {
  json: {
    timestamp: new Date().toISOString(),
    user_text: $json.user_text,
    ai_text: $json.ai_text,
    duration: duration,
    tokens_used: Math.round(totalTokens),
    estimated_cost: cost.toFixed(6)
  }
};
```

**Airtable/Sheets Node:**
- Append row with above data

**Create Dashboard:**
- Airtable Interface
- Google Data Studio
- Grafana + PostgreSQL

**Metrics to Track:**
- Total conversations
- Avg response time
- Cost per day/week/month
- Most common queries
- Error rate

---

## 6. 🗓️ Meeting Assistant

**Use Case:** Voice notes → Calendar events + Tasks

### Workflow:
```
Voice Query → Extract Actions → Create Calendar Event + Todoist Task
```

### n8n Setup:

**Code Node - Extract Actions:**
```javascript
const userText = $json.user_text;

// Simple parsing (in production, use LLM)
let createEvent = false;
let createTask = false;
let eventDetails = {};
let taskDetails = {};

if (userText.includes('schedule') || userText.includes('meeting')) {
  createEvent = true;
  // Extract: "schedule meeting tomorrow at 3pm with John"
  eventDetails = {
    summary: 'Meeting with John',
    start: '2025-01-16T15:00:00',
    end: '2025-01-16T16:00:00'
  };
}

if (userText.includes('remind') || userText.includes('task')) {
  createTask = true;
  // Extract: "remind me to call Sarah"
  taskDetails = {
    content: 'Call Sarah',
    due_date: '2025-01-16'
  };
}

return {
  json: {
    createEvent,
    createTask,
    eventDetails,
    taskDetails
  }
};
```

**IF Node:** Check if event/task should be created

**Google Calendar Node:**
- Action: Create Event
- Use `eventDetails`

**Todoist Node:**
- Action: Create Task
- Use `taskDetails`

**AI Response:**
```
"I've scheduled a meeting with John for tomorrow at 3pm
and created a reminder to call Sarah."
```

---

## 7. 🏠 Smart Home Control

**Use Case:** Voice komandos → Smart home devices

### Workflow:
```
Voice Query → Detect Intent → Home Assistant/IFTTT → Confirm
```

### n8n Setup:

**Code Node - Detect Home Commands:**
```javascript
const userText = $json.user_text.toLowerCase();
let action = null;

const commands = {
  'turn on lights': { device: 'lights', action: 'on' },
  'turn off lights': { device: 'lights', action: 'off' },
  'set temperature': { device: 'thermostat', action: 'set' },
  'lock door': { device: 'lock', action: 'lock' },
};

for (const [phrase, cmd] of Object.entries(commands)) {
  if (userText.includes(phrase)) {
    action = cmd;
    break;
  }
}

return { json: { action } };
```

**Home Assistant Node:**
```javascript
// Call Home Assistant API
{
  "url": "http://homeassistant.local:8123/api/services/light/turn_on",
  "method": "POST",
  "headers": {
    "Authorization": "Bearer YOUR_TOKEN"
  },
  "body": {
    "entity_id": "light.living_room"
  }
}
```

**Webhook Response:**
```
"Turning on the living room lights now."
```

**Supported Integrations:**
- Home Assistant
- IFTTT
- SmartThings
- Philips Hue
- Alexa Routines

---

## 8. 🎧 Customer Support

**Use Case:** Voice support → Ticket creation + Knowledge base

### Workflow:
```
Voice Query → Search KB → Create Ticket (if needed) → Response
```

### n8n Setup:

**1. Search Knowledge Base:**

**HTTP Request Node:**
```javascript
// Search your KB (Notion, Confluence, etc.)
{
  "url": "https://api.notion.com/v1/search",
  "method": "POST",
  "body": {
    "query": $json.user_text
  }
}
```

**2. Code Node - Decide if ticket needed:**
```javascript
const kbResults = $input.item.json.results;
const hasAnswer = kbResults.length > 0;

return {
  json: {
    create_ticket: !hasAnswer,
    kb_answer: hasAnswer ? kbResults[0].content : null
  }
};
```

**3. IF Node:** Check `create_ticket`

**4a. Zendesk/Jira Node (if yes):**
- Create ticket with user query
- Priority: Based on keywords
- Assign: Support team

**4b. Use KB Answer (if no):**
- Return answer from knowledge base
- AI can elaborate

**5. Response:**
```
// If found in KB:
"Based on our knowledge base: [answer]. Does this help?"

// If ticket created:
"I've created a support ticket (#12345) for you.
Our team will respond within 24 hours."
```

---

## 🚀 Advanced Patterns

### Pattern 1: Workflow Chaining

```
Main Workflow → Trigger Sub-Workflow → Return
```

**Use Case:** Complex tasks (e.g., multi-step booking)

### Pattern 2: Error Handling

```
Try: Main Logic
Catch: Log Error → Notify Admin → Fallback Response
```

### Pattern 3: A/B Testing

```
Random Split → Variant A → Track
            → Variant B → Track
→ Compare Results
```

### Pattern 4: Rate Limiting

```
Check: Requests per user < limit?
  Yes: Process
  No: Return "Too many requests"
```

---

## 📊 ROI Examples

### Before n8n:
- Manual CRM entry: 5 min/conversation
- Email summaries: 30 min/day
- Analytics: 2 hours/week

### After n8n:
- ✅ Automatic CRM sync
- ✅ Auto-generated summaries
- ✅ Real-time dashboard

**Time saved:** ~15 hours/week per team member

---

## 🎯 Your Turn!

**Pick one use case and try it:**

1. Start with **Slack Integration** (easiest)
2. Add **Analytics** (useful)
3. Explore **CRM** (business value)
4. Build **Custom** workflows

**n8n makes it easy** - just drag & drop! 🚀

---

**Need help?** Check out:
- [n8n Templates](https://n8n.io/workflows/)
- [Community Forum](https://community.n8n.io/)
- [YouTube Tutorials](https://youtube.com/@n8n-io)
