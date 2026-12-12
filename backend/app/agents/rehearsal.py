"""Agente Simulador de negociación ("Ensaya la negociación").

Se pone en el lugar de la otra parte: predice sus objeciones a los cambios propuestos y redacta la
respuesta del usuario con argumento legal. Puede consultar `buscar_ley`; toda cita se valida con
to_reference() (nunca inventada).
"""
from app.agents._common import prompt, require_ai, run_agent, step
from app.legal.loader import LEGAL_TOOL, run_legal_tool, to_reference
from app.models.schemas import AgentStep, Clause, Counterproposal, Objection

TONES = {"diplomatico": "diplomático", "firme": "firme"}
ROLES = {"freelancer": "freelancer", "agencia": "agencia", "pyme": "PyME", "arrendatario": "arrendatario"}


def rehearse(
    clauses: list[Clause], proposals: list[Counterproposal], tone: str, user_role: str
) -> tuple[list[Objection], list[AgentStep]]:
    require_ai()
    if not proposals:
        return [], [step("simulador", "No hay cambios que ensayar")]
    by_id = {c.id: c for c in clauses}
    ids = {p.clause_id for p in proposals}
    steps: list[AgentStep] = []

    lines = []
    for p in proposals:
        original = by_id[p.clause_id].text if p.clause_id in by_id else "(cláusula nueva)"
        laws = ", ".join(b.law_id for b in p.legal_basis) or "sin artículo"
        lines.append(f"- clause_id {p.clause_id}\n  Original: {original}\n  Propuesta: {p.proposed}\n  Leyes: {laws}")

    def on_tool(name, args, out):
        steps.append(step("simulador", f"Consultó leyes de {args.get('categoria', '?')} para preparar respuestas"))

    def validate(data: dict) -> list[Objection]:
        out = []
        for o in (data.get("objections") or [])[:4]:
            cid = str(o.get("clause_id"))
            if cid not in ids or not str(o.get("objection", "")).strip() or not str(o.get("reply", "")).strip():
                continue
            refs = [r for r in (to_reference(i) for i in o.get("law_ids", []) or []) if r]
            out.append(Objection(clause_id=cid, objection=str(o["objection"]).strip(),
                                 reply=str(o["reply"]).strip(), legal_basis=refs))
        if not out:
            raise ValueError("No hubo objeciones válidas")
        return out

    objections = run_agent(
        system=prompt("rehearsal", tone=TONES.get(tone, tone), user_role=ROLES.get(user_role, user_role)),
        user="Cambios que el usuario va a pedir:\n" + "\n".join(lines),
        tools=[LEGAL_TOOL], handlers={"buscar_ley": run_legal_tool}, on_tool=on_tool,
        validate=validate, max_tokens=2000,
    )
    steps.append(step("simulador", f"Simuló la respuesta de la otra parte: {len(objections)} objeciones probables"))
    return objections, steps
