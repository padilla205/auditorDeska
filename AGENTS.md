# AGENTS.md: contexto para asistentes de IA

Este archivo es para la IA de cada integrante (Claude Code, Codex, Cursor, Copilot, Gemini…).
Léelo completo antes de cambiar código. Responde y escribe la interfaz en **español**.

## Qué es el proyecto

**ContratoBlindado**: auditor y negociador de contratos para freelancers y PyMEs **con leyes mexicanas**,
hecho como **panel para Deska** en el Deskathon (tema "Agentes para todos").

El usuario arrastra el PDF de un contrato (o describe su situación) y 4 agentes de IA:
1. 🔍 **Detector de Riesgos**: encuentra cláusulas abusivas, las **enmarca en rojo, naranja o amarillo** y cita el artículo de ley mexicana.
2. 📊 **Mercado**: compara el precio y las condiciones con lo normal en México.
3. 🤝 **Negociador**: redacta la cláusula alternativa exacta y el argumento legal.
4. ✍️ **Redactor**: arma el contrato corregido (Word), el PDF marcado y el correo y WhatsApp diplomáticos.

- Demo en vivo (panel): https://auditordeska-panel.vercel.app/
- Backend: https://contratoblindado-api.onrender.com (`/health`, `/docs`)
- Repo: https://github.com/padilla205/auditorDeska

## ⏰ Fecha límite y cómo nos califican

**Entrega: sábado 12 de diciembre de 2026, 12:00 p.m. hora de México.** El jurado solo ve **un video de 2 minutos o menos y el repo**.
Prioriza lo que se ve en la demo. No agregues funciones nuevas después de las 9:00 del sábado.

| Criterio | Pts | Implicación para el código |
|---|---|---|
| Resultado de punta a punta | 30 | El flujo completo nunca se debe romper |
| Los agentes hacen el trabajo | 25 | Los agentes usan herramientas (`buscar_ley`) y registran `steps` que el panel muestra |
| Para el consumidor | 20 | Español sencillo, sin tecnicismos ni jerga legal |
| Originalidad | 15 | Leyes mexicanas reales, PDF marcado, comparación de mercado |
| Video y descripción | 10 | |
| Extra: panel en Deska | +7 | `panel/` debe cumplir las reglas de Deska (abajo) |

## Equipo y propiedad de archivos

Cada quien trabaja en **su rama** y toca **solo sus archivos**. Abre un PR hacia `develop`, nunca a `main`.

| Persona | Rama | Archivos |
|---|---|---|
| chinaski | `chinaski/backend` | `backend/app/main.py`, `backend/app/services/`, `backend/app/agents/drafter.py`, `render.yaml` |
| gosum | `gosum/agents` | `backend/app/agents/risk_detector.py`, `market_analyst.py`, `negotiator.py`, `backend/app/prompts/` |
| alanem | `alanem/frontend` | `panel/`, `docs/ESTUDIO_MERCADO.md` |

**Archivos compartidos** (cámbialos solo si el usuario lo pide, y avisa en el grupo):
`backend/app/models/schemas.py`, `docs/API.md`, `backend/app/mock_response.json`, `backend/app/legal/mx_laws.json`.
Si cambias un formato, actualiza los tres primeros en el mismo commit (`tests/test_schemas.py` lo revisa).

## Arquitectura

```
panel/ (HTML+JS estático, Vercel y Deska) ──fetch──► backend/ (FastAPI en Render) ──► Claude Haiku 5.5
  /extract → /risks → /market → /negotiate → (usuario acepta) → /draft → /annotated (PDF rojo) · /download (docx)
```

- `backend/app/main.py`: endpoints paso a paso, memoria por `analysis_id`, límites de uso.
- **Agentes reales (ya implementados):** `risk_detector`, `market_analyst`, `negotiator` y `drafter` usan Claude con herramientas (`buscar_ley`, `consultar_tarifas`) a través de `app/agents/_common.py` (`run_agent`: ciclo de herramientas, JSON y un reintento). `pdf_extractor.py` lee el PDF y divide cláusulas sin IA.
- **Modo mock:** sin `ANTHROPIC_API_KEY` o con `MOCK=1`, los agentes lanzan `NotImplementedError` y el endpoint responde con `backend/app/mock_response.json`. Así el CI y quien no tenga clave pueden trabajar. Las pruebas de agentes (`tests/test_agents.py`) usan una IA simulada: no gastan.
- `backend/app/legal/mx_laws.json`: **39 artículos** con texto oficial de diputados.gob.mx (CCF, LFDA, LFT, LFPC, CCom, LFPDPPP). `loader.py` expone `LEGAL_TOOL`, `run_legal_tool()`, `to_reference()` y `laws_for_prompt()`.
- `backend/app/market/tarifas_mx.json`: rangos de precio de referencia con fuente.
- `backend/app/services/pdf_annotator.py`: dibuja los recuadros de color en el PDF (ya funciona).
- `backend/app/services/llm.py`: **único** punto para llamar a Claude (`create_message()`).
- Formatos: `docs/API.md` y `backend/app/models/schemas.py`.

## Reglas obligatorias

