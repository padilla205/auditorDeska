# Panel de Deska

Carpeta estática que se carga en Deska (**Marketplace → Yours → My panels → Create a panel → Load a folder**) y que también se publica como página web en https://auditordeska-panel.vercel.app/.

Sin frameworks, sin build y sin recursos externos (la política de seguridad de Deska los bloquea).

| Archivo | Qué hace |
|---|---|
| `panel.json` | Manifiesto: permisos (`clipboard-write`, `open-url`, `notify`) y backend permitido en `network` |
| `index.html`, `app.js` | Pantallas (subir, agentes, resultados, paquete final) y flujo con la API |
| `app.css`, `mono.css` | Estilos: diseño en cuadros, modo claro/oscuro, fondos y animaciones (respetan "reducir movimiento") |
| `theme.js` | Aplica el tema elegido antes de pintar, sin parpadeo |
| `icons.js` | Íconos SVG propios (sin emojis) |
| `web-modal.js`, `vendor/` | Animación del cuadro de ley con GSAP, solo en la versión web |
| `config.js` | URL del backend (usa `localhost:8000` en local) |
| `privacidad.html`, `terminos.html`, `politicas.html` | Páginas legales de la demo, enlazadas desde el pie |
| `fonts/`, `backgrounds/` | Montserrat (licencia OFL) e ilustraciones de fondo |
