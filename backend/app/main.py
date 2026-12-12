"""API de ContratoBlindado. Responsable: chinaski.

El panel llama a los agentes paso a paso para mostrar en vivo qué hace cada uno:
  /extract -> /risks -> /market -> /negotiate -> (usuario acepta) -> /draft -> /annotated, /download

MODO MOCK: si un agente todavía lanza NotImplementedError (o MOCK=1 en .env), el endpoint
responde con app/mock_response.json. Así el panel funciona desde el minuto uno y cada
agente se vuelve "real" en cuanto su dueño lo termina, sin cambiar nada más.
"""
import io
import logging
import json
import os
import time
import uuid
from collections import defaultdict, deque
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from app.agents.drafter import draft
from app.agents.market_analyst import analyze_market
from app.agents.negotiator import negotiate
from app.agents.rehearsal import rehearse
from app.agents.risk_detector import detect_risks
from app.models.schemas import (
    AgentStep, AnalysisResult, Clause, DraftRequest, NegotiationPackage, RehearseRequest, StepRequest,
)
from app.services.review_report import review_pdf
from app.services.pdf_annotator import evidence, text_to_pdf
from app.services.llm import BUDGET_USD, MODEL, BudgetExceeded, spent_usd
from app.services.pdf_extractor import extract_text, split_clauses

MOCK_PATH = Path(__file__).with_name("mock_response.json")
MOCK = AnalysisResult(**json.loads(MOCK_PATH.read_text(encoding="utf-8")))
FORCE_MOCK = os.getenv("MOCK") == "1"

# Límites para que nadie gaste el crédito de IA abusando del link público.
RATE_LIMIT_PER_HOUR = int(os.getenv("RATE_LIMIT_PER_HOUR", "40"))  # contratos por IP por hora
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "40000"))         # ~15 páginas de contrato
MAX_PDF_MB = float(os.getenv("MAX_PDF_MB", "5"))
MAX_STORED = 300                                                    # análisis en memoria
ANALYSIS_TTL_SECONDS = int(os.getenv("ANALYSIS_TTL_SECONDS", "1800"))
_hits: dict[str, deque] = defaultdict(deque)

log = logging.getLogger("contratoblindado")

app = FastAPI(title="ContratoBlindado API")

# Los paneles de Deska mandan "Origin: null": hay que permitir cualquier origen.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Memoria simple por análisis (suficiente para la demo).
STORE: dict[str, dict] = {}


def ai_enabled() -> bool:
    """Hay IA real (clave configurada y sin MOCK=1)."""
    return not FORCE_MOCK and bool(os.getenv("ANTHROPIC_API_KEY"))


def _get(analysis_id: str) -> dict:
    item = STORE.get(analysis_id)
    if item and time.time() - item["created_at"] > ANALYSIS_TTL_SECONDS:
        STORE.pop(analysis_id, None)
        item = None
    if not item:
        raise HTTPException(404, "Análisis no encontrado o expirado. Vuelve a subir el contrato.")
    return item


def _real_or_mock(fn, *args):
    """Llama al agente real; si aún no existe, devuelve None para usar el mock."""
    if FORCE_MOCK:
        return None
    try:
        return fn(*args)
    except NotImplementedError:
        return None
    except BudgetExceeded:
        raise HTTPException(429, "Se alcanzó el límite de uso de IA de la demo. Intenta más tarde.")
    except Exception:  # error de la IA o de red: mensaje claro, detalle solo en el log de Render
        log.exception("Falló %s", getattr(fn, "__name__", fn))
        raise HTTPException(502, "La IA tuvo un problema al revisar esta parte. Vuelve a intentarlo en unos segundos.")


def _check_rate_limit(request: Request) -> None:
    # Render pone la IP real del usuario en X-Forwarded-For
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "?")).split(",")[0].strip()
    now, window = time.time(), _hits[ip]
    while window and now - window[0] > 3600:
        window.popleft()
    if len(window) >= RATE_LIMIT_PER_HOUR:
        raise HTTPException(429, "Llegaste al límite de contratos por hora en la demo. Intenta más tarde.")
    window.append(now)


