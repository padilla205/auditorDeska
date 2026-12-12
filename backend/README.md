# Backend: API y agentes

FastAPI en Render: https://contratoblindado-api.onrender.com ([documentación interactiva](https://contratoblindado-api.onrender.com/docs)).

```
POST /extract → /risks → /market → /negotiate → (el usuario elige cambios) → /draft → /download (Word) · /annotated (PDF)
                                                                          ↘ /rehearse (ensayo de negociación)
GET /evidence/{id}/{i}   recorte del PDF con la cláusula enmarcada ("Ver en el contrato")
DELETE /analysis/{id}    borra el análisis de la memoria (también expira a los 30 min)
```

| Carpeta | Qué hay |
|---|---|
| `app/main.py` | Endpoints, memoria por `analysis_id`, límites de uso y de gasto |
| `app/agents/` | Detector de Riesgos, Mercado, Negociador, Redactor y Simulador; `_common.py` tiene el ciclo de herramientas |
| `app/prompts/` | Prompt de cada agente |
| `app/legal/` | `mx_laws.json` (39 artículos oficiales), herramienta `buscar_ley` y verificador de fuentes |
| `app/market/` | `tarifas_mx.json`: rangos de referencia con fuente (herramienta `consultar_tarifas`) |
| `app/services/` | Lectura del PDF, recuadros y recortes del PDF, y `llm.py` (único punto para llamar a Claude) |
| `tests/` | 19 pruebas; las de agentes usan una IA simulada y no gastan |

Correr en local: `pip install -r requirements.txt && cp .env.example .env && uvicorn app.main:app --reload`.
Sin `ANTHROPIC_API_KEY` (o con `MOCK=1`) responde con datos de ejemplo. Formatos completos en [docs/API.md](../docs/API.md).
