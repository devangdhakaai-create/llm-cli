# llm_cli/gemini.py — Gemini API calls
# Token efficient: sirf relevant messages bhejo

import os
import httpx
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"


def ask_gemini(
    question: str,
    system: str,
    max_tokens: int = 500,
    messages: list = None,  # conversation history
) -> tuple[str, int]:
    """
    Gemini API call karo.
    Returns: (response_text, tokens_used)
    """
    if not GEMINI_API_KEY:
        return "❌ GEMINI_API_KEY not set in .env file", 0

    # Build contents — history + current question
    contents = []
    if messages:
        for msg in messages[:-1]:  # last message already added below
            contents.append({
                "role": "user" if msg["role"] == "user" else "model",
                "parts": [{"text": msg["content"]}]
            })

    contents.append({"role": "user", "parts": [{"text": question}]})

    payload = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {"maxOutputTokens": max_tokens},
    }

    try:
        res = httpx.post(
            f"{GEMINI_URL}?key={GEMINI_API_KEY}",
            json=payload,
            timeout=30,
        )
        data = res.json()

        # Extract response text
        text = data["candidates"][0]["content"]["parts"][0]["text"]

        # Token usage
        usage = data.get("usageMetadata", {})
        tokens = usage.get("totalTokenCount", 0)

        return text, tokens

    except Exception as e:
        return f"❌ API Error: {e}", 0
