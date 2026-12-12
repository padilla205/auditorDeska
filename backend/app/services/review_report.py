"""Informe de revisión con el texto de las cláusulas y la evidencia original."""
from collections import Counter
from html import escape
from io import BytesIO

import pymupdf as fitz

from app.models.schemas import Clause, Risk

LEVELS = {
    "alto": ("#ab1830", "#faeef0"),
    "medio": ("#a74c08", "#fcf2e7"),
    "bajo": ("#795913", "#f9f4e5"),
}
CONTEXT = {
    "freelancer": "Prestación de servicios",
    "agencia": "Servicios de agencia",
    "pyme": "Acuerdo comercial",
    "arrendatario": "Arrendamiento",
}
CSS = """
body { font-family: sans-serif; font-size: 10pt; color: #202127; }
h1 { font-family: serif; font-size: 27pt; margin: 5pt 0; }
h2 { font-size: 13pt; margin-bottom: 3pt; }
p { margin: 0 0 5pt; }
.meta { color: #5b5d64; font-size: 8pt; }
.eyebrow { color: #ab1830; font-weight: bold; font-size: 8pt; }
table { width: 100%; table-layout: fixed; border-spacing: 0; margin: 12pt 0; }
td { width: 33%; padding: 9pt; }
.count { font-family: serif; font-size: 22pt; }
.clause { border: 1pt solid #ddd8d4; padding: 9pt 12pt; margin: 8pt 0; }
.title { font-weight: bold; }
"""


def review_pdf(clauses: list[Clause], risks: list[Risk], role: str, original: bytes) -> bytes:
    counts = Counter(r.level.value for r in risks)
    stats = "".join(
        f'<td style="background-color:{wash};color:{ink}"><span class="count">{counts[level]}</span>'
        f'<br>RIESGO {level.upper()}</td>'
        for level, (ink, wash) in LEVELS.items()
    )
    by_clause = {}
    for risk in risks:
        by_clause.setdefault(risk.clause_id, []).append(risk)
    cards = []
    for clause in clauses:
        for risk in by_clause.get(clause.id, []):
            level = risk.level.value
            ink, _ = LEVELS[level]
            label = escape(clause.number or clause.id)
            title = escape(risk.title)
            quote = escape(clause.text)
            cards.append(
                f'<div class="clause" style="border-left:4pt solid {ink}">'
                f'<p class="meta">CLÁUSULA {label} · <span style="color:{ink}">'
                f'RIESGO {level.upper()}</span></p><p class="title">{title}</p><p>{quote}</p></div>'
            )
    context = CONTEXT.get(role, "Contrato")
    findings = "".join(cards) or "<p>Esta revisión no registró cláusulas señaladas.</p>"
    html = (
        f'<p class="eyebrow">REVISIÓN DEL DOCUMENTO · {context.upper()}</p>'
        '<h1>Contrato analizado</h1><p>Resumen visual de las cláusulas señaladas.</p>'
        f'<table><tr>{stats}</tr></table><p class="meta">Se analizaron {len(clauses)} cláusulas.</p>'
        '<h2>Cláusulas observadas</h2><p class="meta">Texto extraído del documento analizado.</p>'
        f'{findings}<h2>Documento marcado</h2><p>Consulta el anexo para ver las marcas en contexto.</p>'
    )
    story = fitz.Story(html=html, user_css=CSS)
    page_box = fitz.paper_rect("a4")
    content_box = page_box + (48, 112, -48, -66)
    out = BytesIO()
    writer = fitz.DocumentWriter(out)
    more = True
    while more:
        device = writer.begin_page(page_box)
        more, _ = story.place(content_box)
        story.draw(device)
        writer.end_page()
    writer.close()
    red = (0.67, 0.09, 0.19)
    line = (0.85, 0.83, 0.81)
    with fitz.open(stream=out.getvalue(), filetype="pdf") as report:
        for index, page in enumerate(report, start=1):
            page.insert_text((48, 67), "ContratoBlindado", fontname="hebo", fontsize=11)
            page.insert_text((48, 81), "Revisión informativa de contratos", fontsize=8)
            page.insert_text((432, 67), "REPORTE DE REVISIÓN", fontsize=8, color=red)
            page.draw_line((48, 95), (547, 95), color=line)
            page.draw_line((48, 792), (547, 792), color=line)
            page.insert_text((48, 805), "Herramienta de apoyo. No sustituye la asesoría de un abogado.", fontsize=7)
            page.insert_text((536, 805), str(index), fontsize=7)
        with fitz.open(stream=original, filetype="pdf") as annex:
            report.insert_pdf(annex)
        return report.tobytes(garbage=3, deflate=True)
