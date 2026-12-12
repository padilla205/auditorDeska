"""Responsable: Persona 1 (backend). Extrae el texto de un PDF y lo divide en cláusulas."""
from app.models.schemas import Clause


def extract_text(pdf_bytes: bytes) -> str:
    raise NotImplementedError


def split_clauses(text: str) -> list[Clause]:
    raise NotImplementedError
