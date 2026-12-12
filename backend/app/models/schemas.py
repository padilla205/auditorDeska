"""Formatos compartidos entre agentes, backend y frontend.

TODOS usan estos modelos. Si cambias algo, avisa al equipo y actualiza docs/API.md.
"""
from enum import Enum
from pydantic import BaseModel


class RiskLevel(str, Enum):
    alto = "alto"        # rojo: abusiva o muy desfavorable
    medio = "medio"      # naranja: ambigua o mejorable
    bajo = "bajo"        # amarillo: detalle menor


class Clause(BaseModel):
    id: str              # "c1", "c2", ...
    number: str | None = None   # numeración original, ej. "Cláusula 5ª"
    text: str


class Risk(BaseModel):
    clause_id: str
    level: RiskLevel
    category: str        # ej. "propiedad_intelectual", "pagos", "penalizaciones", "terminacion"
    explanation: str     # en lenguaje sencillo, por qué perjudica al usuario
    quote: str           # fragmento exacto que se resalta en rojo


class Counterproposal(BaseModel):
    clause_id: str
    original: str
    proposed: str        # redacción nueva de la cláusula
    rationale: str       # argumento para defenderla con el cliente


class NegotiationPackage(BaseModel):
    corrected_contract: str
    email_message: str
    whatsapp_message: str


class AnalyzeRequest(BaseModel):
    text: str | None = None           # texto pegado o descripción de la situación
    user_role: str = "freelancer"     # freelancer | agencia | pyme | arrendatario
    tone: str = "diplomatico"         # diplomatico | firme


class AnalysisResult(BaseModel):
    analysis_id: str
    summary: str
    score: int                        # 0-100, más alto = más seguro firmar
    clauses: list[Clause]
    risks: list[Risk]
    counterproposals: list[Counterproposal]
    package: NegotiationPackage | None = None
