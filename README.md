# 🎬 ESTE ES EL VIDEO DE PRESENTACIÓN: [VER EN YOUTUBE](https://www.youtube.com/watch?v=JR-fBRdguL0)

[![VER EL VIDEO DE PRESENTACIÓN EN YOUTUBE](https://img.youtube.com/vi/JR-fBRdguL0/maxresdefault.jpg)](https://www.youtube.com/watch?v=JR-fBRdguL0)

> **▶️ HAZ CLIC AQUÍ PARA VER EL VIDEO DE PRESENTACIÓN: https://www.youtube.com/watch?v=JR-fBRdguL0**
>
> ⚠️ **Nota:** hubo un error con los links de entrega. Este es el link correcto del video: https://www.youtube.com/watch?v=JR-fBRdguL0
> (Respaldo: el mismo video también está en [`video/ContratoBlindado_video_presentacion.mp4`](video/ContratoBlindado_video_presentacion.mp4).)

---

# 🛡️ ContratoBlindado

**Revisión de contratos para freelancers y PyMEs con referencias a leyes mexicanas. Panel para Deska.**

Arrastras el PDF de tu contrato (o cuentas tu situación) y un equipo de **5 agentes de IA**:
señala los posibles riesgos con un recuadro de color, te muestra **la frase exacta en tu documento** y la ley que conviene revisar,
compara tu precio con el mercado, detecta las protecciones que **le faltan** a tu contrato, redacta la contrapropuesta
y te entrega el contrato corregido en Word, el PDF marcado, un reporte de la revisión en PDF, el WhatsApp y el correo para tu cliente.
Al final puedes **ensayar la negociación**: un agente se pone en los zapatos de la otra parte.

> 🌐 **Demo en vivo:** https://auditordeska-panel.vercel.app/ · **API:** https://contratoblindado-api.onrender.com/docs
>
> Proyecto del [Deskathon](https://deskathon.deska.dev/) (10-12 dic 2026), tema "Agentes para todos".

![Inicio de ContratoBlindado](docs/capturas/01-inicio.jpg)

---

## Así se ve

| | |
|---|---|
| **1. Los agentes trabajan y dejan su bitácora**<br>Cada agente dice qué consultó: leyes por tipo de cláusula, tarifas de mercado… | **2. Calificación y resumen en español sencillo**<br>Pestañas para ver cláusulas, precio y lo que falta |
| ![Agentes trabajando](docs/capturas/02-agentes.jpg) | ![Resultados](docs/capturas/03-resultados.jpg) |
| **3. Cada riesgo, enmarcado y con su ley**<br>La frase riesgosa se subraya en el texto; cada propuesta se puede activar, apagar o copiar | **4. "Ver en el contrato": la prueba en tu propio PDF**<br>Recorte real de la página con la cláusula enmarcada, para que compruebes que sí lo dice |
| ![Cláusula en rojo](docs/capturas/04-clausula-en-rojo.jpg) | ![Ver en el contrato](docs/capturas/05-ver-en-el-contrato.jpg) |
| **5. Lo que le falta a tu contrato**<br>Protecciones comunes en México que no aparecen (anticipo, alcance…), listas para agregarse | **6. Tu paquete listo**<br>Word corregido, PDF marcado, reporte PDF, WhatsApp y correo |
| ![Lo que falta](docs/capturas/06-lo-que-falta.jpg) | ![Paquete final](docs/capturas/07-paquete-final.jpg) |
| **7. Ensaya la negociación**<br>Qué te van a responder y cómo contestar, con la ley que te respalda | **8. Modo claro y oscuro, también en celular** |
| ![Ensaya la negociación](docs/capturas/08-ensaya-la-negociacion.jpg) | ![Celular en modo oscuro](docs/capturas/10-celular-oscuro-resultados.jpg) |

<sub>Capturas tomadas con el contrato de ejemplo [`samples/contrato_ejemplo_completo.pdf`](samples/contrato_ejemplo_completo.pdf).</sub>

## El problema

Freelancers, agencias y pequeños negocios firman contratos de clientes, proveedores o renta **sin detectar cláusulas que los perjudican**:
cesión total del código antes de cobrar, pagos "cuando el cliente apruebe", multas sin límite, cancelación sin pago.
O pierden tratos porque no saben pedir cambios sin sonar agresivos. Un abogado cuesta más que el proyecto.

En México el 21.5% de las personas ocupadas trabaja de forma independiente y hay más de 5 millones de MiPyMEs
([estudio de mercado](docs/ESTUDIO_MERCADO.md)).

## Qué hace

| Tú haces | ContratoBlindado hace |
|---|---|
| Arrastras el PDF o escribes *"Me quieren contratar por $35,000, pero el código es suyo desde el día uno y me pagan hasta que aprueben"* | 🔍 **Detector de Riesgos**: encuentra cada cláusula riesgosa, la **enmarca en rojo, naranja o amarillo** (con etiqueta de texto, no solo color), cita la referencia legal mexicana y detecta **lo que le falta** al contrato |
| | 📊 **Agente de Mercado**: compara precio y condiciones con rangos de referencia en México (*"te ofrecen $35,000; una app sencilla cuesta $160,000 a $300,000"*) |
| | 🤝 **Negociador**: redacta la cláusula alternativa exacta, el argumento y las cláusulas nuevas para lo que falta |
| Revisas, compruebas la frase en tu PDF y marcas qué cambios quieres | ✍️ **Redactor**: arma el contrato corregido (Word), el PDF marcado y el correo y WhatsApp en el tono que elegiste |
| Quieres llegar preparado | 🎭 **Simulador de la otra parte**: anticipa las objeciones más probables y te da la respuesta |

## Cómo funcionan los agentes

```mermaid
flowchart LR
    U[Usuario: PDF o texto] --> X[Extracción y cláusulas]
    X --> D[🔍 Detector de Riesgos]
    D -- herramienta buscar_ley --> L[(Leyes mexicanas<br/>39 artículos oficiales)]
    D --> M[📊 Agente de Mercado]
    M -- herramienta consultar_tarifas --> T[(Tarifas MX con fuente)]
    M --> N[🤝 Negociador]
    N --> P{Usuario acepta<br/>o rechaza}
    P --> R[✍️ Redactor]
    R --> O1[Contrato corregido .docx]
    R --> O2[PDF con recuadros de color]
    R --> O3[Correo y WhatsApp]
    P --> S[🎭 Simulador de la otra parte]
    S -- buscar_ley --> L
```

- Los agentes **deciden qué consultar**. El Detector llama a `buscar_ley` por cada tipo de cláusula y **solo puede citar artículos que existen** en la base legal: los ids se validan y las citas inventadas se descartan.
- La frase marcada debe ser **texto exacto del contrato**; si la IA la parafrasea, el backend la ajusta al fragmento real antes de dibujar el recuadro.
- El rango de mercado y el veredicto (bajo, justo o alto) **se calculan con la tabla de tarifas**, no los inventa la IA.
- Cada agente devuelve una **bitácora** (`steps`) que el panel muestra en vivo, para que se vea quién hace qué.
- El PDF marcado y el recorte de "Ver en el contrato" se generan con PyMuPDF a partir de tu propio documento.
- Todas las llamadas a Claude pasan por un único punto (`app/services/llm.py`) con límite de gasto, de tokens y de vueltas de herramientas.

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

Para revisar que las fuentes sigan vigentes: `cd backend && python -m app.legal.check_sources` (descarga los PDF oficiales y avisa si cambió la fecha de reforma o no encuentra un artículo; no modifica la base).

## Instalar el panel en Deska

1. Clona este repo.
2. En Deska (1.26 o más reciente): **Marketplace → Yours → My panels → Create a panel → Load a folder**.
3. Elige la carpeta [`panel/`](panel/) (la que tiene `panel.json`).
4. Arrastra un contrato al panel o pulsa **Probar ejemplo**. Hay más contratos en [`samples/`](samples/).

El panel es HTML, CSS y JS sin frameworks ni dependencias externas (fuente Montserrat incluida, sin CDN), compatible con la política de seguridad de Deska.
Usa estos permisos: `clipboard-write` (copiar el correo y el WhatsApp), `open-url` (abrir WhatsApp, las leyes oficiales y el repo) y `notify` (avisar cuando termina el análisis).

**Fuera de Deska:** el mismo panel funciona como página web (ver "Correr en local").

## Privacidad

El panel se conecta solo al backend declarado en `network`. El contrato se envía al backend y al proveedor de IA configurado (Anthropic en el deploy descrito aquí).
El backend lo conserva temporalmente en memoria **hasta 30 minutos** o hasta que pulses "Revisar otro contrato" (`DELETE /analysis/{id}`); reiniciar el proceso también borra esa memoria.
Esto no controla los registros o políticas de retención de proveedores externos. No subas documentos confidenciales ni datos de terceros sin autorización.

## Correr en local

```bash
# 1. Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # pon tu ANTHROPIC_API_KEY (o MOCK=1 para datos de ejemplo, sin gastar)
uvicorn app.main:app --reload # http://localhost:8000/docs

# 2. Panel (en otra terminal)
cd panel
python -m http.server 5173    # abre http://localhost:5173
```

Pruebas: `cd backend && pytest` (20 pruebas; las de agentes usan una IA simulada y no gastan).

## Estructura

```
panel/                  Panel de Deska (HTML/CSS/JS estático, sin build)
  panel.json            Manifiesto del panel
  index.html, app.js    Interfaz y flujo
  terminos.html, privacidad.html, politicas.html   Páginas legales enlazadas en el pie
  app.css, mono.css     Estilos (mono.css: diseño en cuadros, temas, fondos y animaciones)
  theme.js              Modo claro/oscuro sin parpadeo
  icons.js, web-modal.js, sample.js, config.js
  fonts/, backgrounds/, vendor/   Montserrat (OFL), ilustraciones de fondo, GSAP (solo en la web)
backend/
  app/main.py           API paso a paso y orquestación de agentes
  app/agents/           risk_detector, market_analyst, negotiator, drafter, rehearsal (+ _common: ciclo de herramientas)
  app/prompts/          Prompts de cada agente
  app/legal/            mx_laws.json (39 artículos oficiales), loader (buscar_ley), check_sources
  app/market/           tarifas_mx.json (rangos de referencia con fuente)
  app/services/         pdf_extractor, pdf_annotator (recuadros y recortes), review_report (reporte PDF), llm (único punto para Claude)
  app/mock_response.json Respuesta de ejemplo (modo mock)
docs/                   API.md, LEYES_MX.md, ESTUDIO_MERCADO.md, capturas/
samples/                Contratos de ejemplo con cláusulas riesgosas (PDF y texto)
video/                  Respaldo del video de presentación (MP4)
```

## Tecnologías

Claude Haiku 5.5 (Anthropic) con uso de herramientas · FastAPI · PyMuPDF · pypdf · python-docx · panel de Deska en HTML/JS sin frameworks · Vercel (panel) · Render (API) · GitHub Actions (pruebas y keepalive).

## Equipo

| | Rol |
|---|---|
| **chinaski** | Backend, orquestación, Agente Redactor, PDF marcado, deploy |
| **gosum** | Agentes Detector de Riesgos, Negociador y Mercado |
| **alanem** | Panel de Deska, diseño, video, estudio de mercado y cautelas legales |

Plan de trabajo: [docs/PLAN.md](docs/PLAN.md) · Cómo colaborar: [CONTRIBUTING.md](CONTRIBUTING.md) · Contexto para asistentes de IA: [AGENTS.md](AGENTS.md) · Skills recomendadas: [docs/SKILLS.md](docs/SKILLS.md)

## Siguientes pasos

Leer PDFs escaneados (OCR), comparar dos versiones de un contrato, leyes estatales y más tipos de contrato, e historial de revisiones guardado de forma segura.

## Aviso legal

ContratoBlindado ofrece una revisión informativa y preliminar; **no determina si un contrato es válido, ilegal o nulo y no sustituye la asesoría de un abogado**. La base legal es parcial y puede requerir reglas estatales, jurisdicción, hechos y contexto que la herramienta no conoce. Revisa la cita en la fuente oficial y consulta a un profesional antes de firmar o negociar cambios importantes. Las tarifas son orientativas, no una valuación.
