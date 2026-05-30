# 🤖 LLM CLI — Token-efficient Gemini Chatbot

## Setup
```bash
pip install typer rich httpx python-dotenv
# Create a .env file in the repo root
# Example for Groq AI:
# API_PROVIDER=groq
# API_URL=https://api.groq.com/openai/v1/chat/completions
# GROQ_API_KEY=your_groq_api_key
# MODEL_NAME=llama-3.1-mini
#
# Example for xAI / Grok:
# API_PROVIDER=xai
# API_URL=https://api.x.ai/v1/chat/completions
# GROK_API_KEY=your_xai_api_key
# MODEL_NAME=grok-3-mini
```

## Commands
```bash
# Single question
python main.py ask "What is FastAPI?"

# Interactive session
python main.py session

# Custom system prompt
python main.py session --system "You are a Python expert."

# Max tokens limit
python main.py ask "Explain AI" --max-tokens 200

# History dekho
python main.py history

# History clear karo
python main.py clear
```

## Architecture
```
main.py          → CLI commands (typer)
llm_cli/
  gemini.py      → Gemini API calls
  history.py     → Local JSON history
  token_counter.py → Token estimate
```

## Token Efficiency
- Sirf last 10 messages context mein bhejte hain
- `--max-tokens` se response limit karo
- Har response ke saath token count dikhta hai
