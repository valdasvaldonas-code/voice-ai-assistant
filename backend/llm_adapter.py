"""
LLM Adapter
Handles interactions with Large Language Models
"""
import os
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

# LLM Provider configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic, gemini, ollama

def generate_response(
    user_text: str,
    memories: List[Dict[str, str]],
    conversation_history: List[Dict[str, str]],
    search_context: str = ""
) -> str:
    """
    Generate AI response using LLM

    Args:
        user_text: Current user message
        memories: List of stored memories
        conversation_history: Recent conversation messages
        search_context: Optional web search results

    Returns:
        AI response text
    """
    provider = LLM_PROVIDER.lower()

    if provider == "openai":
        return generate_openai(user_text, memories, conversation_history, search_context)
    elif provider == "anthropic":
        return generate_anthropic(user_text, memories, conversation_history, search_context)
    elif provider == "gemini":
        return generate_gemini(user_text, memories, conversation_history, search_context)
    elif provider == "ollama":
        return generate_ollama(user_text, memories, conversation_history, search_context)
    else:
        raise ValueError(f"Unknown LLM provider: {provider}")

def build_system_prompt(memories: List[Dict[str, str]], search_context: str = "") -> str:
    """
    Build system prompt with memories and context
    """
    system_prompt = """You are a helpful AI assistant with the ability to remember information about the user.

IMPORTANT INSTRUCTIONS:
- You have access to the user's memories (things they've asked you to remember)
- Always respect and reference these memories in your responses when relevant
- Be conversational, helpful, and natural
- If the user asks you to remember something, acknowledge it naturally
"""

    # Add memories if any exist
    if memories:
        system_prompt += "\n\nUSER'S MEMORIES:\n"
        for i, memory in enumerate(memories, 1):
            content = memory.get("content", "")
            timestamp = memory.get("timestamp", "")
            system_prompt += f"{i}. {content} (saved: {timestamp})\n"

    # Add search context if provided
    if search_context:
        system_prompt += f"\n{search_context}\n"

    return system_prompt

def generate_openai(
    user_text: str,
    memories: List[Dict[str, str]],
    conversation_history: List[Dict[str, str]],
    search_context: str
) -> str:
    """
    Generate response using OpenAI API (GPT-4, GPT-3.5)
    """
    try:
        from openai import OpenAI

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")

        client = OpenAI(api_key=api_key)

        # Build system prompt with memories
        system_prompt = build_system_prompt(memories, search_context)

        # Prepare messages
        messages = [
            {"role": "system", "content": system_prompt}
        ]

        # Add conversation history (if any)
        messages.extend(conversation_history)

        # Generate response
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content

    except ImportError:
        logger.error("OpenAI library not installed. Install with: pip install openai")
        raise
    except Exception as e:
        logger.error(f"Error with OpenAI LLM: {e}")
        raise

def generate_anthropic(
    user_text: str,
    memories: List[Dict[str, str]],
    conversation_history: List[Dict[str, str]],
    search_context: str
) -> str:
    """
    Generate response using Anthropic Claude API
    TODO: Implement Anthropic integration
    """
    # from anthropic import Anthropic
    #
    # client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    # system_prompt = build_system_prompt(memories, search_context)
    #
    # response = client.messages.create(
    #     model="claude-3-sonnet-20240229",
    #     max_tokens=1024,
    #     system=system_prompt,
    #     messages=conversation_history
    # )
    # return response.content[0].text

    raise NotImplementedError("Anthropic LLM not implemented yet")

def generate_gemini(
    user_text: str,
    memories: List[Dict[str, str]],
    conversation_history: List[Dict[str, str]],
    search_context: str
) -> str:
    """
    Generate response using Google Gemini API (REST API)
    """
    try:
        import requests

        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY not set")

        # Build system prompt
        system_prompt = build_system_prompt(memories, search_context)

        # Build full prompt (Gemini doesn't have separate system/user messages like OpenAI)
        full_prompt = f"{system_prompt}\n\n"

        # Add conversation history
        for msg in conversation_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            full_prompt += f"{role}: {msg['content']}\n"

        full_prompt += f"\nUser: {user_text}\nAssistant:"

        # Use REST API directly
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash-latest:generateContent?key={api_key}"

        headers = {
            "Content-Type": "application/json"
        }

        data = {
            "contents": [{
                "parts": [{
                    "text": full_prompt
                }]
            }]
        }

        response = requests.post(url, json=data, headers=headers, timeout=30)
        response.raise_for_status()

        result = response.json()

        # Extract text from response
        if "candidates" in result and len(result["candidates"]) > 0:
            candidate = result["candidates"][0]
            if "content" in candidate and "parts" in candidate["content"]:
                parts = candidate["content"]["parts"]
                if len(parts) > 0 and "text" in parts[0]:
                    return parts[0]["text"]

        raise ValueError("Unexpected response format from Gemini API")

        return response.text

    except ImportError:
        logger.error("Google Generative AI library not installed. Install with: pip install google-generativeai")
        raise
    except Exception as e:
        logger.error(f"Error with Gemini LLM: {e}")
        raise

def generate_ollama(
    user_text: str,
    memories: List[Dict[str, str]],
    conversation_history: List[Dict[str, str]],
    search_context: str
) -> str:
    """
    Generate response using local Ollama
    TODO: Implement Ollama integration
    """
    # import requests
    #
    # system_prompt = build_system_prompt(memories, search_context)
    #
    # response = requests.post(
    #     "http://localhost:11434/api/chat",
    #     json={
    #         "model": "llama2",
    #         "messages": [
    #             {"role": "system", "content": system_prompt},
    #             *conversation_history
    #         ]
    #     }
    # )
    # return response.json()["message"]["content"]

    raise NotImplementedError("Ollama LLM not implemented yet")
