import pymupdf as fitz

from app.models.schemas import Clause, Risk
from app.services.review_report import review_pdf


def test_short_fictional_contract_has_no_duplicate_page():
    text = "Estudio Neblina entregará una ilustración a Editorial Cometa."
    clause = Clause(id="c1", number="PRIMERA", text=text)
    risk = Risk(clause_id="c1", level="medio", category="alcance", title="Definir entregables", explanation="Falta detallar el formato.", quote=text)
    with fitz.open(stream=review_pdf([clause], [risk], "freelancer"), filetype="pdf") as report:
        assert len(report) == 1
        page_text = report[0].get_text(flags=fitz.TEXTFLAGS_TEXT & ~fitz.TEXT_PRESERVE_LIGATURES)
        assert page_text.count(text) == 1
        assert "Definir entregables" in page_text
