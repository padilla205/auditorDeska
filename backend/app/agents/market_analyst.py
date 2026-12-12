"""Responsable: gosum (implementado con chinaski). Agente de Mercado.

El agente usa la herramienta `consultar_tarifas` (app/market/tarifas_mx.json, con fuente) para
identificar el servicio y las condiciones usuales en México. Los rangos y el veredicto NO los
inventa la IA: se calculan aquí a partir de la tabla. Si no hay precio (ej. una renta),
solo compara condiciones.
"""
import json
from functools import lru_cache
from pathlib import Path

from app.agents._common import clauses_block, prompt, require_ai, run_agent, step
from app.models.schemas import AgentStep, Clause, MarketAnalysis, MarketVerdict

_PATH = Path(__file__).resolve().parent.parent / "market" / "tarifas_mx.json"

TARIFF_TOOL = {
    "name": "consultar_tarifas",
    "description": "Rangos de precio de referencia en México (MXN) por tipo de servicio, con su fuente, "
                   "y condiciones usuales en contratos de servicios. Úsala antes de responder.",
    "input_schema": {"type": "object", "properties": {}},
}


@lru_cache
def tariffs() -> dict:
    return json.loads(_PATH.read_text(encoding="utf-8"))


def consultar_tarifas() -> str:
    return json.dumps(tariffs(), ensure_ascii=False)


def money(n: float) -> str:
    return f"${n:,.0f}"


def analyze_market(clauses: list[Clause], user_role: str) -> tuple[MarketAnalysis, list[AgentStep]]:
    require_ai()
    steps: list[AgentStep] = []
    services = {s["id"]: s for s in tariffs()["servicios"]}

    def on_tool(name, args, out):
        if steps:  # si consulta dos veces, se anota una sola
            return
        steps.append(step("mercado", f"Consultó {len(services)} tarifas de referencia del mercado mexicano"))

    def validate(data: dict) -> MarketAnalysis:
        price = data.get("offered_price")
        try:
            price = float(price) if price not in (None, "", "null") else None
        except (TypeError, ValueError):
            price = None
        ref = services.get(data.get("tarifa_id") or "")
        terms = [str(t) for t in (data.get("typical_terms") or [])][:4]
        result = MarketAnalysis(
            service_type=str(data.get("service_type") or (ref or {}).get("servicio") or "Servicio"),
            offered_price=price, currency=str(data.get("currency") or "MXN"),
            typical_terms=terms, notes=str(data.get("notes") or ""),
        )
        if ref:
            result.market_min, result.market_max = float(ref["min"]), float(ref["max"])
            result.sources = [ref["fuente"]]
            if price is not None and ref.get("unidad") == "proyecto":
                if price < ref["min"] * 0.9:
                    result.verdict = MarketVerdict.bajo
                elif price > ref["max"] * 1.1:
                    result.verdict = MarketVerdict.alto
                else:
                    result.verdict = MarketVerdict.justo
        return result

    result = run_agent(
        system=prompt("market_analyst", user_role=user_role),
        user=f"Contrato:\n\n{clauses_block(clauses)}",
        tools=[TARIFF_TOOL], handlers={"consultar_tarifas": consultar_tarifas}, on_tool=on_tool,
        validate=validate, max_tokens=1500,
    )
    if result.offered_price is not None and result.market_min is not None:
        steps.append(step("mercado", f"Comparó {money(result.offered_price)} {result.currency} con el rango de "
                                     f"{result.service_type.lower()} ({money(result.market_min)}-{money(result.market_max)})"))
    else:
        steps.append(step("mercado", f"Comparó las condiciones con lo usual en México ({len(result.typical_terms)} faltantes)"))
    return result, steps
