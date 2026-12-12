"""Responsable: Persona 3. Agente Negociador.

Por cada riesgo, redacta la contrapropuesta exacta de la cláusula y el argumento para defenderla.
"""
from app.models.schemas import Clause, Counterproposal, Risk


def negotiate(clauses: list[Clause], risks: list[Risk], tone: str) -> list[Counterproposal]:
    raise NotImplementedError
