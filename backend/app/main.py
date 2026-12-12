"""API de ContratoBlindado. Responsable: chinaski.

El panel llama a los agentes paso a paso para mostrar en vivo qué hace cada uno:
  /extract -> /risks -> /market -> /negotiate -> (usuario acepta) -> /draft -> /annotated, /download

MODO MOCK: si un agente todavía lanza NotImplementedError (o MOCK=1 en .env), el endpoint
responde con app/mock_response.json. Así el panel funciona desde el minuto uno y cada
agente se vuelve "real" en cuanto su dueño lo termina, sin cambiar nada más.
"""
import io
import json
import os
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from app.agents.drafter import draft
from app.agents.market_analyst import analyze_market
from app.agents.negotiator import negotiate
from app.agents.risk_detector import detect_risks
from app.models.schemas import (
    AgentStep, AnalysisResult, Clause, DraftRequest, NegotiationPackage, StepRequest,
)
from app.services.pdf_annotator import annotate, text_to_pdf
from app.services.pdf_extractor import extract_text, split_clauses

MOCK_PATH = Path(__file__).with_name("mock_response.json")
MOCK = AnalysisResult(**json.loads(MOCK_PATH.read_text(encoding="utf-8")))
FORCE_MOCK = os.getenv("MOCK") == "1"

app = FastAPI(title="ContratoBlindado API")

# Los paneles de Deska mandan "Origin: null": hay que permitir cualquier origen.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Memoria simple por análisis (suficiente para la demo).
STORE: dict[str, dict] = {}


def _get(analysis_id: str) -> dict:
    if analysis_id not in STORE:
        raise HTTPException(404, "Análisis no encontrado. Vuelve a subir el contrato.")
    return STORE[analysis_id]


def _real_or_mock(fn, *args):
    """Llama al agente real; si aún no existe, devuelve None para usar el mock."""
    if FORCE_MOCK:
        return None
    try:
        return fn(*args)
    except NotImplementedError:
        return None


@app.get("/health")
def health():
    # Solo dice si hay clave y qué modelo se usa; nunca muestra la clave.
    return {
        "status": "ok",
        "mock": FORCE_MOCK,
        "ai_key_configured": bool(os.getenv("ANTHROPIC_API_KEY")),
        "model": os.getenv("CLAUDE_MODEL", "claude-haiku-5-5"),
    }


@app.post("/extract")
async def extract(
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
):
    if not file and not (text and text.strip()):
        raise HTTPException(400, "Sube un PDF o escribe el texto del contrato.")
    pdf_bytes = await file.read() if file else None
    raw = text or ""
    if pdf_bytes:
        raw = _real_or_mock(extract_text, pdf_bytes) or ""
    clauses = _real_or_mock(split_clauses, raw) if raw else None
    if not clauses:
        clauses = MOCK.clauses
    analysis_id = str(uuid.uuid4())
    STORE[analysis_id] = {"clauses": clauses, "pdf": pdf_bytes, "steps": [
        AgentStep(agent="detector", action=f"Dividió el contrato en {len(clauses)} cláusulas")
    ]}
    return {"analysis_id": analysis_id, "clauses": clauses}


@app.post("/risks")
def risks(req: StepRequest):
    a = _get(req.analysis_id)
    out = _real_or_mock(detect_risks, a["clauses"], req.user_role)
    found, summary, score, steps = out or (MOCK.risks, MOCK.summary, MOCK.score,
                                           [s for s in MOCK.steps if s.agent == "detector"][1:])
    a.update(risks=found, summary=summary, score=score)
    a["steps"] += steps
    return {"summary": summary, "score": score, "risks": found, "steps": steps}


@app.post("/market")
def market(req: StepRequest):
    a = _get(req.analysis_id)
    out = _real_or_mock(analyze_market, a["clauses"], req.user_role)
    result, steps = out or (MOCK.market, [s for s in MOCK.steps if s.agent == "mercado"])
    a["market"] = result
    a["steps"] += steps
    return {"market": result, "steps": steps}


@app.post("/negotiate")
def negotiate_step(req: StepRequest):
    a = _get(req.analysis_id)
    out = _real_or_mock(negotiate, a["clauses"], a.get("risks", []), a.get("market"), req.tone)
    proposals, steps = out or (MOCK.counterproposals, [s for s in MOCK.steps if s.agent == "negociador"])
    a["counterproposals"] = proposals
    a["steps"] += steps
    return {"counterproposals": proposals, "steps": steps}


@app.post("/draft")
def draft_step(req: DraftRequest):
    a = _get(req.analysis_id)
    accepted = [c for c in a.get("counterproposals", []) if c.clause_id in req.accepted_clause_ids]
    out = _real_or_mock(draft, a["clauses"], accepted, req.tone)
    if out:
        package, steps = out
    else:  # mock: sustituye las cláusulas aceptadas tal cual
        new = {c.clause_id: c.proposed for c in accepted}
        contract = "\n\n".join(f"{c.number}. {new.get(c.id, c.text)}" for c in a["clauses"])
        package = NegotiationPackage(
            corrected_contract=contract,
            email_message="Asunto: Ajustes al contrato\n\nHola, gracias por la propuesta. Antes de firmar me gustaría ajustar algunas cláusulas para que el acuerdo sea claro y justo para ambos. Te comparto la versión con los cambios. Quedo atento a tus comentarios.",
            whatsapp_message="¡Hola! Ya revisé el contrato, gracias. Te propongo unos ajustes en pagos y entregas para que ambos estemos tranquilos. ¿Te mando la versión con cambios?",
        )
        steps = [AgentStep(agent="redactor", action=f"Integró {len(accepted)} cambios y redactó correo y WhatsApp")]
    a["package"] = package
    a["steps"] += steps
    return {"package": package, "steps": steps}


@app.get("/analysis/{analysis_id}", response_model=AnalysisResult)
def analysis(analysis_id: str):
    a = _get(analysis_id)
    return AnalysisResult(
        analysis_id=analysis_id, summary=a.get("summary", ""), score=a.get("score", 0),
        clauses=a["clauses"], risks=a.get("risks", []),
        counterproposals=a.get("counterproposals", []), market=a.get("market"),
        package=a.get("package"), steps=a["steps"],
    )


@app.get("/annotated/{analysis_id}")
def annotated(analysis_id: str):
    """PDF con las cláusulas peligrosas enmarcadas en rojo."""
    a = _get(analysis_id)
    pdf = a["pdf"] or text_to_pdf(a["clauses"])
    marked, _ = annotate(pdf, a.get("risks", []))
    return Response(marked, media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="contrato_marcado.pdf"'})


@app.get("/download/{analysis_id}")
def download(analysis_id: str):
    """Contrato corregido en Word."""
    from docx import Document

    a = _get(analysis_id)
    if not a.get("package"):
        raise HTTPException(400, "Primero genera el contrato corregido (/draft).")
    doc = Document()
    doc.add_heading("Contrato corregido", level=1)
    for paragraph in a["package"].corrected_contract.split("\n\n"):
        doc.add_paragraph(paragraph)
    buf = io.BytesIO()
    doc.save(buf)
    return Response(buf.getvalue(),
                    media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": 'attachment; filename="contrato_corregido.docx"'})
