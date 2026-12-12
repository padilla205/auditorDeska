"""Flujo completo en modo mock: lo que hará el panel."""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_full_flow_with_text():
    r = client.post("/extract", data={"text": "PRIMERA. Algo.\n\nSEGUNDA. Otra cosa."})
    assert r.status_code == 200
    aid = r.json()["analysis_id"]
    body = {"analysis_id": aid, "user_role": "freelancer", "tone": "diplomatico"}
    assert client.post("/risks", json=body).json()["risks"]
    assert client.post("/market", json=body).json()["market"]
    props = client.post("/negotiate", json=body).json()["counterproposals"]
    ids = [p["clause_id"] for p in props]
    pkg = client.post("/draft", json={"analysis_id": aid, "accepted_clause_ids": ids}).json()["package"]
    assert pkg["whatsapp_message"]
    pdf = client.get(f"/annotated/{aid}")
    assert pdf.status_code == 200 and pdf.content[:4] == b"%PDF"
    docx = client.get(f"/download/{aid}")
    assert docx.status_code == 200 and docx.content[:2] == b"PK"


def test_extract_requires_input():
    assert client.post("/extract", data={}).status_code == 400


def test_budget_exceeded_returns_429(monkeypatch):
    import app.main as main
    from app.services.llm import BudgetExceeded

    def broke(*args):
        raise BudgetExceeded("sin presupuesto")

    monkeypatch.setattr(main, "detect_risks", broke)
    aid = client.post("/extract", data={"text": "PRIMERA. Algo."}).json()["analysis_id"]
    r = client.post("/risks", json={"analysis_id": aid})
    assert r.status_code == 429


def test_text_too_long():
    assert client.post("/extract", data={"text": "x" * 50_000}).status_code == 413


def test_rate_limit(monkeypatch):
    import app.main as main

    monkeypatch.setattr(main, "RATE_LIMIT_PER_HOUR", 2)
    main._hits.clear()
    headers = {"x-forwarded-for": "9.9.9.9"}
    codes = [client.post("/extract", data={"text": "PRIMERA. A."}, headers=headers).status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    main._hits.clear()


def test_budget_counter():
    from types import SimpleNamespace

    from app.services import llm

    usage = SimpleNamespace(input_tokens=60_000, output_tokens=15_000)
    assert abs(llm._cost("claude-haiku-5-5", usage) - 0.0135) < 1e-9


def test_evidence_shows_where_contract_says_it():
    """El botón 'Ver en el contrato' recibe un recorte PNG de la página con la cita."""
    sample = open("../samples/contrato_desarrollo_app.txt", encoding="utf-8").read()
    aid = client.post("/extract", data={"text": sample}).json()["analysis_id"]
    risks = client.post("/risks", json={"analysis_id": aid, "user_role": "freelancer", "tone": "diplomatico"}).json()["risks"]
    ev = client.get(f"/evidence/{aid}/0").json()
    assert ev["found"] and ev["page"] == 1 and ev["image"].startswith("data:image/png;base64,")
    assert ev["quote"] == risks[0]["quote"]
    assert client.get(f"/evidence/{aid}/99").status_code == 404
