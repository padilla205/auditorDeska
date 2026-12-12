# ContratoBlindado

Auditor y negociador de contratos para freelancers y PyMEs, como panel de Deska.

Subes el PDF de un contrato (o describes la situación) y tres agentes de IA:
1. **Detector de Riesgos**: marca en rojo las cláusulas abusivas o ambiguas.
2. **Negociador**: redacta la contrapropuesta exacta de cada cláusula.
3. **Redactor**: arma el contrato corregido, listo para descargar, y el correo o mensaje de WhatsApp diplomático para el cliente.

## Estructura
```
backend/    FastAPI + agentes (Claude)
  app/agents/     risk_detector, negotiator, drafter
  app/services/   pdf_extractor, llm (cliente de Claude)
  app/models/     schemas.py  ← formato compartido
  app/prompts/    prompts de cada agente
frontend/   Next.js (panel)
samples/    contratos de prueba
docs/       API.md (contrato de la API), mock_response.json
```

## Correr en local
```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # pon tu ANTHROPIC_API_KEY
uvicorn app.main:app --reload    # http://localhost:8000/docs

# Frontend
cd frontend && npm install && npm run dev    # http://localhost:3000
```

Plan de trabajo y reparto: [PLAN.md](PLAN.md). Cómo usar git en el equipo: [CONTRIBUTING.md](CONTRIBUTING.md).
