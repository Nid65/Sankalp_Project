"""LLM provider is configured in one place. The app still works without an API key."""
import os
from langchain_openai import ChatOpenAI

def build_chat_model(api_key: str | None = None):
    key = api_key or os.getenv("OPENROUTER_API_KEY")
    if not key:
        return None
    return ChatOpenAI(
        model=os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
        api_key=key,
        base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"),
        temperature=0,
        max_retries=1,
        timeout=25,
        default_headers={
            "HTTP-Referer": os.getenv("APP_URL", "http://localhost:8000"),
            "X-Title": "Project Sankalp Training Pilot",
        },
    )
