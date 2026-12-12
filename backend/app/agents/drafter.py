"""Responsable: chinaski. Agente Redactor.

El contrato corregido se arma aquí sustituyendo SOLO las cláusulas aceptadas (sin IA: así no
cambia nada más). La IA escribe el correo formal y el WhatsApp para pedir los cambios.
"""
from app.agents._common import prompt, require_ai, run_agent, step
from app.models.schemas import AgentStep, Clause, Counterproposal, NegotiationPackage

TONES = {"diplomatico": "diplomático", "firme": "firme"}


def corrected_contract(clauses: list[Clause], accepted: list[Counterproposal]) -> str:
    new = {p.clause_id: p.proposed for p in accepted}
    return "\n\n".join(f"{c.number + '. ' if c.number else ''}{new.get(c.id, c.text)}" for c in clauses)


def draft(
    clauses: list[Clause], accepted: list[Counterproposal], tone: str
) -> tuple[NegotiationPackage, list[AgentStep]]:
    require_ai()
    by_id = {c.id: c for c in clauses}
    changes = "\n".join(
        f"- {(by_id[p.clause_id].number or p.clause_id) if p.clause_id in by_id else p.clause_id}: {p.proposed} (motivo: {p.rationale})"
        for p in accepted
    ) or "- Ningún cambio: solo confirmar que está de acuerdo con el contrato."

    def validate(data: dict) -> tuple[str, str]:
        email, wa = str(data.get("email_message", "")).strip(), str(data.get("whatsapp_message", "")).strip()
        if not email or not wa:
            raise ValueError("Faltan el correo o el WhatsApp")
        return email, wa

    email, whatsapp = run_agent(
        system=prompt("drafter", tone=TONES.get(tone, tone)),
        user=f"Cambios aceptados:\n{changes}",
        validate=validate, max_tokens=1200,
    )
    package = NegotiationPackage(corrected_contract=corrected_contract(clauses, accepted),
                                 email_message=email, whatsapp_message=whatsapp)
    return package, [
        step("redactor", f"Integró {len(accepted)} cambios al contrato corregido"),
        step("redactor", f"Redactó el correo y el WhatsApp en tono {TONES.get(tone, tone)}"),
    ]
