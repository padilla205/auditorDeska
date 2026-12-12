# Plan de trabajo: ContratoBlindado (Deskathon)

> ⏰ **Entrega: sábado 12 de diciembre, 12:00 p.m. (hora de México)** en deskathon.deska.dev → "Mi equipo".
> Nadie presenta en vivo: el jurado solo ve **el video (máximo 2 min) y el repo**.
> Regla de oro: **a las 2:00 a.m. el flujo completo funciona con IA real**, aunque se vea feo. Después se pule.

> 🤖 **Antes de empezar, dile a tu IA que lea [AGENTS.md](AGENTS.md)** (Claude Code y Codex lo leen solos). Skills recomendadas por persona: [docs/SKILLS.md](docs/SKILLS.md).

## Qué ya está hecho (no lo rehagan)

- ✅ Backend con todos los endpoints y **modo mock**: si un agente no está listo, responde con datos de ejemplo. El panel ya funciona de principio a fin.
- ✅ Panel de Deska (`panel/`) funcionando: subir, ver agentes trabajando, cláusulas en recuadros rojos, aceptar propuestas, descargar Word y PDF, WhatsApp.
- ✅ PDF con **recuadros rojos** (`backend/app/services/pdf_annotator.py`), probado.
- ✅ Base legal: **39 artículos oficiales** de 6 leyes (`backend/app/legal/mx_laws.json`) más la herramienta `buscar_ley` para Claude.
- ✅ Tarifas de mercado con fuente (`backend/app/market/tarifas_mx.json`).
- ✅ Prompts iniciales en `backend/app/prompts/`, 3 contratos de prueba en `samples/` y pruebas automáticas (`pytest`).

**Falta lo más importante: que los agentes usen IA de verdad (Claude) en lugar del mock, el deploy y el video.**

## Cómo nos califican (y qué hacemos para cada punto)

| Criterio | Pts | Qué hacemos |
|---|---|---|
| Resultado de punta a punta | 30 | El video muestra: arrastrar el PDF → recuadros rojos → aceptar → descargar contrato y enviar WhatsApp. Sin pasos manuales. |
| Los agentes hacen el trabajo | 25 | 4 agentes con roles claros. El Detector **usa la herramienta** `buscar_ley`, y el de Mercado tarifas o búsqueda web. El panel muestra la bitácora de qué hace cada agente. |
| Para el consumidor | 20 | Un freelancer sin conocimientos legales lo entiende: lenguaje sencillo, colores y botones grandes. |
| Originalidad | 15 | No es otro chat: cita leyes mexicanas reales, marca el PDF, compara con el mercado y entrega el mensaje listo. |
| Video y descripción | 10 | Guion de 2 min (abajo) y descripción de la entrega. |
| **Extra: integrado a Deska** | +7 | El panel corre dentro de Deska; se muestra en el video y el README explica cómo instalarlo. |
| Extra: acciones para otros agentes | +3 | ❌ No aplica: en Deska un panel con acciones de agente no puede conectarse a internet, y nosotros necesitamos el backend. |

## Reparto

| Quién | Rama | Responsable de |
|---|---|---|
| **chinaski** | `chinaski/backend` | Extraer PDF y cláusulas, Agente Redactor, deploy, integración, **subir la entrega** |
| **gosum** | `gosum/agents` | Agentes Detector, Mercado y Negociador con Claude |
| **alanem** | `alanem/frontend` | Panel dentro de Deska, diseño, **video** y descripción |

### chinaski: backend, Redactor y deploy
Archivos: `backend/app/main.py`, `backend/app/services/`, `backend/app/agents/drafter.py`, `render.yaml`
1. [ ] **(primero, antes de las 22:00)** Deploy en Render: New → Blueprint → este repo, y poner `ANTHROPIC_API_KEY`. Pasar la URL https al grupo y ponerla en `panel/config.js` y en `network` de `panel/panel.json`.
2. [ ] `pdf_extractor.extract_text` con `pypdf` y `split_clauses`: dividir por "PRIMERA.", "SEGUNDA.", "Cláusula 1", numeración, etc. Probar con los 3 archivos de `samples/`.
3. [ ] `drafter.draft` con Claude (prompt en `prompts/drafter.md`).
4. [ ] Probar el PDF marcado con un PDF real (no solo texto).
5. [ ] Unir las ramas en `develop` y luego en `main`, y vigilar que el CI pase.
6. [ ] **Subir la entrega antes de las 11:00** (ver checklist).

