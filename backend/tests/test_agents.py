"""Agentes con una IA simulada (sin gastar presupuesto): ciclo de herramientas, validación de
leyes (nunca inventadas), citas exactas, cálculo de mercado y reintento si el JSON falla."""
import json
from types import SimpleNamespace as NS

import pytest
from fastapi.testclient import TestClient

import app.agents._common as common
from app.agents.drafter import draft
from app.agents.market_analyst import analyze_market
from app.agents.negotiator import negotiate
from app.agents.rehearsal import rehearse
from app.agents.risk_detector import detect_risks, exact_quote
from app.main import app
from app.services.pdf_extractor import split_clauses

SAMPLE = open("../samples/contrato_desarrollo_app.txt", encoding="utf-8").read()
CLAUSES = split_clauses(SAMPLE)


def text(s):
    return NS(stop_reason="end_turn", content=[NS(type="text", text=s)])


def tools(*calls):
    return NS(stop_reason="tool_use", content=[NS(type="tool_use", id=f"t{i}", name=n, input=a) for i, (n, a) in enumerate(calls)])


@pytest.fixture
def fake_ai(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    monkeypatch.delenv("MOCK", raising=False)
    script, seen = [], []

    def fake(**kwargs):
        seen.append(kwargs)
        return script.pop(0)

    monkeypatch.setattr(common, "create_message", fake)
    return script, seen


DETECTOR_JSON = json.dumps({
    "summary": "No firmes todavía.", "score": 130,
    "risks": [
        {"clause_id": "c2", "level": "alto", "category": "pagos", "title": "Pago a capricho",
         "explanation": "Pueden no pagarte nunca.", "quote": "ÚNICAMENTE cuando EL CLIENTE   apruebe el proyecto",
         "law_ids": ["CCF-1797", "CCF-9999"], "possibly_void": False},
        {"clause_id": "c5", "level": "alto", "category": "penalizaciones", "title": "Multa sin tope",
         "explanation": "Puedes deber más que el precio.", "quote": "pagará el 10% del precio total, sin límite",
         "law_ids": ["CCF-1843"], "possibly_void": True},
        {"clause_id": "c99", "level": "alto", "category": "pagos", "title": "No existe", "explanation": "", "quote": "x", "law_ids": []},
        {"clause_id": "c7", "level": "rarisimo", "category": "inventada", "title": "Portafolio", "explanation": "",
         "quote": "texto que no está", "law_ids": ["INVENTADA-1"], "possibly_void": True},
    ],
    "missing": [
        {"category": "pagos", "title": "No hay anticipo", "explanation": "Trabajas sin cobrar.", "law_ids": ["CCF-2606", "FALSA-1"]},
        {"category": "pagos", "title": "", "explanation": "sin título: se descarta"},
    ],
})


def test_detector_uses_tools_and_never_invents(fake_ai):
    script, seen = fake_ai
    script += [tools(("buscar_ley", {"categoria": "pagos"}), ("buscar_ley", {"categoria": "penalizaciones"})), text(DETECTOR_JSON)]
    risks, summary, score, steps, missing = detect_risks(CLAUSES, "freelancer")
    assert [m.id for m in missing] == ["m1"] and [b.law_id for b in missing[0].legal_basis] == ["CCF-2606"]
    assert any("protecciones que le faltan" in s.action for s in steps)
    assert [r.clause_id for r in risks] == ["c2", "c5", "c7"]          # c99 no existe: descartado
    texts = {c.id: c.text for c in CLAUSES}
    assert all(r.quote in texts[r.clause_id] for r in risks)          # citas exactas siempre
    assert [b.law_id for b in risks[0].legal_basis] == ["CCF-1797"]   # CCF-9999 inventada: fuera
    assert risks[2].legal_basis == [] and not risks[2].possibly_void  # sin ley no puede ser "nula"
    assert risks[2].level.value == "medio" and risks[2].category == "general"
    assert score == 100 and summary.startswith("No firmes")
    assert any("Consultó leyes de pagos" in s.action for s in steps)
    assert seen[1]["messages"][-1]["content"][0]["type"] == "tool_result"
    assert seen[0]["thinking"] == {"type": "disabled"}


def test_retry_when_json_is_broken(fake_ai):
    script, _ = fake_ai
    script += [text("Claro, aquí está el análisis... (sin JSON)"), text(DETECTOR_JSON)]
    risks, *_ = detect_risks(CLAUSES, "freelancer")
    assert len(risks) == 3


def test_exact_quote_variants():
    t = "EL CLIENTE pagará $35,000 MXN, que se liquidarán en una sola exhibición."
    assert exact_quote("pagará $35,000 MXN", t) == "pagará $35,000 MXN"
    assert exact_quote("“PAGARÁ  $35,000 mxn”", t) == "pagará $35,000 MXN"
    assert exact_quote("algo totalmente distinto", t) in t


def test_market_numbers_come_from_table(fake_ai):
    script, _ = fake_ai
    script += [tools(("consultar_tarifas", {})), text(json.dumps({
        "service_type": "App móvil", "offered_price": "35000", "currency": "MXN",
        "tarifa_id": "app_movil_sencilla", "typical_terms": ["Anticipo 30-50%"], "notes": "Muy bajo."}))]
    m, steps = analyze_market(CLAUSES, "freelancer")
    assert (m.market_min, m.market_max, m.verdict.value) == (160000, 300000, "bajo")
    assert m.sources and "cronoshare" in m.sources[0]
    assert "Consultó" in steps[0].action and "$35,000" in steps[-1].action


def test_market_without_price(fake_ai):
    script, _ = fake_ai
    script += [text(json.dumps({"service_type": "Renta de departamento", "offered_price": None, "tarifa_id": None,
                                "typical_terms": ["Depósito de un mes"], "notes": ""}))]
    m, _ = analyze_market(CLAUSES, "arrendatario")
    assert m.verdict is None and m.market_min is None


def test_negotiator_and_drafter(fake_ai):
    script, _ = fake_ai
    script += [tools(("buscar_ley", {"categoria": "pagos"})), text(DETECTOR_JSON)]
    risks, *_ = detect_risks(CLAUSES, "freelancer")
    script += [text(json.dumps({"counterproposals": [
        {"clause_id": "c2", "proposed": "EL CLIENTE pagará 40% al firmar y 60% al entregar.", "rationale": "Es lo usual.", "law_ids": ["CCF-1797"]},
        {"clause_id": "c5", "proposed": "Pena de 1% diario con tope de 10%.", "rationale": "Art. 1843.", "law_ids": ["NOPE-1"]},
        {"clause_id": "c1", "proposed": "No había riesgo aquí", "rationale": "", "law_ids": []},
    ]}))]
    from app.models.schemas import MissingClause
    missing = [MissingClause(id="m1", category="pagos", title="No hay anticipo", explanation="x")]
    script[-1] = text(json.dumps({"counterproposals": json.loads(script[-1].content[0].text)["counterproposals"] + [
        {"clause_id": "m1", "proposed": "EL CLIENTE entregará 40% de anticipo.", "rationale": "Es lo usual.", "law_ids": []}]}))
    props, steps = negotiate(CLAUSES, risks, None, "diplomatico", missing)
    assert [p.clause_id for p in props] == ["c2", "c5", "m1"]
    assert "1 cláusulas nuevas" in steps[0].action
    assert [b.law_id for b in props[1].legal_basis] == ["CCF-1843"]  # id inventado → usa la ley del riesgo
    script += [text(json.dumps({"email_message": "Asunto: Ajustes\n\nHola...", "whatsapp_message": "Hola, te propongo..."}))]
    pkg, _ = draft(CLAUSES, [props[0], props[2]], "firme")
    assert "40% al firmar" in pkg.corrected_contract and "sin límite" in pkg.corrected_contract  # solo cambia lo aceptado
    assert pkg.corrected_contract.endswith("CLÁUSULA ADICIONAL. EL CLIENTE entregará 40% de anticipo.")

    # Ensayo: objeciones solo de cambios propuestos y leyes reales
    script += [tools(("buscar_ley", {"categoria": "pagos"})), text(json.dumps({"objections": [
        {"clause_id": "c2", "objection": "Nunca damos anticipo.", "reply": "Propongo pagos por entregables.", "law_ids": ["CCF-1797", "INVENTADA"]},
        {"clause_id": "c4", "objection": "No se propuso cambio aquí", "reply": "x", "law_ids": []},
        {"clause_id": "m1", "objection": "", "reply": "vacía"},
    ]}))]
    objections, rsteps = rehearse(CLAUSES, props, "diplomatico", "freelancer")
    assert [o.clause_id for o in objections] == ["c2"] and [b.law_id for b in objections[0].legal_basis] == ["CCF-1797"]
    assert any("Simuló" in s.action for s in rsteps) and any("Consultó" in s.action for s in rsteps)


def test_endpoint_returns_502_if_ai_breaks(fake_ai, monkeypatch):
    def boom(**_):
        raise RuntimeError("overloaded")
    monkeypatch.setattr(common, "create_message", boom)
    client = TestClient(app)
    aid = client.post("/extract", data={"text": SAMPLE}).json()["analysis_id"]
    body = {"analysis_id": aid, "user_role": "freelancer", "tone": "diplomatico"}
    assert client.post("/risks", json=body).status_code == 502
    r = client.post("/market", json=body)  # el mercado falla suave: el flujo sigue
    assert r.status_code == 200 and r.json()["market"] is None
