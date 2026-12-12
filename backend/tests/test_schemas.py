"""Si alguien cambia schemas.py sin actualizar el mock (o al revés), esto falla en el CI."""
import json
from pathlib import Path

from app.legal.loader import load_laws, to_reference
from app.models.schemas import AnalysisResult

ROOT = Path(__file__).resolve().parents[2]


def test_mock_matches_schema():
    AnalysisResult(**json.loads((ROOT / "backend" / "app" / "mock_response.json").read_text(encoding="utf-8")))


def test_mock_only_cites_real_laws():
    mock = json.loads((ROOT / "backend" / "app" / "mock_response.json").read_text(encoding="utf-8"))
    for item in mock["risks"] + mock["counterproposals"]:
        for ref in item["legal_basis"]:
            assert to_reference(ref["law_id"]) is not None, ref["law_id"]


def test_laws_have_official_source():
    for a in load_laws():
        assert a["url_oficial"].startswith("https://www.diputados.gob.mx/")
        assert a["texto_oficial"]
