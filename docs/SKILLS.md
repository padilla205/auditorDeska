# Skills de IA recomendadas

Cada quien instala **solo las suyas, en su computadora** (no en el repo) y con **su propia IA**.
Para Claude Code se copian a `~/.claude/skills/`. Antes de instalar, revisa la carpeta: las skills pueden traer scripts.

## gosum: agentes y prompts
| Skill | Para qué |
|---|---|
| **senior-prompt-engineer** ([alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills)) | Mejorar los prompts de los agentes y armar casos de prueba (sin leyes inventadas y con citas exactas) |

```bash
git clone --depth 1 https://github.com/alirezarezvani/claude-skills.git /tmp/claude-skills
cp -r /tmp/claude-skills/engineering-team/skills/senior-prompt-engineer ~/.claude/skills/
```

## alanem: panel, diseño y video
| Skill | Para qué | Cuándo |
|---|---|---|
| **frontend-design** ([anthropics/skills](https://github.com/anthropics/skills)) | Darle personalidad visual al panel | Ahora |
| **better-ui** ([jakubkrehel/skills](https://github.com/jakubkrehel/skills)) | Pulido: bordes, sombras, íconos, hover | Sábado temprano |
| **better-interface** (jakubkrehel) | Revisión completa con lista ordenada de qué arreglar | Antes del video |
| **better-writing** (jakubkrehel) | Textos de botones, errores y estados vacíos | Sábado temprano |
| **viewport-audit** (jakubkrehel) | Que el panel se vea bien en cualquier tamaño | Sábado temprano |
| **design-qa** (alirezarezvani) | Detectar botones muertos y estados faltantes | Antes del video |
| **webapp-testing** (anthropics) | Probar el panel con navegador y sacar capturas | Cuando haga falta |
| **demo-video** (alirezarezvani) | Video de respaldo con capturas y voz | Solo si falla la grabación real |

```bash
git clone --depth 1 https://github.com/anthropics/skills.git /tmp/anthropic-skills
git clone --depth 1 https://github.com/jakubkrehel/skills.git /tmp/jk-skills
git clone --depth 1 https://github.com/alirezarezvani/claude-skills.git /tmp/claude-skills
cp -r /tmp/anthropic-skills/skills/frontend-design /tmp/anthropic-skills/skills/webapp-testing ~/.claude/skills/
cp -r /tmp/jk-skills/skills/better-* /tmp/jk-skills/skills/viewport-audit ~/.claude/skills/
cp -r /tmp/claude-skills/product-team/skills/design-qa ~/.claude/skills/
```

**Al pedirle cambios de diseño a tu IA, recuérdale:** "Es un panel de Deska: HTML, CSS y JS sin frameworks ni build, sin CDN ni Google Fonts, fuentes del sistema, sin alert/confirm, no cambies los ids que usa app.js." (Varios ejemplos de estas skills usan Tailwind; aquí es CSS simple.)

## chinaski: README y entrega
| Skill | Para qué |
|---|---|
| **readme-polish** (alirezarezvani) | Pulir el README para el jurado |
| **grill-me** ([mattpocock/skills](https://github.com/mattpocock/skills)) | Opcional: afinar el guion del video y la descripción (necesita también `grilling`) |

```bash
cp -r /tmp/claude-skills/engineering/readme-polish ~/.claude/skills/
git clone --depth 1 https://github.com/mattpocock/skills.git /tmp/mp-skills
cp -r /tmp/mp-skills/skills/productivity/grill-me /tmp/mp-skills/skills/productivity/grilling ~/.claude/skills/
```

## No recomendadas para este proyecto
web-artifacts-builder y senior-frontend (React/Next, y Deska no permite build), contract-and-proposal-writer y gc-review (leyes de EE. UU. y la UE), epic-design (landing con scroll), video-director (no da tiempo).
