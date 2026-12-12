# 🛡️ ContratoBlindado

**Auditor y negociador de contratos para freelancers y PyMEs, con leyes mexicanas. Panel para Deska.**

Arrastras el PDF de tu contrato (o cuentas tu situación) y un equipo de agentes de IA:
señala posibles riesgos para revisar, muestra las referencias legales disponibles, compara tu precio con el
mercado, redacta la contrapropuesta exacta y te entrega el contrato corregido más el WhatsApp para tu cliente.

> 🌐 **Demo en vivo:** https://auditordeska-panel.vercel.app/
>
> Proyecto del [Deskathon](https://deskathon.deska.dev/) (10-12 dic 2026), tema "Agentes para todos".

---

## El problema

Freelancers, agencias y pequeños negocios firman contratos de clientes, proveedores o renta **sin detectar cláusulas abusivas**:
cesión total del código antes de cobrar, pagos "cuando el cliente apruebe", multas sin límite, cancelación sin pago.
O pierden tratos porque no saben pedir cambios sin sonar agresivos. Un abogado cuesta más que el proyecto.

En México el 21.5% de las personas ocupadas trabaja de forma independiente y hay más de 5 millones de MiPyMEs
([estudio de mercado](docs/ESTUDIO_MERCADO.md)).

## Qué hace

| Tú haces | ContratoBlindado hace |
|---|---|
| Arrastras el PDF o escribes *"Me quieren contratar por $35,000, pero el código es suyo desde el día uno y me pagan hasta que aprueben"* | 🔍 **Detector de Riesgos**: encuentra cada cláusula peligrosa, la **enmarca en rojo, naranja o amarillo** y cita la ley mexicana (p. ej. *Código Civil Federal art. 1843: la pena no puede exceder la obligación principal*) |
| | 📊 **Agente de Mercado**: compara precio y condiciones con lo normal en México (*"te ofrecen $35,000; una app sencilla cuesta $160,000 a $300,000"*) |
| | 🤝 **Negociador**: redacta la cláusula alternativa exacta y el argumento legal para defenderla |
| Marcas qué cambios quieres pedir | ✍️ **Redactor**: arma el contrato corregido (Word), el PDF marcado en rojo y el correo y WhatsApp diplomáticos |
| Envías el WhatsApp | ✅ Listo para firmar |

## Cómo funcionan los agentes

```mermaid
flowchart LR
    U[Usuario: PDF o texto] --> X[Extracción y cláusulas]
    X --> D[🔍 Detector de Riesgos]
    D -- herramienta buscar_ley --> L[(Leyes mexicanas<br/>39 artículos oficiales)]
    D --> M[📊 Agente de Mercado]
    M -- tarifas de referencia / búsqueda web --> T[(Tarifas MX)]
    M --> N[🤝 Negociador]
    N --> P{Usuario acepta<br/>o rechaza}
    P --> R[✍️ Redactor]
    R --> O1[Contrato corregido .docx]
    R --> O2[PDF con recuadros rojos]
    R --> O3[Correo y WhatsApp]
```

- Los agentes **deciden qué consultar**. El Detector llama a la herramienta `buscar_ley` por cada tipo de cláusula y solo puede citar artículos que existen en la base legal.
- Cada agente devuelve una **bitácora** (`steps`) que el panel muestra en vivo, para que se vea quién hace qué.
- El PDF marcado se genera con PyMuPDF: busca la cita exacta de cada riesgo y dibuja un recuadro de color con una nota de revisión y sus referencias disponibles.

## Base legal mexicana

Los artículos vienen del texto oficial de la Cámara de Diputados. Guía completa en [docs/LEYES_MX.md](docs/LEYES_MX.md).

| Ley | Para qué la usamos |
|---|---|
| Código Civil Federal | Pagos al arbitrio de una parte (1797), cláusula penal (1843), cambios en obra (2627), cancelación (2635), honorarios (2606-2613), arrendamiento (2398-2489) |
| Ley Federal del Derecho de Autor | Cesión del código: pagada y temporal (30-33), obra por encargo (83), software (101-103) |
| Ley Federal del Trabajo | "Honorarios" que en realidad son una relación laboral (8, 20, 21) |
| Ley Federal de Protección al Consumidor | Cláusulas abusivas en contratos de adhesión (85, 90) |
| Código de Comercio | Intereses moratorios (362), jurisdicción (1093) |
| LFPDPPP | Uso de datos personales (7, 15) |

## Instalar el panel en Deska

1. Clona este repo.
2. En Deska (1.26 o más reciente): **Marketplace → Yours → My panels → Create a panel → Load a folder**.
3. Elige la carpeta [`panel/`](panel/) (la que tiene `panel.json`).
4. Arrastra un contrato al panel. Puedes probar con los de [`samples/`](samples/).

El panel usa estos permisos: `clipboard-write` (copiar el correo y el WhatsApp), `open-url` (abrir WhatsApp y las leyes oficiales) y `notify` (avisar cuando termina el análisis).
Se conecta solo al backend declarado en `network`. El contrato se envía al backend y al proveedor de IA configurado (Anthropic en el deploy descrito aquí). El backend lo conserva temporalmente en memoria hasta 30 minutos o hasta que se elimine el análisis; reiniciar el proceso también borra esa memoria. Esto no controla los registros o políticas de retención de proveedores externos. No subas documentos confidenciales ni datos de terceros sin autorización.

**Fuera de Deska:** el mismo panel funciona como página web (ver "Correr en local").

## Correr en local

```bash
# 1. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # pon tu ANTHROPIC_API_KEY (o MOCK=1 para datos de ejemplo)
uvicorn app.main:app --reload # http://localhost:8000/docs

# 2. Panel (en otra terminal)
cd panel
python -m http.server 5173    # abre http://localhost:5173
```

Pruebas: `cd backend && pytest`.

## Estructura

```
panel/                  Panel de Deska (HTML/CSS/JS estático, sin build)
  panel.json            Manifiesto del panel
  app.js, app.css       Interfaz
  config.js             URL del backend
backend/
  app/main.py           API y orquestación de agentes
  app/agents/           risk_detector, market_analyst, negotiator, drafter
  app/prompts/          Prompts de cada agente
  app/legal/            mx_laws.json (39 artículos oficiales) + loader (herramienta buscar_ley)
  app/market/           tarifas_mx.json (rangos de referencia con fuente)
  app/services/         pdf_extractor, pdf_annotator (recuadros rojos), llm
  app/mock_response.json Respuesta de ejemplo (modo mock)
docs/                   API.md, LEYES_MX.md, ESTUDIO_MERCADO.md
samples/                Contratos con cláusulas abusivas para probar
```

## Tecnologías

Claude Haiku 5.5 (Anthropic) con uso de herramientas · FastAPI · PyMuPDF · pypdf · python-docx · panel de Deska en HTML/JS sin frameworks · Render (deploy).

## Equipo

| | Rol |
|---|---|
| **chinaski** | Backend, orquestación, Agente Redactor, PDF en rojo, deploy |
| **gosum** | Agentes Detector de Riesgos, Negociador y Mercado |
| **alanem** | Panel de Deska, diseño, video y estudio de mercado |

Plan de trabajo: [PLAN.md](PLAN.md) · Cómo colaborar: [CONTRIBUTING.md](CONTRIBUTING.md) · Contexto para asistentes de IA: [AGENTS.md](AGENTS.md) · Skills recomendadas: [docs/SKILLS.md](docs/SKILLS.md)

## Aviso legal

ContratoBlindado ofrece una revisión informativa y preliminar; **no determina si un contrato es válido, ilegal o nulo y no sustituye la asesoría de un abogado**. La base legal es parcial y puede requerir reglas estatales, jurisdicción, hechos y contexto que la herramienta no conoce. Revisa la cita en la fuente oficial y consulta a un profesional antes de firmar o negociar cambios importantes. Las tarifas son orientativas, no una valuación.
