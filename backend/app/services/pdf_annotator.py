"""Responsable: chinaski. Enmarca en rojo las cláusulas peligrosas dentro del PDF.

- annotate(pdf_bytes, risks): usa el PDF original que subió el usuario.
- text_to_pdf(clauses): si el usuario pegó texto, primero genera un PDF con las cláusulas.

Cada riesgo se busca por su `quote` exacta (page.search_for). Se dibuja un recuadro
del color del nivel y una nota con el título y la ley que lo fundamenta.
"""
import pymupdf as fitz

from app.models.schemas import Clause, Risk

COLORS = {  # RGB 0-1
    "alto": (0.86, 0.08, 0.08),    # rojo
    "medio": (0.95, 0.5, 0.0),     # naranja
    "bajo": (0.9, 0.75, 0.0),      # amarillo
}


def text_to_pdf(clauses: list[Clause], title: str = "Contrato analizado") -> bytes:
    from html import escape
    from io import BytesIO

    html = f"<h2>{escape(title)}</h2>" + "".join(
        f"<p><b>{escape(c.number)}.</b> {escape(c.text)}</p>" if c.number else f"<p>{escape(c.text)}</p>"
        for c in clauses
    )
    story = fitz.Story(html=html, user_css="body{font-family:sans-serif;font-size:10.5pt} p{margin-bottom:8pt}")
    mediabox = fitz.paper_rect("a4")
    where = mediabox + (56, 56, -56, -56)
    out = BytesIO()
    writer = fitz.DocumentWriter(out)
    more = True
    while more:
        device = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(device)
        writer.end_page()
    writer.close()
    return out.getvalue()


def _find_box(page, quote: str):
    """Rectángulo que cubre la cita en la página, o None. search_for falla con citas largas que cruzan
    líneas: probamos completa y luego el inicio."""
    quads = page.search_for(quote, quads=True) or page.search_for(quote[:60], quads=True)
    if not quads:
        return None
    box = quads[0].rect
    for q in quads[1:]:
        box |= q.rect
    return box + (-4, -1, 4, 1)


def _draw(page, box, risk: Risk) -> None:
    frame = page.add_rect_annot(box)
    frame.set_colors(stroke=COLORS.get(risk.level.value, COLORS["alto"]))
    frame.set_border(width=2)
    laws = ", ".join(f"{r.law} art. {r.article}" for r in risk.legal_basis)
    frame.set_info(title=f"Riesgo {risk.level.value}", content=f"{risk.title}\n{risk.explanation}\n{laws}")
    frame.update()


def annotate(pdf_bytes: bytes, risks: list[Risk]) -> tuple[bytes, list[str]]:
    """Devuelve (pdf_marcado, ids de riesgos cuya cita no se encontró)."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    not_found = []
    for risk in risks:
        for page in doc:
            box = _find_box(page, risk.quote)
            if box:
                _draw(page, box, risk)
                break
        else:
            not_found.append(risk.clause_id)
    return doc.tobytes(), not_found


def evidence(pdf_bytes: bytes, risk: Risk, dpi: int = 144) -> tuple[bytes, int, int] | None:
    """Recorte PNG de la página donde aparece la cita, con su recuadro de color.
    Sirve para que el usuario compruebe que el contrato sí lo dice. Devuelve (png, página, total) o None."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    for page in doc:
        box = _find_box(page, risk.quote)
        if not box:
            continue
        _draw(page, box, risk)
        clip = fitz.Rect(page.rect.x0 + 24, box.y0 - 46, page.rect.x1 - 24, box.y1 + 46) & page.rect
        pix = page.get_pixmap(dpi=dpi, clip=clip, annots=True)
        return pix.tobytes("png"), page.number + 1, len(doc)
    return None
