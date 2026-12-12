# Cómo trabajamos con git

## Branches
| Branch | Para qué |
|---|---|
| `main` | Solo versiones que funcionan (la demo). Nadie hace push directo. |
| `develop` | Integración. Aquí se juntan los avances de todos. |
| `chinaski/backend` | chinaski: API, PDF, orquestación |
| `gosum/risk-detector` | gosum: Agente Detector de Riesgos |
| `alanem/negotiator-drafter` | alanem: Agentes Negociador y Redactor |
| `feature/frontend` | (por asignar): panel en Next.js |

## Flujo diario
```bash
git clone https://github.com/padilla205/auditorDeska.git
cd auditorDeska
git checkout <tu-rama>      # ej. gosum/risk-detector

# antes de empezar, trae lo último de develop
git pull origin develop

# trabaja y haz commits pequeños
git add .
git commit -m "risk-detector: detecta cláusulas de pago condicionado"
git push origin <tu-rama>
```
Cuando algo funcione, abre un **Pull Request de tu rama hacia `develop`**. Como la rama lleva tu nombre, se sabe quién lo manda. Otra persona lo revisa rápido y lo une.
Para la entrega, se une `develop` → `main`.

## Reglas para no pisarnos
- Cada quien toca **solo su carpeta o archivos** (ver PLAN.md).
- `backend/app/models/schemas.py` y `docs/API.md` son compartidos: cámbialos solo avisando al equipo.
- Nunca subas `.env` ni claves de API.
- Si tu parte depende de otra que no está lista, usa `docs/mock_response.json` o datos falsos.
