"""Formatos compartidos entre agentes, backend y panel.

TODOS usan estos modelos. Si cambias algo, avisa al equipo y actualiza docs/API.md
y backend/app/mock_response.json en el mismo PR (el test tests/test_schemas.py lo revisa).
"""
from enum import Enum

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    alto = "alto"        # recuadro ROJO: abusiva, ilegal o muy desfavorable
    medio = "medio"      # recuadro naranja: ambigua o mejorable
    bajo = "bajo"        # recuadro amarillo: detalle menor


class LegalReference(BaseModel):
    """Artículo de ley mexicana. Debe existir en backend/app/legal/mx_laws.json."""
    law_id: str                  # id en mx_laws.json, ej. "CCF-1843"
    law: str                     # "Código Civil Federal"
    article: str                 # "1843"
    summary: str                 # qué dice, en lenguaje sencillo
    url: str


class Clause(BaseModel):
    id: str                      # "c1", "c2", ...
    number: str | None = None    # numeración original, ej. "TERCERA"
    text: str


class Risk(BaseModel):
    clause_id: str
    level: RiskLevel
    category: str                # ver categorías en docs/LEYES_MX.md
    title: str                   # ej. "Pago sujeto a tu aprobación"
    explanation: str             # por qué perjudica al usuario, sin tecnicismos
    quote: str                   # fragmento EXACTO del contrato (se enmarca en rojo)
    legal_basis: list[LegalReference] = Field(default_factory=list)
    possibly_void: bool = False  # la ley la declara nula o "no puesta"


class Counterproposal(BaseModel):
    clause_id: str
    original: str
    proposed: str                # redacción nueva de la cláusula
    rationale: str               # argumento para defenderla con el cliente
    legal_basis: list[LegalReference] = Field(default_factory=list)


class MarketVerdict(str, Enum):
    bajo = "bajo"                # te están pagando menos de lo normal
    justo = "justo"
    alto = "alto"


class MarketAnalysis(BaseModel):
    """Comparación del contrato contra el mercado mexicano."""
    service_type: str            # ej. "Desarrollo de app móvil"
    offered_price: float | None = None
    currency: str = "MXN"
    market_min: float | None = None
    market_max: float | None = None
    verdict: MarketVerdict | None = None
    typical_terms: list[str] = Field(default_factory=list)   # ej. "Anticipo 30-50%"
    notes: str = ""
    sources: list[str] = Field(default_factory=list)          # URLs o "tarifas_mx.json"


class NegotiationPackage(BaseModel):
    corrected_contract: str
    email_message: str
    whatsapp_message: str


class AgentStep(BaseModel):
    """Bitácora para mostrar en el panel qué hizo cada agente (cuenta para el jurado)."""
    agent: str                   # "detector" | "mercado" | "negociador" | "redactor"
    action: str                  # ej. "Consultó CCF-1843 (cláusula penal)"


# ---------- Peticiones ----------

class StepRequest(BaseModel):
    analysis_id: str
    user_role: str = "freelancer"   # freelancer | agencia | pyme | arrendatario
    tone: str = "diplomatico"       # diplomatico | firme


class DraftRequest(BaseModel):
    analysis_id: str
    accepted_clause_ids: list[str]
    tone: str = "diplomatico"


# ---------- Respuesta completa ----------

class AnalysisResult(BaseModel):
    analysis_id: str
    summary: str
    score: int                      # 0-100, más alto = más seguro firmar
    clauses: list[Clause]
    risks: list[Risk]
    counterproposals: list[Counterproposal]
    market: MarketAnalysis | None = None
    package: NegotiationPackage | None = None
    steps: list[AgentStep] = Field(default_factory=list)
