# llm_cli/token_counter.py — Rough token estimate
# Rule of thumb: 1 token ≈ 4 characters

def count_tokens(text: str) -> int:
    """Approximate token count — API call karne se pehle estimate karo"""
    return len(text) // 4
