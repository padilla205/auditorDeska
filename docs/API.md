# Contrato de la API

Acuerdo entre backend, agentes y panel. Si cambias un campo, cámbialo aquí, en
`backend/app/models/schemas.py` y en `backend/app/mock_response.json` **en el mismo PR**
(`tests/test_schemas.py` falla si no coinciden).

**Modo mock:** cada endpoint usa el agente real; si ese agente todavía lanza `NotImplementedError`
(o `MOCK=1` en `.env`), responde con `mock_response.json`. El panel siempre funciona.

El panel llama a los agentes **uno por uno** para mostrar en vivo qué hace cada uno:

```
POST /extract → POST /risks → POST /market → POST /negotiate → (usuario acepta) → POST /draft → POST /rehearse (opcional)
                                                     GET /annotated/{id}   GET /download/{id}
```

| Método | Ruta | Entrada | Salida |
|---|---|---|---|
| GET | `/health` | | `{status, mock}` |
| POST | `/extract` | multipart: `file` (PDF) y/o `text` | `{analysis_id, clauses: Clause[]}` |
| DELETE | `/analysis/{id}` | | Elimina de la memoria del proceso el PDF, las cláusulas y resultados. Los análisis vencen después de 30 minutos (`ANALYSIS_TTL_SECONDS` configurable). |
| POST | `/risks` | JSON `StepRequest` | `{summary, score, risks: Risk[], missing: MissingClause[], steps}`. `missing` = protecciones que el contrato NO tiene (ids `m1`, `m2`…) |
| POST | `/market` | JSON `StepRequest` | `{market: MarketAnalysis, steps}` |
| POST | `/negotiate` | JSON `StepRequest` | `{counterproposals: Counterproposal[], steps}`. Incluye propuestas para los faltantes con `clause_id` = `m1`… |
| POST | `/draft` | JSON `DraftRequest` | `{package: NegotiationPackage, steps}`. Los ids `m*` aceptados se agregan al final como "CLÁUSULA ADICIONAL" |
| POST | `/rehearse` | JSON `RehearseRequest` `{analysis_id, accepted_clause_ids, tone, user_role}` | `{objections: Objection[], steps}`: lo que probablemente dirá la otra parte (`objection`) y cómo responder (`reply`, `legal_basis`) |
| GET | `/analysis/{id}` | | `AnalysisResult` completo |
| GET | `/annotated/{id}` | | PDF con cláusulas **enmarcadas en rojo** |
| GET | `/evidence/{id}/{i}` | | Prueba visual del riesgo `i` (posición en `risks`): `{found, quote, page, pages, image}`, donde `image` es un PNG `data:` del pedazo de página con la cita enmarcada. El panel lo muestra en "Ver en el contrato" |
| GET | `/download/{id}` | | Contrato corregido `.docx` (después de `/draft`) |

`StepRequest`: `{"analysis_id": "...", "user_role": "freelancer|agencia|pyme|arrendatario", "tone": "diplomatico|firme"}`
`DraftRequest`: `{"analysis_id": "...", "accepted_clause_ids": ["c2","c3"], "tone": "diplomatico"}`
`steps`: lista de `{agent, action}` que el panel muestra como bitácora de los agentes.

## Colores

| `level` | Recuadro | Significa |
|---|---|---|
| `alto` | **rojo** | Posible impacto económico importante o fundamento que requiere revisión |
| `medio` | naranja | Ambigua o desequilibrada |
| `bajo` | amarillo | Detalle a mejorar |

## CORS y Deska
Los paneles de Deska mandan `Origin: null`, así que el backend responde `Access-Control-Allow-Origin: *`.
En Deska el backend debe ser **https** y su host debe estar en `network` de `panel/panel.json`.

## Verificación de fuentes legales

Antes de una entrega o actualización de `backend/app/legal/mx_laws.json`, ejecuta desde `backend/`:

```sh
python -m app.legal.check_sources
python -m app.legal.check_sources --strict
```

El verificador descarga los PDF oficiales de Cámara de Diputados, confirma que respondan como PDF y que contengan los encabezados de los artículos citados; también alerta si la fecha de reforma difiere de los metadatos locales. No modifica la base ni confirma que el artículo aplique al caso. Toda actualización requiere revisión humana.
