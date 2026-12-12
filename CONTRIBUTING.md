# Cómo trabajamos con git

## Branches
| Branch | Para qué |
|---|---|
| `main` | Solo versiones que funcionan (la demo). Nadie hace push directo. |
| `develop` | Integración. Aquí se juntan los avances de todos. |
| `feature/backend` | Persona 1: API, PDF, orquestación |
| `feature/risk-detector` | Persona 2: Agente Detector de Riesgos |
| `feature/negotiator-drafter` | Persona 3: Agentes Negociador y Redactor |
| `feature/frontend` | Persona 4: panel en Next.js |

## Flujo diario
```bash
git clone https://github.com/padilla205/auditorDeska.git
cd auditorDeska
git checkout feature/<tu-parte>

# antes de empezar, trae lo último de develop
git pull origin develop

# trabaja y haz commits pequeños
git add .
git commit -m "risk-detector: detecta cláusulas de pago condicionado"
git push origin feature/<tu-parte>
```
Cuando algo funcione, abre un **Pull Request de tu branch hacia `develop`**. Otra persona lo revisa rápido y lo une.
Para la entrega, se une `develop` → `main`.

## Reglas para no pisarnos
- Cada quien toca **solo su carpeta o archivos** (ver PLAN.md).
- `backend/app/models/schemas.py` y `docs/API.md` son compartidos: cámbialos solo avisando al equipo.
- Nunca subas `.env` ni claves de API.
- Si tu parte depende de otra que no está lista, usa `docs/mock_response.json` o datos falsos.
