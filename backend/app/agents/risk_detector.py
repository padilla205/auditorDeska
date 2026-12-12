"""Responsable: Persona 2. Agente Detector de Riesgos.

Recibe las cláusulas y devuelve los riesgos (abusivas o ambiguas) con su nivel y explicación.
Prompt en app/prompts/risk_detector.md
"""
from app.models.schemas import Clause, Risk


def detect_risks(clauses: list[Clause], user_role: str) -> tuple[list[Risk], str, int]:
    """Devuelve (riesgos, resumen, puntaje)."""
    raise NotImplementedError
