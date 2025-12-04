# 🏗️ Architecture Documentation

Sistemos architektūros aprašymas ir komponentų sąveika.

## 📊 System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                          Frontend (Web UI)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Record   │  │ Display  │  │ Audio    │  │ Memories │       │
│  │ Button   │  │ Messages │  │ Player   │  │ View     │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└───────────────────────────┬─────────────────────────────────────┘
                            │ HTTP/REST API
┌───────────────────────────┴─────────────────────────────────────┐
│                      Backend (FastAPI)                          │
│  ┌──────────────────────────────────────────────────────┐      │
│  │              Main API (main.py)                      │      │
│  │  • POST /api/voice-query                             │      │
│  │  • GET  /api/memories                                │      │
│  │  • POST /api/memories/forget                         │      │
│  │  • DELETE /api/conversation/clear                    │      │
│  └────────┬──────────┬──────────┬──────────┬────────────┘      │
│           │          │          │          │                    │
│  ┌────────▼─┐  ┌────▼────┐  ┌──▼─────┐  ┌▼────────┐          │
│  │   STT    │  │   TTS   │  │  LLM   │  │ Memory  │          │
│  │ Adapter  │  │ Adapter │  │ Adapter│  │ Manager │          │
│  └────────┬─┘  └────┬────┘  └──┬─────┘  └┬────────┘          │
│           │         │          │         │                     │
└───────────┼─────────┼──────────┼─────────┼─────────────────────┘
            │         │          │         │
┌───────────▼─────────▼──────────▼─────────▼─────────────────────┐
│                    External Services                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │ OpenAI   │  │ Google   │  │ SerpAPI  │  │  Local   │      │
│  │ Whisper/ │  │ Gemini   │  │ Search   │  │  JSON    │      │
│  │   TTS    │  │   API    │  │   API    │  │  Storage │      │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

## 🔄 Request Flow

### Voice Query Processing

```
1. User clicks "Record" → Captures audio from microphone
                          ↓
2. User clicks "Stop"   → Creates audio blob (WebM format)
                          ↓
3. Frontend sends POST  → /api/voice-query (FormData with audio)
                          ↓
4. Backend receives     → STT Adapter: audio → text
                          ↓
5. Check for memory     → Extract "remember that..." content
   command                ↓ (if found)
                          Memory Manager: save_memory()
                          ↓
6. Load memories        → Memory Manager: load_memories()
                          ↓
7. Check if search      → Web Search: search_web()
   needed                 ↓ (if needed)
                          ↓
8. Build context        → System prompt + memories + search results
                          ↓
9. Generate response    → LLM Adapter: generate_response()
                          ↓
10. Synthesize speech   → TTS Adapter: synthesize_speech()
                          ↓
11. Save audio file     → static/response_<uuid>.mp3
                          ↓
12. Return JSON         → {user_text, ai_text, audio_url}
                          ↓
13. Frontend displays   → Show messages + Play audio
```

## 📦 Component Details

### 1. Frontend Layer

**Files**: `frontend/index.html`, `frontend/app.js`, `frontend/styles.css`

**Responsibilities**:
- User interface rendering
- Microphone access and audio recording
- API communication
- Real-time UI updates
- Audio playback

**Key Functions**:
```javascript
startRecording()      // Capture audio from microphone
stopRecording()       // Stop capture, create blob
processVoiceQuery()   // Send audio to backend
displayConversation() // Show messages and audio player
loadMemories()        // Fetch and display memories
```

### 2. API Layer

**File**: `backend/main.py`

**Responsibilities**:
- HTTP request handling
- Request validation
- Response formatting
- Error handling
- CORS management
- Static file serving

**Endpoints**:

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| POST | `/api/voice-query` | Main voice processing |
| GET | `/api/memories` | Get all memories |
| POST | `/api/memories/forget` | Remove memory |
| DELETE | `/api/conversation/clear` | Clear history |
| GET | `/static/<filename>` | Serve audio files |

### 3. STT Adapter

**File**: `backend/stt_adapter.py`

**Responsibilities**:
- Audio transcription
- Multiple provider support
- Error handling
- Format conversion

**Supported Providers**:
- OpenAI Whisper (default)
- Google Cloud Speech-to-Text
- Azure Speech Service
- Local Whisper model

**Interface**:
```python
transcribe_audio(audio_bytes: bytes) -> str
```

### 4. TTS Adapter

**File**: `backend/tts_adapter.py`

**Responsibilities**:
- Text-to-speech synthesis
- Multiple provider support
- Audio format standardization (MP3)

**Supported Providers**:
- OpenAI TTS (default)
- Google Cloud Text-to-Speech
- Azure Speech Service
- ElevenLabs

**Interface**:
```python
synthesize_speech(text: str) -> bytes
```

### 5. LLM Adapter

**File**: `backend/llm_adapter.py`

**Responsibilities**:
- Natural language understanding
- Response generation
- Context management
- Memory integration
- Search results integration

**Supported Providers**:
- OpenAI GPT (default)
- Google Gemini
- Anthropic Claude
- Ollama (local)

**Interface**:
```python
generate_response(
    user_text: str,
    memories: List[Dict],
    conversation_history: List[Dict],
    search_context: str
) -> str
```

