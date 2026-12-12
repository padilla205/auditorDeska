"""Cliente compartido de Claude. Todos los agentes lo usan para no duplicar configuración.

    from app.services.llm import get_client, MODEL
    msg = get_client().messages.create(model=MODEL, max_tokens=4000, tools=[LEGAL_TOOL], messages=[...])

Se crea al primer uso, así los tests y el CI no necesitan ANTHROPIC_API_KEY.
"""
import os
from functools import lru_cache

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")


@lru_cache
def get_client() -> Anthropic:
    return Anthropic()