**Terminado cuando:** subes un PDF real en el panel desplegado y descargas el Word corregido con los cambios aceptados.

### gosum: los agentes
Archivos: `backend/app/agents/risk_detector.py`, `market_analyst.py`, `negotiator.py`, sus prompts
1. [ ] **Detector** (lo más importante): Claude con la herramienta `LEGAL_TOOL` en un ciclo de tool use; responder con `run_legal_tool()`. Convertir los `law_ids` con `to_reference()` y **descartar los que no existan**. Verificar que cada `quote` exista tal cual en la cláusula, porque el recuadro rojo depende de eso.
2. [ ] Registrar un `AgentStep` por cada consulta ("Consultó CCF-1843…"), porque el jurado lo ve en el panel.
3. [ ] **Negociador**: una contrapropuesta por riesgo, citando la ley y el mercado.
4. [ ] **Mercado**: tipo de servicio y precio → comparar con `tarifas_mx.json`. Extra si da tiempo: búsqueda web de Claude con las URLs en `sources`.
5. [ ] Probar los 3 contratos de `samples/` y ajustar los prompts hasta que los resultados sean buenos (sin leyes inventadas y con citas exactas).

**Cómo probar sin el panel:** `uvicorn app.main:app --reload` → http://localhost:8000/docs → `/extract` con texto → `/risks`.
**Terminado cuando:** los 3 contratos de prueba dan riesgos correctos, con citas exactas y leyes reales.

### alanem: panel, video y descripción
Archivos: `panel/`, `docs/ESTUDIO_MERCADO.md`
1. [ ] Cargar `panel/` en Deska (Marketplace → Yours → My panels → Create a panel → Load a folder) y probar que funcione con el backend desplegado.
2. [ ] Pulir el diseño: animación de los agentes trabajando, que los recuadros rojos resalten, estados de carga y errores claros.
3. [ ] Capturas de pantalla para el README (`docs/img/`).
4. [ ] **Grabar el video** (guion abajo) a las 9:00, con el sistema ya congelado.
5. [ ] Escribir la descripción de la entrega usando README y ESTUDIO_MERCADO.

**Reglas del panel en Deska:** sin CDN ni fuentes externas, sin `eval`, sin `alert` o `confirm`. Las descargas van con `deska.files.save` (ya lo hace `app.js`). Pruébenlo local con `python -m http.server 5173` dentro de `panel/`.

## Cronograma (hora de México)

| Hora | Qué | Punto de control |
|---|---|---|
| Vie 20:30-21:00 | Todos clonan, corren backend y panel en local (modo mock) | Todos ven el flujo con datos de ejemplo |
| 21:00-22:00 | chinaski hace el deploy · gosum: primer prompt del Detector · alanem carga el panel en Deska | URL https lista y panel abierto en Deska |
| 22:00-02:00 | Cada quien en su rama. **PR a `develop` cada vez que algo funcione** | Detector real funcionando |
| **02:00** | **Integración** | Flujo completo con IA real, en Deska |
| 02:00-07:00 | Dormir por turnos (al menos 4 h cada quien) | |
| 07:00-09:00 | Pulir prompts y diseño; probar los 3 contratos; arreglar errores | Ningún error en la demo |
| **09:00** | **Ya no se agregan funciones**. `develop` → `main`. Grabar video | Video listo |
| 10:00 | Subir el video a YouTube (no listado) o Loom | Link visible sin cuenta |
| **10:30** | **Primera entrega guardada en "Mi equipo"** (se puede editar hasta las 12:00) | Entregado |
| 11:30 | Último ajuste. No arriesgar | |
| 12:00 | Cierre | |

## Guion del video (2 min máximo)

