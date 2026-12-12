"""Responsable: gosum. Agente Detector de Riesgos.

Entrada: cláusulas del contrato y el rol del usuario (freelancer, pyme, arrendatario...).
Salida: riesgos con nivel, cita EXACTA (para enmarcarla en rojo) y fundamento legal mexicano.

Cómo hacerlo (ver PLAN.md):
0. Llama a Claude SIEMPRE con app.services.llm.create_message() (cuenta el presupuesto y
   limita tokens) y corta el ciclo de herramientas en MAX_TOOL_TURNS vueltas.
1. Prompt en app/prompts/risk_detector.md.
2. Dale a Claude la herramienta app.legal.loader.LEGAL_TOOL ("buscar_ley") y responde sus
   llamadas con run_legal_tool(). Que el agente decida qué leyes consultar.
3. Pide la respuesta final en JSON y conviértela a list[Risk]. Para legal_basis usa
   to_reference(law_id) y DESCARTA ids que no existan (nunca inventar leyes).
4. Verifica que cada quote aparezca tal cual en el texto de la cláusula; si no, recórtala.
5. Agrega AgentStep(agent="detector", action="Consultó CCF-1843 ...") por cada consulta.
"""
from app.models.schemas import AgentStep, Clause, Risk


def detect_risks(
    clauses: list[Clause], user_role: str
) -> tuple[list[Risk], str, int, list[AgentStep]]:
    """Devuelve (riesgos, resumen, puntaje 0-100, pasos)."""
    raise NotImplementedError