@app.get("/health")
def health():
    # Solo dice si hay clave y qué modelo se usa; nunca muestra la clave.
    return {
        "status": "ok",
        "mock": FORCE_MOCK,
        "ai_key_configured": bool(os.getenv("ANTHROPIC_API_KEY")),
        "model": MODEL,
        "ai_spent_usd": spent_usd(),
        "ai_budget_usd": BUDGET_USD,
    }


@app.post("/extract")
async def extract(
    request: Request,
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
):
    if not file and not (text and text.strip()):
        raise HTTPException(400, "Sube un PDF o escribe el texto del contrato.")
    if text and len(text) > MAX_TEXT_CHARS:
        raise HTTPException(413, f"El texto es muy largo (máximo {MAX_TEXT_CHARS:,} caracteres).")
    pdf_bytes = await file.read() if file else None
    if pdf_bytes and len(pdf_bytes) > MAX_PDF_MB * 1024 * 1024:
        raise HTTPException(413, f"El PDF pesa más de {MAX_PDF_MB:g} MB.")
    _check_rate_limit(request)
    raw = text or ""
    if pdf_bytes:
        raw = (_real_or_mock(extract_text, pdf_bytes) or "")[:MAX_TEXT_CHARS]
    clauses = _real_or_mock(split_clauses, raw) if raw else None
    if not clauses:
        if ai_enabled():
            raise HTTPException(422, "No pudimos leer texto en ese PDF (¿es una foto o un escaneo?). Copia y pega el texto del contrato.")
        clauses = MOCK.clauses
    analysis_id = str(uuid.uuid4())
    now = time.time()
    for old_id, old in list(STORE.items()):
        if now - old["created_at"] > ANALYSIS_TTL_SECONDS:
            STORE.pop(old_id, None)
    if len(STORE) >= MAX_STORED:  # olvida el análisis más viejo
        STORE.pop(next(iter(STORE)))
    STORE[analysis_id] = {"created_at": now, "clauses": clauses, "pdf": pdf_bytes, "steps": [
        AgentStep(agent="detector", action=f"Dividió el contrato en {len(clauses)} cláusulas")
    ]}
    return {"analysis_id": analysis_id, "clauses": clauses}


@app.delete("/analysis/{analysis_id}", status_code=204)
def delete_analysis(analysis_id: str):
    """Elimina de la memoria del proceso el PDF, las cláusulas y los resultados del análisis."""
    if STORE.pop(analysis_id, None) is None:
        raise HTTPException(404, "Análisis no encontrado o ya eliminado.")
    return Response(status_code=204)


@app.post("/risks")
def risks(req: StepRequest):
    a = _get(req.analysis_id)
    out = _real_or_mock(detect_risks, a["clauses"], req.user_role)
    found, summary, score, steps, missing = out or (MOCK.risks, MOCK.summary, MOCK.score,
                                                    [s for s in MOCK.steps if s.agent == "detector"][1:], MOCK.missing)
    a.update(user_role=req.user_role, risks=found, summary=summary, score=score, missing=missing)
    a["steps"] += steps
    return {"summary": summary, "score": score, "risks": found, "missing": missing, "steps": steps}


@app.post("/market")
def market(req: StepRequest):
    a = _get(req.analysis_id)
    try:
        out = _real_or_mock(analyze_market, a["clauses"], req.user_role)
    except HTTPException as err:  # sin mercado el flujo sigue: el panel oculta la tarjeta
        if err.status_code != 502:
            raise
        out = (None, [AgentStep(agent="mercado", action="No encontró datos de mercado comparables")])
    result, steps = out or (MOCK.market, [s for s in MOCK.steps if s.agent == "mercado"])
    a["market"] = result
    a["steps"] += steps
    return {"market": result, "steps": steps}


@app.post("/negotiate")
def negotiate_step(req: StepRequest):
    a = _get(req.analysis_id)
    out = _real_or_mock(negotiate, a["clauses"], a.get("risks", []), a.get("market"), req.tone, a.get("missing", []))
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
        from app.agents.drafter import corrected_contract
        contract = corrected_contract(a["clauses"], accepted)
        package = NegotiationPackage(
            corrected_contract=contract,
            email_message="Asunto: Ajustes al contrato\n\nHola, gracias por la propuesta. Antes de firmar me gustaría ajustar algunas cláusulas para que el acuerdo sea claro y justo para ambos. Te comparto la versión con los cambios. Quedo atento a tus comentarios.",
            whatsapp_message="¡Hola! Ya revisé el contrato, gracias. Te propongo unos ajustes en pagos y entregas para que ambos estemos tranquilos. ¿Te mando la versión con cambios?",
        )
        steps = [AgentStep(agent="redactor", action=f"Integró {len(accepted)} cambios y redactó correo y WhatsApp")]
    a["package"] = package
    a["steps"] += steps
    return {"package": package, "steps": steps}


