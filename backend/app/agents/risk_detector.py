"""Responsable: gosum (implementado con chinaski). Agente Detector de Riesgos.

Entrada: cláusulas y rol del usuario. Salida: riesgos con nivel, cita EXACTA (se enmarca en rojo)
y fundamento legal mexicano. El agente decide qué leyes consultar con la herramienta `buscar_ley`
(cada consulta queda en los pasos que ve el panel). Toda cita legal se valida con to_reference():
si el id no existe en mx_laws.json se descarta. Toda `quote` se ajusta al texto real de la cláusula.
"""
import difflib
import json
import re

from app.agents._common import clauses_block, prompt, require_ai, run_agent, step
from app.legal.loader import CATEGORIES, LEGAL_TOOL, run_legal_tool, to_reference
from app.models.schemas import AgentStep, Clause, MissingClause, Risk, RiskLevel

CATEGORY_NAMES = {
    "alcance_cambios": "cambios y alcance", "arrendamiento": "arrendamiento", "confidencialidad": "confidencialidad",
    "consumidor": "protección al consumidor", "datos_personales": "datos personales", "general": "contratos en general",
    "intereses": "intereses", "jurisdiccion": "jurisdicción", "mercado": "mercado", "pagos": "pagos",
    "penalizaciones": "penalizaciones", "propiedad_intelectual": "propiedad intelectual",
    "relacion_laboral": "relación laboral", "terminacion": "terminación",
}


def exact_quote(quote: str, text: str, limit: int = 220) -> str:
    """Devuelve un fragmento que SÍ está en `text` (letra por letra), lo más parecido a `quote`."""
    quote = (quote or "").strip().strip('"“”«»').strip()
    if quote and quote in text:
        found = quote
    else:
        words = quote.split()
        m = re.search(r"\s+".join(map(re.escape, words)), text, re.I) if words else None
        if m:
            found = text[m.start():m.end()]
        else:
            sm = difflib.SequenceMatcher(None, text.lower(), quote.lower(), autojunk=False)
            a, _, size = sm.find_longest_match(0, len(text), 0, len(quote))
            found = text[a:a + size].strip() if size >= 25 else text[:150]
    if len(found) > limit:  # recorta en un espacio para no partir palabras
        found = found[:limit].rsplit(" ", 1)[0]
    return found.strip(" ,;.") or text[:150]


def detect_risks(
    clauses: list[Clause], user_role: str
) -> tuple[list[Risk], str, int, list[AgentStep], list[MissingClause]]:
    """Devuelve (riesgos, resumen, puntaje 0-100, pasos, protecciones que faltan)."""
    require_ai()
    by_id = {c.id: c for c in clauses}
    steps: list[AgentStep] = []

    def on_tool(name, args, out):
        try:
            ids = [a["id"] for a in json.loads(out)]
        except Exception:
            ids = []
        cat = CATEGORY_NAMES.get(args.get("categoria"), args.get("categoria", "?"))
        shown = ", ".join(ids[:4]) + ("…" if len(ids) > 4 else "")
        steps.append(step("detector", f"Consultó leyes de {cat}: {shown or 'sin artículos'}"))

    def validate(data: dict):
        risks = []
        for r in data.get("risks", [])[:8]:
            clause = by_id.get(str(r.get("clause_id")))
            if not clause:
                continue
            level = r.get("level") if r.get("level") in {"alto", "medio", "bajo"} else "medio"
            refs = [ref for ref in (to_reference(i) for i in r.get("law_ids", []) or []) if ref]
            risks.append(Risk(
                clause_id=clause.id, level=RiskLevel(level),
                category=r.get("category") if r.get("category") in CATEGORIES else "general",
                title=str(r.get("title", "Cláusula riesgosa"))[:90],
                explanation=str(r.get("explanation", "")),
                quote=exact_quote(str(r.get("quote", "")), clause.text),
                legal_basis=refs,
                possibly_void=bool(r.get("possibly_void")) and bool(refs),
            ))
        missing = []
        for item in (data.get("missing") or [])[:4]:
            title = str(item.get("title", "")).strip()
            if not title:
                continue
            missing.append(MissingClause(
                id=f"m{len(missing) + 1}",
                category=item.get("category") if item.get("category") in CATEGORIES else "general",
                title=title[:90], explanation=str(item.get("explanation", "")),
                legal_basis=[ref for ref in (to_reference(i) for i in item.get("law_ids", []) or []) if ref],
            ))
        score = max(0, min(100, int(data.get("score", 50))))
        return risks, str(data.get("summary", "")).strip(), score, missing

    risks, summary, score, missing = run_agent(
        system=prompt("risk_detector", user_role=user_role, categories=", ".join(CATEGORIES)),
        user=f"Contrato a revisar (cada cláusula con su id):\n\n{clauses_block(clauses)}",
        tools=[LEGAL_TOOL], handlers={"buscar_ley": run_legal_tool}, on_tool=on_tool,
        validate=validate,
    )
    altos = sum(r.level == RiskLevel.alto for r in risks)
    steps.append(step("detector", f"Encontró {len(risks)} cláusulas con riesgo ({altos} de riesgo alto)"))
    if missing:
        steps.append(step("detector", f"Detectó {len(missing)} protecciones que le faltan al contrato"))
    if not summary:
        summary = f"Encontramos {len(risks)} cláusulas que conviene revisar antes de firmar."
    return risks, summary, score, steps, missing
