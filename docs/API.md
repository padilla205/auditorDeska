# Contrato de la API

Este documento es el acuerdo entre backend, agentes y frontend. Si alguien cambia un campo, lo cambia aquí **y** en `backend/app/models/schemas.py` en el mismo PR.

## `GET /health`
`{"status": "ok"}`

## `POST /analyze` (multipart/form-data)
| Campo | Tipo | Notas |
|---|---|---|
| `file` | PDF (opcional) | Contrato a revisar |
| `text` | string (opcional) | Texto pegado o descripción ("Me quieren contratar por $35,000…") |
| `user_role` | `freelancer` \| `agencia` \| `pyme` \| `arrendatario` | |
| `tone` | `diplomatico` \| `firme` | |

Se debe enviar `file` o `text`. Respuesta: `AnalysisResult` (ver `mock_response.json`).

## `POST /draft` (JSON)
```json
{ "analysis_id": "…", "accepted_clause_ids": ["c2", "c3"], "tone": "diplomatico" }
```
Respuesta: `NegotiationPackage`
```json
{ "corrected_contract": "…", "email_message": "…", "whatsapp_message": "…" }
```

## `GET /download/{analysis_id}?format=docx|pdf`
Descarga el contrato corregido.

## Niveles de riesgo → color en el panel
| `level` | Color |
|---|---|
| `alto` | rojo |
| `medio` | naranja |
| `bajo` | amarillo |