@app.post("/rehearse")
def rehearse_step(req: RehearseRequest):
    """Ensaya la negociación: objeciones probables de la otra parte y cómo responderlas."""
    a = _get(req.analysis_id)
    proposals = a.get("counterproposals", [])
    if req.accepted_clause_ids:
        proposals = [p for p in proposals if p.clause_id in req.accepted_clause_ids]
    out = _real_or_mock(rehearse, a["clauses"], proposals, req.tone, req.user_role)
    if out:
        objections, steps = out
    else:  # mock: objeciones de ejemplo de los cambios elegidos
        wanted = {p.clause_id for p in proposals}
        objections = [o for o in MOCK.rehearsal if o.clause_id in wanted] or MOCK.rehearsal
        steps = [AgentStep(agent="simulador", action=f"Simuló la respuesta del cliente: {len(objections)} objeciones probables")]
    a["rehearsal"] = objections
    a["steps"] += steps
    return {"objections": objections, "steps": steps}


@app.get("/analysis/{analysis_id}", response_model=AnalysisResult)
def analysis(analysis_id: str):
    a = _get(analysis_id)
    return AnalysisResult(
        analysis_id=analysis_id, summary=a.get("summary", ""), score=a.get("score", 0),
        clauses=a["clauses"], risks=a.get("risks", []),
        counterproposals=a.get("counterproposals", []), market=a.get("market"),
        missing=a.get("missing", []), rehearsal=a.get("rehearsal", []),
        package=a.get("package"), steps=a["steps"],
    )


@app.get("/evidence/{analysis_id}/{index}")
def get_evidence(analysis_id: str, index: int):
    """Prueba visual: recorte del documento donde aparece la cita del riesgo `index`, con su recuadro."""
    import base64

    a = _get(analysis_id)
    risks = a.get("risks", [])
    if not 0 <= index < len(risks):
        raise HTTPException(404, "Ese riesgo no existe.")
    risk = risks[index]
    pdf = a["pdf"] or text_to_pdf(a["clauses"])
    found = evidence(pdf, risk)
    if not found:
        return {"found": False, "quote": risk.quote, "page": None, "pages": None, "image": None}
    png, page, pages = found
    return {"found": True, "quote": risk.quote, "page": page, "pages": pages,
            "image": "data:image/png;base64," + base64.b64encode(png).decode()}


@app.get("/annotated/{analysis_id}")
def annotated(analysis_id: str):
    """Reporte PDF con los hallazgos de la revisión."""
    a = _get(analysis_id)
    report = review_pdf(a["clauses"], a.get("risks", []), a.get("user_role", ""))
    return Response(report, media_type="application/pdf",
                    headers={"Content-Disposition": 'attachment; filename="ContratoBlindado_Reporte_Revision.pdf"'})


@app.get("/download/{analysis_id}")
def download(analysis_id: str):
    """Contrato corregido en Word."""
    from docx import Document

    a = _get(analysis_id)
    if not a.get("package"):
        raise HTTPException(400, "Primero genera el contrato corregido (/draft).")
    doc = Document()
    from docx.shared import Pt, RGBColor
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(9)
    title = doc.sections[0].header.paragraphs[0].add_run("ContratoBlindado · Propuesta de revisión")
    title.font.color.rgb = RGBColor.from_string("AB1830")
    doc.add_heading("Borrador de contrato", level=1)
    doc.sections[0].footer.paragraphs[0].text = "Borrador editable · Requiere revisión antes de firmar"
    for paragraph in a["package"].corrected_contract.split("\n\n"):
        doc.add_paragraph(paragraph)
    buf = io.BytesIO()
    doc.save(buf)
    return Response(buf.getvalue(),
                    media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    headers={"Content-Disposition": 'attachment; filename="contrato_corregido.docx"'})
