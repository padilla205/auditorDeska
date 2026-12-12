"""Piezas compartidas por los agentes: ciclo de herramientas, JSON y reintento.

- require_ai(): sin ANTHROPIC_API_KEY (CI, local sin clave) o con MOCK=1 lanza NotImplementedError,
  y main.py usa el mock. Así el panel nunca se rompe.
- run_agent(): llama a Claude con create_message() (cuenta el presupuesto), atiende las
  herramientas hasta MAX_TOOL_TURNS vueltas y devuelve el JSON final ya parseado y validado.
"""
import json
import os
import re
from pathlib import Path
from typing import Callable

from app.models.schemas import AgentStep
from app.services.llm import MAX_TOOL_TURNS, create_message

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def require_ai() -> None:
    if os.getenv("MOCK") == "1" or not os.getenv("ANTHROPIC_API_KEY"):
        raise NotImplementedError("Sin clave de IA: se usa el modo mock")


def prompt(name: str, **values) -> str:
    text = (PROMPTS / f"{name}.md").read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{" + key + "}", str(value))
    return text


def clauses_block(clauses) -> str:
    return "\n".join(f"[{c.id}] {c.number + ': ' if c.number else ''}{c.text}" for c in clauses)


def parse_json(text: str) -> dict:
    """Toma el primer objeto JSON de la respuesta (tolera ```json ... ``` y texto alrededor)."""
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    start = text.find("{")
    if start < 0:
        raise ValueError("La respuesta no trae JSON")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    if not isinstance(obj, dict):
        raise ValueError("El JSON no es un objeto")
    return obj


def _text(msg) -> str:
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")


def run_agent(
    *,
    system: str,
    user: str,
    tools: list[dict] | None = None,
    handlers: dict[str, Callable[..., str]] | None = None,
    on_tool: Callable[[str, dict, str], None] | None = None,
    validate: Callable[[dict], object],
    max_tokens: int = 4000,
):
    """Ciclo agente: Claude decide qué herramientas usar; al final responde JSON.
    `validate(dict)` convierte el JSON en el resultado o lanza error; si falla, se reintenta una vez."""
    messages = [{"role": "user", "content": user}]
    base = dict(system=system, max_tokens=max_tokens, thinking={"type": "disabled"})
    if tools:
        base["tools"] = tools

    for turn in range(MAX_TOOL_TURNS + 1):
        if tools and turn == MAX_TOOL_TURNS:
            base["tool_choice"] = {"type": "none"}   # última vuelta: ya no más herramientas
        msg = create_message(messages=messages, **base)
        if msg.stop_reason != "tool_use":
            break
        messages.append({"role": "assistant", "content": msg.content})
        results = []
        for block in msg.content:
            if getattr(block, "type", "") != "tool_use":
                continue
            try:
                out = handlers[block.name](**(block.input or {}))
            except Exception as err:  # la herramienta no debe tumbar al agente
                out = json.dumps({"error": str(err)})
            if on_tool:
                on_tool(block.name, block.input or {}, out)
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": out})
        messages.append({"role": "user", "content": results})

    answer = _text(msg)
    try:
        return validate(parse_json(answer))
    except Exception as err:  # un reintento pidiendo solo el JSON corregido
        base.pop("tools", None)
        base.pop("tool_choice", None)
        retry = [
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer or "(sin respuesta)"},
            {"role": "user", "content": f"Tu respuesta no se pudo usar ({err}). Responde SOLO el JSON pedido, completo y válido."},
        ]
        return validate(parse_json(_text(create_message(messages=retry, **base))))


def step(agent: str, action: str) -> AgentStep:
    return AgentStep(agent=agent, action=action)