### IA, costos y claves
- Llama a Claude **solo con `create_message()`** de `app/services/llm.py`, nunca `get_client()` ni `Anthropic()` directo: cuenta el gasto (`BUDGET_USD`), limita tokens y corta al llegar al presupuesto.
- Modelo: **`claude-haiku-5-5`** (variable `CLAUDE_MODEL`). No lo cambies en el código.
- Ciclos de herramientas: máximo `MAX_TOOL_TURNS` (6) vueltas.
- **Nunca** escribas, imprimas, subas ni pidas la `ANTHROPIC_API_KEY`. `.env` está en `.gitignore`. La clave del proyecto es solo para el backend y la administra chinaski; para probar en local, cada quien usa su propia clave o el modo mock.

### Leyes (no inventar)
- Cita **solo** ids que existan en `mx_laws.json` (ej. `CCF-1843`) y valídalos con `to_reference()`. Si devuelve `None`, descarta la cita.
- No agregues artículos de memoria: solo copiados del PDF oficial de diputados.gob.mx.
- `quote` debe ser texto **exacto** del contrato (de eso dependen los recuadros rojos).
- Matiz legal: en obra por encargo (LFDA art. 83) ceder el código al cliente es **normal**; lo abusivo es cederlo antes de cobrar, sin plazo o incluyendo material preexistente.
- Siempre visible: "Herramienta de apoyo. No sustituye la asesoría de un abogado."

### Panel de Deska (`panel/`)
Un panel de Deska es una **carpeta estática** con `panel.json`. Por eso:
- **Sin frameworks, sin build, sin npm:** solo HTML, CSS y JS (módulos ES).
- **Nada externo:** sin CDN, Google Fonts ni librerías de internet (Deska las bloquea por CSP). Usa fuentes del sistema.
- Sin `eval`, `alert`, `confirm`, popups ni iframes.
- Descargas con `deska.files.save`, links con `deska.openUrl` y copiar con `deska.clipboard.write` (ya están en `app.js` con alternativa para navegador normal).
- El backend debe ser https y su host debe estar en `network` de `panel.json`. La URL está en `panel/config.js`.
- No cambies los `id` del HTML ni las llamadas a la API sin actualizar `app.js`.
- Escapa siempre el texto de la API con `esc()` antes de meterlo en `innerHTML`.
- **Sin `style=""` en el HTML ni dentro de `innerHTML`** (la CSP lo bloquea): usa clases, `data-*` y `el.style.setProperty()` desde JS.
- Diseño: secciones redondeadas (`.section`), tipografía Montserrat incluida en `panel/fonts/` (OFL, no uses Google Fonts) y lo peligroso enmarcado en rojo. Textos cortos. **Sin emojis**: usa los íconos SVG de `panel/icons.js` (`icon("nombre")`). Movimiento según `better-motion`: entradas escalonadas de 100 ms solo al cambiar de pantalla, botón presionado a 0.96 y todo detrás de `prefers-reduced-motion`.
- `panel/web-modal.js` (adaptado de PrettyModal, MIT) anima el cuadro del artículo de ley **solo en la web**: carga GSAP desde `panel/vendor/` cuando no está en Deska. En Deska, el botón de ley abre la ley oficial. No cargues GSAP dentro de Deska.
- Las cláusulas de riesgo alto llevan **recuadro rojo** y conviene que tengan también una etiqueta de texto (no solo color).

### Git
- Trabaja en tu rama, haz commits pequeños y abre un PR a `develop`. `main` es solo para la versión final.
- Antes de un PR: `cd backend && pytest` (debe pasar). Para el panel, pruébalo en el navegador.
- No subas `.env`, claves, `node_modules`, `.venv` ni `__pycache__`.

## Cómo correr y probar

```bash
# Backend
cd backend && python -m venv .venv && source .venv/bin/activate   # fish: source .venv/bin/activate.fish
pip install -r requirements.txt
cp .env.example .env            # tu propia ANTHROPIC_API_KEY, o MOCK=1
uvicorn app.main:app --reload   # http://localhost:8000/docs
pytest                          # 18 pruebas

# Panel (usa http://localhost:8000 automáticamente)
cd panel && python -m http.server 5173   # http://localhost:5173
```

Contratos de prueba con cláusulas abusivas: `samples/contrato_desarrollo_app.txt`, `contrato_arrendamiento.txt`, `contrato_proveedor.txt`.

## Cómo implementar un agente (gosum, chinaski)

1. Lee el docstring del archivo del agente y su prompt en `backend/app/prompts/`.
2. Usa `create_message(system=..., messages=[...], tools=[LEGAL_TOOL])`. Si `stop_reason == "tool_use"`, ejecuta `run_legal_tool(**input)`, devuelve un `tool_result` y repite (máximo `MAX_TOOL_TURNS`).
3. Pide la respuesta final en JSON, valídala con los modelos de `schemas.py` y reintenta una vez si falla.
4. Agrega un `AgentStep(agent=..., action=...)` por cada acción relevante: el panel lo muestra y suma puntos.
5. Prueba con los 3 contratos de `samples/` desde http://localhost:8000/docs.

## Documentos del repo
- `docs/PLAN.md`: cronograma hasta la entrega, tareas por persona, guion del video y checklist de entrega.
- `CONTRIBUTING.md`: flujo de git.
- `docs/API.md`: endpoints y formatos.
- `docs/LEYES_MX.md`: guía de cláusula → ley.
- `docs/ESTUDIO_MERCADO.md`: datos de mercado con fuentes.
- `docs/SKILLS.md`: skills de IA recomendadas para cada integrante.
