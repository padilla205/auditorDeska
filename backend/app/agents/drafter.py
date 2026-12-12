"""Responsable: Persona 3. Agente Redactor.

Arma el contrato corregido con las contrapropuestas que el usuario aceptó, más el
correo y el mensaje de WhatsApp diplomáticos para el cliente.
"""
from app.models.schemas import Clause, Counterproposal, NegotiationPackage


def draft(clauses: list[Clause], accepted: list[Counterproposal], tone: str) -> NegotiationPackage:
    raise NotImplementedError
