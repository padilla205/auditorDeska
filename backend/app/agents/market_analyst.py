"""Responsable: gosum. Agente de Mercado.

Detecta qué servicio se contrata y el precio ofrecido, y lo compara con el mercado mexicano:
- Base: app/market/tarifas_mx.json (rangos con fuente) y "condiciones_usuales".
- Extra (si da tiempo): activar la herramienta de búsqueda web de Claude para buscar
  tarifas actuales y poner las URLs en sources. Eso muestra al agente usando herramientas.
Si el contrato no trae precio (ej. una renta), compara solo las condiciones.

Llama a Claude con app.services.llm.create_message() (nunca get_client() directo).
"""
from app.models.schemas import AgentStep, Clause, MarketAnalysis


def analyze_market(clauses: list[Clause], user_role: str) -> tuple[MarketAnalysis, list[AgentStep]]:
    raise NotImplementedError