**Prompt Structure**:
```
System Prompt:
- Base instructions
- User's memories (if any)
- Web search results (if any)

Conversation History:
- Previous messages (up to 5 exchanges)

Current Message:
- User's current question/statement
```

### 6. Memory Manager

**File**: `backend/memory_manager.py`

**Responsibilities**:
- Memory persistence
- CRUD operations
- Text similarity matching
- Timestamp management

**Storage**:
- MVP: JSON file (`memories.json`)
- Future: Google Sheets, PostgreSQL, MongoDB

**Data Structure**:
```json
{
  "user_id": [
    {
      "content": "My favorite color is blue",
      "timestamp": "2025-01-15T10:30:00",
      "active": true
    }
  ]
}
```

**Interface**:
```python
save_memory(user_id: str, content: str) -> bool
load_memories(user_id: str) -> List[Dict]
forget_memory(user_id: str, text: str) -> bool
```

### 7. Web Search

**File**: `backend/web_search.py`

**Responsibilities**:
- Web search execution
- Result formatting
- Multiple provider support

**Supported Providers**:
- SerpAPI (Google Search)
- Google Custom Search
- Bing Search API
- Brave Search API

**Interface**:
```python
search_web(query: str) -> str
```

## 🔐 Configuration Management

**File**: `.env`

**Environment Variables**:
```env
# Provider Selection
STT_PROVIDER=openai
TTS_PROVIDER=openai
LLM_PROVIDER=openai
SEARCH_PROVIDER=serpapi

# API Keys
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=...
SERPAPI_KEY=...
```

**Loading**: Python `os.getenv()` for backend

## 📁 Data Flow

### Memory Workflow

```
User says: "Remember that my birthday is January 15"
                    ↓
1. Detect trigger: "remember that"
                    ↓
2. Extract content: "my birthday is January 15"
                    ↓
3. Save to storage: MemoryManager.save_memory()
                    ↓
4. memories.json:
   {
     "default_user": [
       {
         "content": "my birthday is January 15",
         "timestamp": "2025-01-15T14:30:00",
         "active": true
       }
     ]
   }
                    ↓
5. Next request: Load and inject into LLM context
```

### Conversation Context

```
Conversation History (In-Memory):
[
  {"role": "user", "content": "Hello"},
  {"role": "assistant", "content": "Hi there!"},
  {"role": "user", "content": "Remember my name is John"},
  {"role": "assistant", "content": "Got it!"},
  {"role": "user", "content": "What's my name?"}
]
                    ↓
LLM receives: System Prompt + Memories + History
                    ↓
AI: "Your name is John" (from memory)
```

## 🚀 Scalability Considerations

### Current (MVP)
- Single user ("default_user")
- In-memory conversation history
- Local JSON storage
- Synchronous processing

### Future Improvements

**Multi-User Support**:
```python
# Add user authentication
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

def get_current_user(token: str = Depends(HTTPBearer())):
    # Validate JWT token
    return user_id
```

**Database Migration**:
```python
# Replace JSON with PostgreSQL
from sqlalchemy import create_engine

class DatabaseMemoryManager(MemoryManager):
    def save_memory(self, user_id, content):
        # INSERT INTO memories ...
```

**Async Processing**:
```python
# Make STT/TTS/LLM async
async def transcribe_audio(audio_bytes):
    async with aiohttp.ClientSession() as session:
        # Async API calls
```

**Caching**:
```python
# Add Redis for conversation history
import redis
cache = redis.Redis(host='localhost', port=6379)
```

## 🧪 Testing Strategy

### Unit Tests
```python
# test_memory_manager.py
def test_save_memory():
    manager = MemoryManager("test_memories.json")
    result = manager.save_memory("test_user", "test content")
    assert result == True
```

### Integration Tests
```python
# test_api.py
def test_voice_query_endpoint():
    with open("test_audio.webm", "rb") as f:
        response = client.post("/api/voice-query", files={"audio": f})
    assert response.status_code == 200
```

### End-to-End Tests
```javascript
// test_frontend.js (Cypress/Playwright)
describe('Voice Recording', () => {
  it('should record and process audio', () => {
    cy.visit('http://localhost:3000')
    cy.get('#recordBtn').click()
    // Simulate audio input
    cy.get('#recordBtn').click()
    cy.get('.ai-message').should('be.visible')
  })
})
```

## 📊 Performance Metrics

**Typical Request Timeline**:
```
Audio Recording:        ~5 seconds (user dependent)
STT (Whisper):         ~2-5 seconds
Memory Operations:     <100ms
Web Search:            ~1-3 seconds (if needed)
LLM Generation:        ~2-5 seconds
TTS Synthesis:         ~1-3 seconds
Total Processing:      ~6-16 seconds
```

**Optimization Opportunities**:
1. Parallel STT + Memory loading
2. Streaming LLM responses
3. Pre-generate common TTS phrases
4. Cache web search results
5. WebSocket for real-time updates

## 🔄 State Management

**Frontend State**:
- `isRecording`: Boolean
- `audioChunks`: Array
- `mediaRecorder`: MediaRecorder instance

**Backend State**:
- `conversation_history`: List (in-memory)
- `memories.json`: Persistent storage

**Future**: Consider Redux/Zustand for frontend, Redis for backend

---

**Last Updated**: 2025-01-15
