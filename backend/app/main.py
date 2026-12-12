import uuid

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.models.schemas import AnalysisResult, Clause

app = FastAPI(title="ContratoBlindado API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalysisResult)
async def analyze(
    file: UploadFile | None = File(None),
    text: str | None = Form(None),
    user_role: str = Form("freelancer"),
    tone: str = Form("diplomatico"),
):
    # TODO (Persona 1): PDF -> texto -> cláusulas -> detect_risks -> negotiate
    content = text or (file.filename if file else "")
    return AnalysisResult(
        analysis_id=str(uuid.uuid4()),
        summary="Respuesta de ejemplo: aún no hay agentes conectados.",
        score=50,
        clauses=[Clause(id="c1", text=content or "(vacío)")],
        risks=[],
        counterproposals=[],
    )

# TODO (Persona 1): POST /draft que recibe las contrapropuestas aceptadas y llama a drafter.draft
