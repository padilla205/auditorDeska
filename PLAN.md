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
             [alanem] Negociador ──► contrapropuestas
                 │   (el usuario acepta o rechaza en el panel [frontend])
                 ▼
             [alanem] Redactor ──► contrato corregido + correo + WhatsApp
```

## Reparto (cada quien es dueño de sus archivos)

| Quién | Rama | Parte |
|---|---|---|
| chinaski | `chinaski/backend` | Backend y orquestación |
| gosum | `gosum/risk-detector` | Agente Detector de Riesgos |
| alanem | `alanem/negotiator-drafter` | Agentes Negociador y Redactor |
| (por asignar) | `feature/frontend` | Frontend (panel) |

### chinaski: Backend y orquestación (`chinaski/backend`)
Archivos: `backend/app/main.py`, `backend/app/services/`
- [ ] Extraer texto de PDF (`pypdf`) y dividirlo en cláusulas (`split_clauses`)
- [ ] Aceptar texto libre ("Me quieren contratar por…") además del PDF
- [ ] `POST /analyze`: une extracción → Detector → Negociador
- [ ] `POST /draft` y `GET /download` (DOCX con `python-docx`)
- [ ] Guardar análisis en memoria (diccionario) por `analysis_id`
- [ ] Deploy del backend (Railway, Render o similar)

### gosum: Agente Detector de Riesgos (`gosum/risk-detector`)
Archivos: `backend/app/agents/risk_detector.py`, `backend/app/prompts/risk_detector.md`
- [ ] Prompt que devuelva JSON válido con `Risk` (nivel, categoría, explicación, cita exacta)
- [ ] Categorías: propiedad intelectual, pagos, penalizaciones, terminación, alcance o cambios, confidencialidad, renta
- [ ] Calcular puntaje 0-100 y resumen en lenguaje sencillo
- [ ] Probar con 3 o más contratos (desarrollo, proveedor, renta) en `samples/`
- [ ] La `quote` debe ser texto exacto del contrato (el frontend la usa para resaltar)

### alanem: Agentes Negociador y Redactor (`alanem/negotiator-drafter`)
Archivos: `backend/app/agents/negotiator.py`, `drafter.py`, sus prompts
- [ ] Negociador: contrapropuesta por riesgo, con tono `diplomatico` o `firme`
- [ ] Redactor: contrato completo con las cláusulas aceptadas sustituidas
- [ ] Correo formal y mensaje de WhatsApp corto que pidan los cambios sin sonar agresivos
- [ ] Probar con los riesgos de `docs/mock_response.json` sin esperar a gosum

### (por asignar): Frontend, panel de Deska (`feature/frontend`)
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
| 1. Arranque (primeras ~2 h) | Todos clonan, corren el backend y leen `docs/API.md`. gosum y alanem prueban prompts en la consola de Claude. | Todos trabajan sin bloquearse |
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
