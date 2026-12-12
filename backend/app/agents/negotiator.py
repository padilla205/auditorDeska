"""Responsable: gosum. Agente Negociador.

Por cada riesgo redacta la cláusula alternativa exacta y el argumento para defenderla,
citando la ley (legal_basis) y, si sirve, el análisis de mercado
("lo normal en México es 30-50% de anticipo").

Llama a Claude con app.services.llm.create_message() (nunca get_client() directo).
"""
from app.models.schemas import AgentStep, Clause, Counterproposal, MarketAnalysis, Risk


def negotiate(
    clauses: list[Clause], risks: list[Risk], market: MarketAnalysis | None, tone: str
) -> tuple[list[Counterproposal], list[AgentStep]]:
    raise NotImplementedError
