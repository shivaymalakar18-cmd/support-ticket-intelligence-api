from functools import lru_cache


@lru_cache()
def load_prompt() -> str:
    """
    Loads system prompt once and caches it in memory.
    Prevents repeated disk I/O on every API request.
    """

    with open("app/prompts/ticket_prompt.txt", "r", encoding="utf-8") as f:
        return f.read()