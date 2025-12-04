"""
FastAPI Backend for Voice AI Assistant
"""
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from pydantic import BaseModel
from typing import List, Optional
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from memory_manager import MemoryManager
from stt_adapter import transcribe_audio
from tts_adapter import synthesize_speech
from llm_adapter import generate_response
from web_search import search_web

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create static directory if it doesn't exist
STATIC_DIR = os.path.join(os.path.dirname(__file__), "..", "static")
os.makedirs(STATIC_DIR, exist_ok=True)

# Initialize FastAPI app
app = FastAPI(title="Voice AI Assistant API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory for audio files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Initialize memory manager
memory_manager = MemoryManager()

# Pydantic models
class VoiceQueryResponse(BaseModel):
    user_text: str
    ai_text: str
    audio_url: str

class ForgetRequest(BaseModel):
    text: str

class MemoryItem(BaseModel):
    content: str
    timestamp: str

# Conversation history (in-memory for MVP, could be moved to DB)
conversation_history = []

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "Voice AI Assistant API is running"}

@app.post("/api/voice-query", response_model=VoiceQueryResponse)
async def voice_query(audio: UploadFile = File(...)):
    """
    Main endpoint for voice queries:
    1. Transcribe audio to text (STT)
    2. Check for memory commands ("remember that", "atsimink kad")
    3. Load existing memories
    4. Optionally perform web search if needed
    5. Generate AI response (LLM)
    6. Synthesize speech (TTS)
    7. Return results
    """
    try:
        # Step 1: Transcribe audio to text
        logger.info("Transcribing audio...")
        audio_bytes = await audio.read()
        user_text = transcribe_audio(audio_bytes)
        logger.info(f"Transcribed text: {user_text}")

        if not user_text:
            raise HTTPException(status_code=400, detail="Could not transcribe audio")

        # Step 2: Check for memory command
        memory_triggers = ["remember that", "atsimink kad", "remember this", "atsimink"]
        should_remember = any(trigger in user_text.lower() for trigger in memory_triggers)

        if should_remember:
            # Extract memory content (simple approach for MVP)
            memory_content = extract_memory_content(user_text)
            memory_manager.save_memory("default_user", memory_content)
            logger.info(f"Saved memory: {memory_content}")

        # Step 3: Load all memories for context
        memories = memory_manager.load_memories("default_user")
        logger.info(f"Loaded {len(memories)} memories")

        # Step 4: Check if web search is needed (simple heuristic)
        web_search_triggers = ["latest", "current", "news", "what's new", "today", "2025", "2024"]
        needs_search = any(trigger in user_text.lower() for trigger in web_search_triggers)

        search_context = ""
        if needs_search:
            logger.info("Performing web search...")
            search_results = search_web(user_text)
            search_context = f"\n\nWeb Search Results:\n{search_results}"

        # Step 5: Add to conversation history (keep last 5 messages)
        conversation_history.append({"role": "user", "content": user_text})
        if len(conversation_history) > 10:  # 5 pairs of user/assistant messages
            conversation_history.pop(0)
            conversation_history.pop(0)

        # Step 6: Generate AI response
        logger.info("Generating AI response...")
        ai_text = generate_response(
            user_text=user_text,
            memories=memories,
            conversation_history=conversation_history[-10:],  # Last 5 exchanges
            search_context=search_context
        )
        logger.info(f"AI response: {ai_text}")

        # Add AI response to conversation history
        conversation_history.append({"role": "assistant", "content": ai_text})

        # Step 7: Synthesize speech
        logger.info("Synthesizing speech...")
        audio_data = synthesize_speech(ai_text)

        # Save audio file
        import uuid
        audio_filename = f"response_{uuid.uuid4()}.mp3"
        audio_path = os.path.join(STATIC_DIR, audio_filename)
        with open(audio_path, "wb") as f:
            f.write(audio_data)

        # Step 8: Return response
        return VoiceQueryResponse(
            user_text=user_text,
            ai_text=ai_text,
            audio_url=f"/static/{audio_filename}"
        )

    except Exception as e:
        logger.error(f"Error processing voice query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")

@app.get("/api/memories", response_model=List[MemoryItem])
async def get_memories():
    """Get all stored memories"""
    try:
        memories = memory_manager.load_memories("default_user")
        return [
            MemoryItem(content=mem["content"], timestamp=mem["timestamp"])
            for mem in memories
        ]
    except Exception as e:
        logger.error(f"Error loading memories: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/memories/forget")
async def forget_memory(request: ForgetRequest):
    """
    Remove a memory based on text similarity
    """
    try:
        result = memory_manager.forget_memory("default_user", request.text)
        if result:
            return {"status": "success", "message": "Memory forgotten"}
        else:
            return {"status": "not_found", "message": "No matching memory found"}
    except Exception as e:
        logger.error(f"Error forgetting memory: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/conversation/clear")
async def clear_conversation():
    """Clear conversation history"""
    global conversation_history
    conversation_history = []
    return {"status": "success", "message": "Conversation history cleared"}

def extract_memory_content(text: str) -> str:
    """
    Extract the actual content to remember from a memory command
    For MVP, simple string manipulation
    """
    text_lower = text.lower()

    # Find the trigger phrase and extract what comes after
    triggers = ["remember that", "atsimink kad", "remember this", "atsimink"]

    for trigger in triggers:
        if trigger in text_lower:
            # Find position and extract everything after
            pos = text_lower.find(trigger)
            content = text[pos + len(trigger):].strip()
            # Remove common punctuation at the start
            content = content.lstrip(",:;-")
            return content.strip()

    # Fallback: return the whole text
    return text

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
