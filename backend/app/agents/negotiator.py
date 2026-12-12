"""Responsable: gosum (implementado con chinaski). Agente Negociador.

Por cada riesgo redacta la cláusula alternativa exacta y el argumento para defenderla, citando
solo leyes ya validadas por el Detector y apoyándose en el análisis de mercado.
"""
from app.agents._common import prompt, require_ai, run_agent, step
from app.legal.loader import to_reference
from app.models.schemas import AgentStep, Clause, Counterproposal, MarketAnalysis, MissingClause, Risk

TONES = {"diplomatico": "diplomático", "firme": "firme"}


def negotiate(
    clauses: list[Clause], risks: list[Risk], market: MarketAnalysis | None, tone: str,
    missing: list[MissingClause] | None = None,
) -> tuple[list[Counterproposal], list[AgentStep]]:
    require_ai()
    missing = missing or []
    missing_by_id = {m.id: m for m in missing}
    if not risks and not missing:
        return [], [step("negociador", "No hizo falta proponer cambios: no hay cláusulas de riesgo")]
    by_id = {c.id: c for c in clauses}
    risk_by_clause = {r.clause_id: r for r in risks}

    lines = []
    for r in risks:
        c = by_id.get(r.clause_id)
        laws = ", ".join(f"{b.law_id} ({b.summary})" for b in r.legal_basis) or "sin artículo específico"
        lines.append(f"- clause_id {r.clause_id} [{r.level.value}] {r.title}\n  Cláusula original: {c.text if c else r.quote}\n"
                     f"  Problema: {r.explanation}\n  Leyes: {laws}")
    for m in missing:
        laws = ", ".join(f"{b.law_id} ({b.summary})" for b in m.legal_basis) or "sin artículo específico"
        lines.append(f"- clause_id {m.id} [FALTANTE] {m.title}\n  Problema: {m.explanation}\n  Leyes: {laws}")
    market_txt = ""
    if market:
        market_txt = f"\n\nMercado: {market.service_type}; precio ofrecido {market.offered_price}; " \
                     f"rango {market.market_min}-{market.market_max}; usual en México: {'; '.join(market.typical_terms)}"

    def validate(data: dict) -> list[Counterproposal]:
        out, seen = [], set()
        for p in data.get("counterproposals", []):
            cid = str(p.get("clause_id"))
            if (cid not in risk_by_clause and cid not in missing_by_id) or cid in seen or not str(p.get("proposed", "")).strip():
                continue
            seen.add(cid)
            source = risk_by_clause.get(cid) or missing_by_id[cid]
            refs = [ref for ref in (to_reference(i) for i in p.get("law_ids", []) or []) if ref] \
                or source.legal_basis
            out.append(Counterproposal(
                clause_id=cid, original=by_id[cid].text if cid in by_id else "",
                proposed=str(p["proposed"]).strip(), rationale=str(p.get("rationale", "")).strip(),
                legal_basis=refs,
            ))
        if not out:
            raise ValueError("No hubo contrapropuestas válidas")
        return out

    proposals = run_agent(
        system=prompt("negotiator", tone=TONES.get(tone, tone), user_role="freelancer o PyME"),
        user="Riesgos y protecciones faltantes:\n" + "\n".join(lines) + market_txt,
        validate=validate,
    )
    nuevas = sum(p.clause_id in missing_by_id for p in proposals)
    msg = f"Redactó {len(proposals) - nuevas} contrapropuestas"
    if nuevas:
        msg += f" y {nuevas} cláusulas nuevas"
    return proposals, [step("negociador", f"{msg} en tono {TONES.get(tone, tone)}")]
