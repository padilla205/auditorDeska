"""Responsable: chinaski. Agente Redactor.

Arma el contrato corregido sustituyendo SOLO las cláusulas aceptadas por el usuario,
más un correo formal y un mensaje de WhatsApp corto y amable para pedir los cambios.

Llama a Claude con app.services.llm.create_message() (nunca get_client() directo).
"""
from app.models.schemas import AgentStep, Clause, Counterproposal, NegotiationPackage


def draft(
    clauses: list[Clause], accepted: list[Counterproposal], tone: str
) -> tuple[NegotiationPackage, list[AgentStep]]:
    raise NotImplementedError
