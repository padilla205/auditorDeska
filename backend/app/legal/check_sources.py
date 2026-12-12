"""Check that cited law articles still appear in the official PDF sources.

Run from backend/: python -m app.legal.check_sources
This is a drift alarm, not a legal update: it never overwrites reviewed legal data.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from pypdf import PdfReader

DATA_PATH = Path(__file__).with_name("mx_laws.json")
ALLOWED_HOSTS = {"www.diputados.gob.mx", "portalhcd.diputados.gob.mx"}
MAX_PDF_BYTES = 30 * 1024 * 1024

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="exit nonzero if a source is stale or unverifiable")
    args = parser.parse_args()
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    groups = defaultdict(list)
    for article in payload["articulos"]:
        groups[article["url_oficial"]].append(article)
    failures = 0
    print(f"Revisión de fuentes legales: {datetime.now(timezone.utc).date().isoformat()} UTC")
    for url, articles in sorted(groups.items()):
        parsed = urlparse(url)
        if parsed.hostname not in ALLOWED_HOSTS or parsed.scheme != "https":
            print(f"ERROR URL no permitida: {url}")
            failures += 1
            continue
        try:
            request = Request(url, headers={"User-Agent": "ContratoBlindado-legal-source-check/1.0"})
            with urlopen(request, timeout=25) as response:
                if response.status != 200:
                    raise ValueError(f"HTTP {response.status}")
                pdf_bytes = response.read(MAX_PDF_BYTES + 1)
            if len(pdf_bytes) > MAX_PDF_BYTES or not pdf_bytes.startswith(b"%PDF"):
                raise ValueError("la respuesta no es un PDF válido o supera 30 MB")
            reader = PdfReader(BytesIO(pdf_bytes))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            date_match = re.search(r"(?:[UÚ]ltima\s+Reforma\s+DOF|Nueva\s+Ley[^\n]{0,100}?DOF\s+|DOF:\s*)(\d{2}-\d{2}-\d{4})", text, re.I)
            source_date = date_match.group(1) if date_match else "fecha no detectada"
            expected_dates = {a.get("ultima_reforma_dof") for a in articles if a.get("ultima_reforma_dof")}
            stale = bool(date_match and expected_dates and source_date not in expected_dates)
            missing = [a["id"] for a in articles if not re.search(rf"\bart[ií]culo\s+{re.escape(str(a['articulo']))}(?=\s|[.\-°º]|$)", text, re.I)]
            print(f"{url}\n  PDF: OK ({len(reader.pages)} páginas), reforma detectada: {source_date}")
            if stale:
                print(f"  AVISO: metadata local dice {', '.join(sorted(expected_dates))}; requiere revisión manual")
            if missing:
                print(f"  AVISO: encabezados de artículos no encontrados: {', '.join(missing)}")
            if args.strict and (stale or missing or not date_match):
                failures += 1
        except Exception as exc:
            print(f"ERROR no se pudo verificar {url}: {exc}")
            failures += 1
    print("Aviso: una coincidencia confirma que la referencia está en el PDF, no que aplique al caso.")
    print("Los cambios detectados requieren validación humana antes de editar mx_laws.json.")
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())
