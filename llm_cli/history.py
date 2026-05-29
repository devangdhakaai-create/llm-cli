# llm_cli/history.py — Local history (JSON file mein save)
# Token efficient: limit se sirf recent messages load karo

import json
from pathlib import Path
from datetime import datetime

HISTORY_FILE = Path.home() / ".llm_cli_history.json"


def save_message(role: str, content: str):
    """Message history file mein save karo"""
    history = _load_raw()
    history.append({
        "role": role,
        "content": content,
        "time": datetime.now().isoformat()
    })
    HISTORY_FILE.write_text(json.dumps(history, indent=2))


def load_history(limit: int = 10) -> list:
    """Last N messages load karo — token efficient"""
    return _load_raw()[-limit:]


def clear_history():
    """History file delete karo"""
    if HISTORY_FILE.exists():
        HISTORY_FILE.unlink()


def _load_raw() -> list:
    if not HISTORY_FILE.exists():
        return []
    try:
        return json.loads(HISTORY_FILE.read_text())
    except Exception:
        return []
