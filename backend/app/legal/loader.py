"""Base legal mexicana para los agentes.

Uso típico (gosum):
    from app.legal.loader import laws_for_prompt, LEGAL_TOOL, run_legal_tool, to_reference

- laws_for_prompt(): texto con todos los artículos para meterlo en el prompt.
- LEGAL_TOOL / run_legal_tool(): herramienta "buscar_ley" para que Claude la llame
  (tool use). Así el agente DECIDE qué ley consultar; eso suma en el criterio
  "los agentes hacen el trabajo".
- to_reference(law_id): convierte un id ("CCF-1843") en LegalReference para la respuesta.
  Si el id no existe devuelve None: así se evita citar leyes inventadas.
"""
import json
from functools import lru_cache
from pathlib import Path

from app.models.schemas import LegalReference

_PATH = Path(__file__).with_name("mx_laws.json")


@lru_cache
def load_laws() -> list[dict]:
    return json.loads(_PATH.read_text(encoding="utf-8"))["articulos"]


def by_category(categories: list[str] | None = None) -> list[dict]:
    laws = load_laws()
    if not categories:
        return laws
    wanted = set(categories)
    return [a for a in laws if wanted & set(a["aplica_a"])]


def laws_for_prompt(categories: list[str] | None = None) -> str:
    return "\n".join(
        f"[{a['id']}] {a['ley']}, art. {a['articulo']}: {a['resumen']}"
        for a in by_category(categories)
    )


def to_reference(law_id: str) -> LegalReference | None:
    for a in load_laws():
        if a["id"] == law_id:
            return LegalReference(
                law_id=a["id"], law=a["ley"], article=a["articulo"],
                summary=a["resumen"], url=a["url_oficial"],
            )
    return None


CATEGORIES = sorted({c for a in load_laws() for c in a["aplica_a"]})

LEGAL_TOOL = {
    "name": "buscar_ley",
    "description": (
        "Busca artículos de leyes mexicanas vigentes (Código Civil Federal, Ley Federal del "
        "Derecho de Autor, Ley Federal del Trabajo, LFPC, Código de Comercio, LFPDPPP) "
        "por categoría de cláusula. Devuelve id, texto oficial y resumen. Cita solo ids devueltos aquí."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "categoria": {"type": "string", "enum": CATEGORIES},
        },
        "required": ["categoria"],
    },
}


def run_legal_tool(categoria: str) -> str:
    return json.dumps(
        [
            {"id": a["id"], "ley": a["ley"], "articulo": a["articulo"],
             "texto_oficial": a["texto_oficial"], "resumen": a["resumen"]}
            for a in by_category([categoria])
        ],
        ensure_ascii=False,
    )
