# Plan de trabajo: ContratoBlindado

## Objetivo de la demo
En menos de 2 minutos: arrastrar el contrato de `samples/` al panel → ver las cláusulas abusivas en rojo con su explicación → aceptar contrapropuestas → descargar el contrato corregido y copiar el mensaje de WhatsApp.

## Flujo
```
PDF / texto ──► [chinaski] extracción y división en cláusulas
                 │
                 ▼
             [gosum] Detector de Riesgos ──► riesgos + puntaje
                 │
                 ▼
             [gosum] Negociador ──► contrapropuestas
                 │   (el usuario acepta o rechaza en el panel [alanem])
                 ▼
             [chinaski] Redactor ──► contrato corregido + correo + WhatsApp
```

## Reparto (cada quien es dueño de sus archivos)

| Quién | Rama | Parte |
|---|---|---|
| chinaski | `chinaski/backend` | Backend, orquestación y Agente Redactor |
| gosum | `gosum/agents` | Agentes Detector de Riesgos y Negociador |
| alanem | `alanem/frontend` | Frontend (panel de Deska) |

### chinaski: Backend, orquestación y Agente Redactor (`chinaski/backend`)
Archivos: `backend/app/main.py`, `backend/app/services/`, `backend/app/agents/drafter.py`, `backend/app/prompts/drafter.md`
- [ ] Extraer texto de PDF (`pypdf`) y dividirlo en cláusulas (`split_clauses`)
- [ ] Aceptar texto libre ("Me quieren contratar por…") además del PDF
- [ ] `POST /analyze`: une extracción → Detector → Negociador
- [ ] Guardar análisis en memoria (diccionario) por `analysis_id`
- [ ] Agente Redactor: contrato completo con las cláusulas aceptadas sustituidas
- [ ] Agente Redactor: correo formal y mensaje de WhatsApp corto que pidan los cambios sin sonar agresivos
- [ ] `POST /draft` y `GET /download` (DOCX con `python-docx`)
- [ ] Deploy del backend (Railway, Render o similar)

### gosum: Agentes Detector de Riesgos y Negociador (`gosum/agents`)
Archivos: `backend/app/agents/risk_detector.py`, `backend/app/agents/negotiator.py`, sus prompts
- [ ] Detector: prompt que devuelva JSON válido con `Risk` (nivel, categoría, explicación, cita exacta)
- [ ] Detector: categorías de propiedad intelectual, pagos, penalizaciones, terminación, alcance o cambios, confidencialidad y renta
- [ ] Detector: puntaje 0-100 y resumen en lenguaje sencillo
- [ ] Detector: la `quote` debe ser texto exacto del contrato (el frontend la usa para resaltar)
- [ ] Negociador: contrapropuesta por riesgo con su argumento, en tono `diplomatico` o `firme`
- [ ] Probar con 3 o más contratos (desarrollo, proveedor, renta) en `samples/`

### alanem: Frontend, panel de Deska (`alanem/frontend`)
Archivos: `frontend/`
- [ ] Inicializar Next.js y Tailwind (ver `frontend/README.md`)
- [ ] Zona para arrastrar el PDF, caja de texto, selector de rol y tono
- [ ] Vista del contrato con citas resaltadas por color (rojo, naranja, amarillo) y explicación al pasar el cursor
- [ ] Tarjetas de contrapropuesta con botones Aceptar o Rechazar
- [ ] Pantalla final: descargar contrato, copiar correo, botón "Enviar por WhatsApp" (`https://wa.me/?text=`)
- [ ] Empezar con `docs/mock_response.json` y conectar a la API real cuando esté
- [ ] Diseño compacto tipo panel lateral (como se vería dentro de Deska)

## Fases
| Fase | Qué | Resultado |
|---|---|---|
| 1. Arranque (primeras ~2 h) | Todos clonan, corren el backend y leen `docs/API.md`. gosum prueba los prompts en la consola de Claude. | Todos trabajan sin bloquearse |
| 2. Construcción | Cada quien en su branch con datos falsos | Cada pieza funciona sola |
| 3. Integración (punto medio) | PRs hacia `develop` y conectar frontend con API real | Flujo completo de punta a punta |
| 4. Pulido | Errores, tiempos de carga, textos y diseño | Demo estable |
| 5. Entrega (últimas ~2 h) | `develop` → `main`, deploy, video o pitch | Proyecto entregado |

**Regla de oro:** a la mitad del tiempo ya debe funcionar el flujo completo, aunque sea feo. Después se pule.

## Pitch (todos)
- Problema: freelancers firman contratos abusivos o pierden tratos por no saber negociar
- Demo en vivo con `samples/contrato_desarrollo_app.txt`
- Por qué en Deska: no sales de tu lienzo de trabajo
- Aviso: es una herramienta de apoyo, no sustituye asesoría legal
