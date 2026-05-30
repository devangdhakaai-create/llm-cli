# llm_cli/grok.py — Groq / Grok / Gemini API calls
# Token efficient: sirf relevant messages bhejo

import os  # read environment variables
import httpx  # HTTP client for API requests
from dotenv import load_dotenv  # load variables from .env file

load_dotenv()  # automatically load .env into os.environ
API_KEY = (
    os.getenv("GROQ_API_KEY")   or os.getenv("GROK_API_KEY")
    or os.getenv("GEMINI_API_KEY")
)  # support multiple key names for different providers

API_PROVIDER = os.getenv("API_PROVIDER")
if not API_PROVIDER:
    if os.getenv("GROQ_API_KEY"):
        API_PROVIDER = "groq"
    elif os.getenv("GROK_API_KEY") or os.getenv("GEMINI_API_KEY"):
        API_PROVIDER = "xai"
    else:
        API_PROVIDER = "groq"
else:
    API_PROVIDER = API_PROVIDER.strip().lower()
# auto-detect provider from whichever key is present when API_PROVIDER is missing

API_URL = os.getenv("API_URL") or (
    "https://api.groq.com/openai/v1/chat/completions"
    if API_PROVIDER == "groq"
    else "https://api.x.ai/v1/chat/completions"
)  # use custom API_URL if provided, otherwise default per provider
MODEL_NAME = os.getenv("MODEL_NAME") or (
    "llama-3.3-70b-versatile" if API_PROVIDER == "groq" else "grok-3-mini"
)  # default model name based on provider

GROQ_FALLBACK_MODELS = [
    "llama-3.3-70b-versatile",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "llama-3.1-8b-instant",
    "groq/compound-mini",
]


def ask_gemini(  # naam same rakha — main.py change na ho
    question: str,
    system: str,
    max_tokens: int = 500,
    messages: list = None,
) -> tuple[str, int]:

    if not API_KEY:
        return "❌ API key not set in .env file. Use GROQ_API_KEY, GROK_API_KEY, or GEMINI_API_KEY.", 0
    # fail fast if no API key is configured

    msgs = [{"role": "system", "content": system}]
    if messages:
        msgs.extend(messages)  # session mode: include previous messages
    else:
        msgs.append({"role": "user", "content": question})  # one-shot mode

    models_to_try = [MODEL_NAME]
    if API_PROVIDER == "groq":
        for fallback_model in GROQ_FALLBACK_MODELS:
            if fallback_model not in models_to_try:
                models_to_try.append(fallback_model)

    last_error = None
    for model in models_to_try:
        payload = {
            "model": model,
            "messages": msgs,
        }
        if API_PROVIDER == "groq" or "/openai/" in API_URL:
            payload["max_tokens"] = max_tokens
        else:
            payload["max_output_tokens"] = max_tokens
        # use OpenAI-style max_tokens for Groq/OpenAI-compatible endpoints

        try:
            res = httpx.post(
                API_URL,
                headers={"Authorization": f"Bearer {API_KEY}"},
                json=payload,
                timeout=30,
            )  # send request to the chosen provider
            data = res.json()  # parse JSON response

            error_info = data.get("error") or data
            error_code = None
            if isinstance(error_info, dict):
                error_code = error_info.get("code") or error_info.get("error_code")

            if res.status_code == 404 and error_code == "model_not_found":
                last_error = f"❌ API Error [404]: {data}"
                continue  # try the next fallback model

            if res.status_code != 200:
                error_message = error_info if error_info else data
                return f"❌ API Error [{res.status_code}]: {error_message}", 0
            break
        except httpx.RequestError as e:
            return f"❌ API Error: {e}", 0
        except Exception as e:
            return f"❌ Unexpected Error: {e}", 0

    else:
        return last_error or "❌ API Error: No valid Groq model found.", 0

    text = None
    choices = data.get("choices")
    if choices and isinstance(choices, list):
        first_choice = choices[0]
        if isinstance(first_choice, dict):
            message = first_choice.get("message")
            if isinstance(message, dict):
                text = message.get("content")  # standard chat response field
            if text is None:
                text = first_choice.get("text")  # fallback response field

    if text is None:
        text = data.get("output_text") or data.get("output") or data.get("text")
        # more fallback keys for other API formats

    if not text:
        return f"❌ API Error: unexpected response format. {data}", 0

    tokens = data.get("usage", {}).get("total_tokens", 0)
    return text, tokens