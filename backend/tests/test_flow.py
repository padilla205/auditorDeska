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
