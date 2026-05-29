# 🤖 LLM CLI — Token-efficient Gemini Chatbot

## Setup
```bash
pip install typer rich httpx python-dotenv
cp llm_cli/.env.example .env
# .env mein GEMINI_API_KEY daalo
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
