# Cómo trabajamos con git

## Branches
| Branch | Para qué |
|---|---|
| `main` | Solo versiones que funcionan (la demo). Nadie hace push directo. |
| `develop` | Integración. Aquí se juntan los avances de todos. |
| `chinaski/backend` | chinaski: API, PDF, Agente Redactor, deploy |
| `gosum/agents` | gosum: Agentes Detector, Mercado y Negociador |
| `alanem/frontend` | alanem: panel de Deska (`panel/`), video |

## Flujo diario
```bash
git clone https://github.com/padilla205/auditorDeska.git
cd auditorDeska
git checkout <tu-rama>      # ej. gosum/agents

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
- Cada quien toca **solo sus archivos**:
  - chinaski: `backend/app/main.py`, `backend/app/services/`, `backend/app/agents/drafter.py`, `render.yaml`
  - gosum: `backend/app/agents/risk_detector.py`, `market_analyst.py`, `negotiator.py`, `backend/app/prompts/`
  - alanem: `panel/`, `docs/ESTUDIO_MERCADO.md`
- Son compartidos (avisa en el grupo antes de cambiarlos): `backend/app/models/schemas.py`, `docs/API.md`,
  `backend/app/mock_response.json`, `backend/app/legal/mx_laws.json`.
- Antes de abrir un PR corre `cd backend && pytest`.
- Nunca subas `.env` ni claves de API.
- La API key de Anthropic del proyecto es **solo para el backend** y la administra chinaski: no se comparte ni se usa para programar. Cada quien programa con su propia IA y prueba con su propia clave o con el modo mock (detalles en docs/PLAN.md).
- Si tu parte depende de otra que no está lista, no esperes: el backend responde en **modo mock**
  (`backend/app/mock_response.json`) mientras un agente lance `NotImplementedError`.