| Tiempo | Qué se ve | Qué se dice |
|---|---|---|
| 0:00-0:15 | Mensaje de un cliente con un contrato | "A los freelancers y PyMEs en México les hacen firmar contratos abusivos: te pago cuando yo apruebe, el código es mío desde el día uno…" |
| 0:15-0:30 | Deska, arrastrar el PDF al panel | "Con ContratoBlindado arrastras tu contrato dentro de Deska…" |
| 0:30-0:55 | Agentes trabajando con su bitácora | "…y 4 agentes trabajan por ti. El Detector consulta la ley mexicana, el de Mercado compara tu precio y el Negociador redacta la contrapropuesta." |
| 0:55-1:25 | Recuadros rojos, artículos de ley y tarjeta de mercado | "Cada cláusula peligrosa queda en rojo con el artículo que te protege. Esta multa sin límite es contraria al artículo 1843 del Código Civil. Y te pagan la quinta parte del mercado." |
| 1:25-1:45 | Aceptar propuestas, Word, PDF marcado, WhatsApp | "Eliges qué pedir, y el Redactor te entrega el contrato corregido y un WhatsApp amable listo para enviar." |
| 1:45-2:00 | Logo y repo | "ContratoBlindado: firma tranquilo. Hecho en el Deskathon." |

## Checklist de entrega (chinaski)

- [ ] Repo **público** con README actualizado (ya lo es: github.com/padilla205/auditorDeska)
- [ ] Video de 2 minutos o menos en YouTube, Loom, Drive o Vimeo, **visible sin cuenta**
- [ ] Descripción: qué problema resuelve, cómo se usa y cómo usamos los agentes de IA
- [ ] Link del demo (opcional): backend en Render + instrucciones del panel
- [ ] Panel de Deska: qué hace y cómo instalarlo (sección del README)
- [ ] Guardado en deskathon.deska.dev → **Mi equipo** antes de las 12:00 (cuenta la última versión guardada)

## Qué hacer si me atoro

1. Escribe en el grupo **qué intentaste y qué error sale** (captura).
2. Mientras tanto sigue con el mock: nadie bloquea a nadie.
3. Si a las 9:00 un agente sigue sin funcionar con IA, **se queda en mock** para el video y se dice con honestidad en la descripción. Nunca hay que presentar como real algo que no lo es.

## 🔑 API key de Anthropic: reglas

- La clave es **solo para el backend** (que los agentes auditen contratos) y la administra **chinaski**. Vive únicamente en Render y en el `.env` local de chinaski.
- **Nunca** se comparte, ni se sube al repo, ni se pega en el grupo o en capturas.
- **Para programar, cada quien usa su propia IA y su propia cuenta** (Claude Code, Cursor, Copilot, etc.). La clave del proyecto no se usa para eso.
- Para probar agentes en local: cada quien usa **su propia clave** o el **modo mock** (sin clave).
- Límites en el backend: máximo `BUDGET_USD` ($3) de gasto por servidor, 15 contratos por hora por persona, textos de hasta 40,000 caracteres y PDFs de hasta 5 MB. `/health` muestra cuánto se ha gastado. El tope duro es el límite de la consola de Anthropic.
- Modelo: **Claude Haiku 5.5** (`claude-haiku-5-5`), el más barato (~$0.01 USD por contrato). Se cambia solo con la variable `CLAUDE_MODEL`.

## Prompts: reglas para gosum y chinaski

- Llamar a Claude **solo con `create_message()`** de `app/services/llm.py`: cuenta el gasto, limita tokens y corta al llegar al presupuesto (`BUDGET_USD`). En ciclos de herramientas, máximo `MAX_TOOL_TURNS` vueltas.
- Pedir **solo JSON** y validarlo con los modelos de `schemas.py`. Si falla, reintentar una vez con el error.
- **Nunca inventar leyes:** solo ids devueltos por `buscar_ley` y validados con `to_reference()`.
- `quote` debe ser texto **exacto** del contrato.
- Español sencillo, como para alguien que no es abogado.
- Recordar el matiz de la LFDA 83: ceder el código encargado es normal; lo abusivo es cederlo sin pago, sin plazo o incluyendo lo preexistente.
