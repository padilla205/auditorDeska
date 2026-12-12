"""Responsable: chinaski (backend). Extrae el texto de un PDF y lo divide en cláusulas.

Sin IA (gratis y rápido):
- extract_text(): texto del PDF con PyMuPDF; quita encabezados/pies tipo "Página 1 de 3"
  y une palabras cortadas con guion al final de línea.
- split_clauses(): detecta encabezados de cláusula ("PRIMERA.", "DÉCIMA SEGUNDA.-",
  "CLÁUSULA 3.", "4)") y devuelve una Clause por cada una. El preámbulo (partes, declaraciones)
  y las firmas no son cláusulas. Si no encuentra encabezados, usa párrafos.
"""
import re

import pymupdf as fitz

from app.models.schemas import Clause

_UNITS = r"PRIMERA|SEGUNDA|TERCERA|CUARTA|QUINTA|SEXTA|S[ÉE]PTIMA|OCTAVA|NOVENA"
_ORDINAL = (
    rf"(?:(?:D[ÉE]CIMA|VIG[ÉE]SIMA|TRIG[ÉE]SIMA)(?:\s*(?:{_UNITS}))?"
    rf"|UND[ÉE]CIMA|DUOD[ÉE]CIMA|{_UNITS})"
)
# Encabezado al inicio de línea: "PRIMERA." / "CLÁUSULA SEGUNDA.-" / "DÉCIMA PRIMERA:"
_HEAD_WORD = re.compile(rf"^[ \t]*(?:CL[ÁA]USULA[ \t]+)?({_ORDINAL})[ \t]*(?:[.:\-–—]+|\n)[ \t]*", re.M | re.I)
# Numérico: "1." / "Cláusula 2.-" / "3)"
_HEAD_NUM = re.compile(r"^[ \t]*(?:CL[ÁA]USULA[ \t]+)?(\d{1,2})[ \t]*[.)\-:–][ \t]+(?=\S)", re.M | re.I)
# Donde terminan las cláusulas (cierre y firmas)
_END = re.compile(r"\n[ \t]*(?:LE[ÍI]DO\s+QUE\s+FUE|EN\s+TESTIMONIO|ENTERADAS\s+LAS\s+PARTES|FIRMAN\s+DE\s+CONFORMIDAD)", re.I)
_LIGATURES = {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi", "\ufb04": "ffl", "\u00ad": ""}
_PAGE_LINE = re.compile(r"^.*\bp[áa]gina\s+\d+(\s+de\s+\d+)?\b.*$|^\s*\d+\s*(/\s*\d+)?\s*$", re.M | re.I)


def extract_text(pdf_bytes: bytes) -> str:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception:
        return ""
    text = "\n".join(page.get_text("text", sort=True) for page in doc)
    text = _PAGE_LINE.sub("", text)
    text = re.sub(r"(\w)-\n(\w)", r"\1\2", text)   # palabras cortadas con guion
    for lig, plain in _LIGATURES.items():          # "ﬁ" -> "fi" (si no, las citas no coinciden)
        text = text.replace(lig, plain)
    return text.replace("\r", "").strip()


def _clean(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def _from_heads(text: str, pattern: re.Pattern) -> list[Clause]:
    heads = list(pattern.finditer(text))
    out = []
    for i, m in enumerate(heads):
        body = text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(text)]
        body = _clean(body)
        if body:
            out.append(Clause(id=f"c{len(out) + 1}", number=_clean(m.group(1)).upper(), text=body))
    return out


def split_clauses(text: str) -> list[Clause]:
    text = text.replace("\r", "")
    end = _END.search(text)
    body = text[: end.start()] if end else text

    for pattern in (_HEAD_WORD, _HEAD_NUM):
        clauses = _from_heads(body, pattern)
        if len(clauses) >= 2:
            return clauses

    # Sin encabezados (p. ej. el usuario describió su situación): un párrafo = una cláusula
    paragraphs = [_clean(p) for p in re.split(r"\n\s*\n", text)]
    paragraphs = [p for p in paragraphs if len(p) > 25] or [_clean(text)]
    return [Clause(id=f"c{i + 1}", number=None, text=p) for i, p in enumerate(paragraphs) if p]
