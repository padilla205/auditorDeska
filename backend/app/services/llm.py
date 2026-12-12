"""Cliente compartido de Claude con LÍMITES DE GASTO. Todos los agentes lo usan.

    from app.services.llm import create_message, MAX_TOOL_TURNS
    msg = create_message(system=..., messages=[...], tools=[LEGAL_TOOL])

USEN create_message(), NO get_client() directo: así cada llamada cuenta para el presupuesto.

Protecciones (configurables con variables de entorno en Render / .env):
- BUDGET_USD (default 3): gasto máximo de IA desde que arrancó el servidor. Al llegar,
  las llamadas lanzan BudgetExceeded y la API responde 429 con un mensaje claro.
  Se reinicia si Render reinicia el servidor: el tope DURO es el límite de la consola de Anthropic.
- MAX_TOKENS_PER_CALL (default 4000): tope de salida por llamada.
- MAX_TOOL_TURNS (6): máximo de vueltas en un ciclo de herramientas (buscar_ley).
"""
import os
import threading
from functools import lru_cache

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
BUDGET_USD = float(os.getenv("BUDGET_USD", "3"))
MAX_TOKENS_PER_CALL = int(os.getenv("MAX_TOKENS_PER_CALL", "4000"))
MAX_TOOL_TURNS = 6

# USD por millón de tokens (entrada, salida). Modelo desconocido: se cobra como Opus (conservador).
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),   # hasta 100K tokens de entrada; arriba de eso $0.50 / $2.50
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
_FALLBACK_PRICE = (4.00, 20.00)

_spent_usd = 0.0
_lock = threading.Lock()


class BudgetExceeded(RuntimeError):
    """Se acabó el presupuesto de IA configurado para este servidor."""


@lru_cache
def get_client() -> Anthropic:
    return Anthropic()


def _cost(model: str, usage) -> float:
    inp = (usage.input_tokens or 0) + (getattr(usage, "cache_creation_input_tokens", 0) or 0) \
        + (getattr(usage, "cache_read_input_tokens", 0) or 0)
    out = usage.output_tokens or 0
    price_in, price_out = PRICES.get(model, _FALLBACK_PRICE)
    if model == "claude-haiku-5-5" and inp > 100_000:
        price_in, price_out = 0.50, 2.50
    return inp / 1e6 * price_in + out / 1e6 * price_out


def spent_usd() -> float:
    return round(_spent_usd, 4)


def create_message(**kwargs):
    """Igual que client.messages.create, pero con modelo por defecto, tope de tokens y presupuesto."""
    global _spent_usd
    if _spent_usd >= BUDGET_USD:
        raise BudgetExceeded(f"Presupuesto de IA agotado (${BUDGET_USD:.2f}).")
    kwargs.setdefault("model", MODEL)
    kwargs["max_tokens"] = min(int(kwargs.get("max_tokens", MAX_TOKENS_PER_CALL)), MAX_TOKENS_PER_CALL)
    msg = get_client().messages.create(**kwargs)
    with _lock:
        _spent_usd += _cost(kwargs["model"], msg.usage)
    return msg
