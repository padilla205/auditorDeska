// Panel de ContratoBlindado. Responsable: alanem.
// Funciona dentro de Deska (window.deska) y en un navegador normal (alternativas abajo).
// Formatos de datos: docs/API.md y backend/app/mock_response.json.
// Nota CSP: nunca uses style="" dentro de innerHTML; las variables CSS se ponen con el.style.setProperty().

import { enableWebModal, openModal, closeModal } from "./web-modal.js";
import { SAMPLE } from "./sample.js";
import { icon } from "./icons.js";

const API = window.API_URL;
const $ = (id) => document.getElementById(id);
const state = { file: null, analysisId: null, risks: [], missing: [], proposals: [], accepted: [], steps: [], pkg: null };

// ---------- Deska o navegador ----------
const inDeska = typeof window.deska !== "undefined";
if (inDeska) await window.deska.ready();
else enableWebModal(); // animación del cuadro de leyes solo en la web

async function saveFile(blob, name) {
  if (inDeska) return window.deska.files.save(blob, name); // en Deska las descargas normales están bloqueadas
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: name });
  a.click();
  URL.revokeObjectURL(a.href);
}
async function copy(text) {
  if (inDeska) return window.deska.clipboard.write(text);
  return navigator.clipboard.writeText(text);
}
function openUrl(url) {
  if (inDeska) return window.deska.openUrl(url);
  window.open(url, "_blank", "noopener");
}
function notify(title, body) {
  if (inDeska) window.deska.notify({ title, body }).catch(() => {});
}

// ---------- API ----------
async function api(path, options = {}) {
  let res;
  for (let attempt = 0; ; attempt++) {
    try {
      res = await fetch(API + path, options);
      if (res.status !== 503 || attempt >= 2) break; // 503 = Render todavía arrancando
    } catch {
      if (attempt >= 2) throw new Error("no hay conexión con el servidor. Revisa tu internet y vuelve a intentar en un minuto.");
    }
    setServerStatus("waking");
    await new Promise((r) => setTimeout(r, 5000));
  }
  if (!res.ok) {
    const detail = await res.json().then((j) => j.detail).catch(() => res.statusText);
    throw new Error(detail || "Error del servidor");
  }
  return res;
}
const postJson = (path, body) =>
  api(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).then((r) => r.json());

// ---------- Utilidades de vista ----------
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const money = (n) => (n == null ? "?" : "$" + Number(n).toLocaleString("es-MX"));
const LEVEL = { alto: "Riesgo alto", medio: "Riesgo medio", bajo: "Riesgo bajo" };
const AGENT_LABEL = { detector: "Detector", mercado: "Mercado", negociador: "Negociador", redactor: "Redactor" };
const STEP_OF = { input: "input", progress: "results", results: "results", final: "final" };
const ORDER = ["input", "results", "final"];

// Reinicia la entrada escalonada (better-motion: solo en cambios de pantalla, que son poco frecuentes)
function replay(el) {
  el.classList.remove("entering");
  void el.offsetWidth;
  el.classList.add("entering");
}
function show(view) {
  $("view-input").classList.remove("first");
  for (const v of ["input", "progress", "results", "final"]) $("view-" + v).hidden = v !== view;
  replay($("view-" + view));
  const current = ORDER.indexOf(STEP_OF[view]);
  document.querySelectorAll(".steps li").forEach((li, i) => {
    li.classList.toggle("done", i < current);
    if (i === current) li.setAttribute("aria-current", "step");
    else li.removeAttribute("aria-current");
  });
  window.scrollTo({ top: 0 });
}
function showError(msg) {
  $("error-text").textContent = msg || "";
  $("error").hidden = !msg;
  if (msg) {
    $("error").scrollIntoView({
      block: "nearest",
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
    });
  }
}
$("error-close").addEventListener("click", () => showError(""));

// ---------- 1. Subir y personalizar ----------
const drop = $("drop");
drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });
drop.addEventListener("dragleave", () => drop.classList.remove("over"));
drop.addEventListener("drop", (e) => {
  e.preventDefault();
  drop.classList.remove("over");
  pickFile(e.dataTransfer.files[0]);
});
drop.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); $("file").click(); } });
$("file").addEventListener("change", (e) => pickFile(e.target.files[0]));

function updateInputHint(customMsg = "") {
  const hint = $("input-hint");
  if (customMsg) {
    hint.innerHTML = icon("check") + " " + esc(customMsg);
    hint.className = "input-hint ready";
    return;
  }
  const len = $("text").value.trim().length;
  if (state.file) {
    hint.innerHTML = icon("check") + " PDF listo para revisar.";
    hint.className = "input-hint ready";
  } else if (len > 0) {
    hint.textContent = `${len.toLocaleString("es-MX")} caracteres escritos · listo para revisar.`;
    hint.className = "input-hint ready";
  } else {
    hint.textContent = "";
    hint.className = "input-hint";
  }
}

function clearFile() {
  state.file = null;
  $("file").value = "";
  $("file-name").textContent = "";
  $("file-pill").hidden = true;
  drop.classList.remove("has-file");
  updateInputHint();
}

function pickFile(file) {
  if (!file) return;
  const isPdf = file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf");
  if (!isPdf) return showError("Por ahora solo aceptamos archivos PDF. También puedes pegar el texto abajo.");
  if (file.size > 5 * 1024 * 1024) return showError("Ese PDF pesa más de 5 MB. Prueba con una versión más ligera o pega el texto.");
  showError("");
  state.file = file;
  const kb = Math.max(1, Math.round(file.size / 1024));
  const sizeLabel = kb >= 1024 ? `${(kb / 1024).toFixed(1)} MB` : `${kb} KB`;
  $("file-name").innerHTML = `${icon("file")} <span>${esc(file.name)} (${sizeLabel})</span>`;
  $("file-pill").hidden = false;
  drop.classList.add("has-file");
  updateInputHint();
}

$("clear-file").addEventListener("click", clearFile);
$("text").addEventListener("input", () => updateInputHint());

$("example").addEventListener("click", () => {
  showError("");
  clearFile();
  $("text").value = SAMPLE;
  updateInputHint("Contrato de ejemplo cargado (app móvil con 7 cláusulas). Dale clic a Revisar.");
  $("analyze").focus();
});

// Botones visuales sincronizados con #role y #tone
document.querySelectorAll(".choice-grid[data-bind]").forEach((grid) => {
  const select = $(grid.dataset.bind);
  grid.addEventListener("click", (e) => {
    const btn = e.target.closest(".choice");
    if (!btn || !select) return;
    select.value = btn.dataset.value;
    grid.querySelectorAll(".choice").forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
  });
});

// ---------- 2. Agentes trabajando ----------
function setProgress(pct, text) {
  $("progress-bar").style.setProperty("--pct", pct + "%");
  $("progress-meter").setAttribute("aria-valuenow", pct);
  if (text) $("progress-status").textContent = text;
}
function setAgent(name, status) {
  const li = document.querySelector(`[data-agent="${name}"]`);
  if (!li) return;
  li.dataset.status = status;
  const badge = li.querySelector(".state");
  badge.textContent = status === "working" ? "Trabajando…" : status === "done" ? "Listo" : "En espera";
  if (status === "working") li.setAttribute("aria-current", "step");
  else li.removeAttribute("aria-current");
  if (matchMedia("(prefers-reduced-motion: no-preference)").matches) {
    badge.getAnimations().forEach((animation) => animation.cancel());
    badge.animate([{ opacity: .55, transform: "translateY(3px)" }, { opacity: 1, transform: "none" }],
      { duration: 180, easing: "cubic-bezier(.2,0,0,1)" });
  }
}
function log(name, steps) {
  const box = document.querySelector(`[data-agent="${name}"] .agent-log`);
  for (const s of steps) {
    state.steps.push(s);
    const li = document.createElement("li");
    li.textContent = s.action;
    box?.append(li);
    const sr = document.createElement("li");
    sr.textContent = `${s.agent}: ${s.action}`;
    $("log").append(sr);
  }
  while (box && box.children.length > 3) box.firstElementChild.remove(); // solo las 3 últimas acciones
}
function resetAgents() {
  state.steps = [];
  document.querySelectorAll("[data-agent]").forEach((li) => {
    delete li.dataset.status;
    li.removeAttribute("aria-current");
    li.querySelector(".state").textContent = "En espera";
    li.querySelector(".agent-log").innerHTML = "";
  });
  $("log").innerHTML = "";
  setProgress(0, state.file ? "Leyendo el PDF y separando cláusulas…" : "Leyendo el texto y separando cláusulas…");
}

$("analyze").addEventListener("click", async () => {
  showError("");
  const text = $("text").value.trim();
  if (!state.file && !text) return showError("Sube un PDF o pega el texto del contrato (o pulsa «Probar ejemplo»).");
  const role = $("role").value, tone = $("tone").value;
  resetAgents();
  show("progress");
  setAgent("detector", "working");
  try {
    const form = new FormData();
    if (state.file) form.append("file", state.file);
    if (text) form.append("text", text);
    const ex = await api("/extract", { method: "POST", body: form }).then((r) => r.json());
    state.analysisId = ex.analysis_id;
    const body = { analysis_id: ex.analysis_id, user_role: role, tone };

    log("detector", ex.steps || []);
    setProgress(25, `Encontramos ${ex.clauses.length} cláusulas. Buscando riesgos legales…`);
    const risks = await postJson("/risks", body);
    log("detector", risks.steps);
    setAgent("detector", "done");

    setProgress(50, "Comparando precio y condiciones con el mercado en México…");
    setAgent("mercado", "working");
    const market = await postJson("/market", body);
    log("mercado", market.steps);
    setAgent("mercado", "done");

    setProgress(75, "Redactando contrapropuestas justas y argumentos…");
    setAgent("negociador", "working");
    const neg = await postJson("/negotiate", body);
    log("negociador", neg.steps);
    setAgent("negociador", "done");

    setProgress(100, "Revisión completa. Preparando tu resumen…");
    state.risks = risks.risks;
    state.missing = risks.missing || [];
    state.proposals = neg.counterproposals;
    renderResults(ex.clauses, risks, market.market);
    notify("Contrato revisado", `${risks.risks.length} cláusulas con riesgo`);
    show("results");
  } catch (err) {
    show("input");
    showError("No se pudo revisar: " + err.message);
  }
});

// ---------- 3. Resultados ----------
function renderVerdict(risks) {
  const s = Number(risks.score) || 0;
  const tier = s < 40 ? "bad" : s < 70 ? "mid" : "good";
  const score = $("score");
  score.style.setProperty("--score", s);
  score.className = "score " + tier;
  score.setAttribute("aria-label", `Calificación del contrato: ${s} de 100`);
  score.innerHTML = `<div class="score-inner"><span class="score-num">${s}</span><span class="score-max">de 100</span></div>`;

  const kicker = $("verdict-kicker");
  kicker.className = "verdict-kicker " + tier;
  kicker.textContent = tier === "bad" ? "Alerta alta" : tier === "mid" ? "Requiere ajustes" : "Buen equilibrio";
  $("verdict-title").textContent = tier === "bad" ? "No firmes así todavía" : tier === "mid" ? "Firma solo con cambios" : "Se ve bastante bien";
  $("summary").textContent = risks.summary;

  const n = { alto: 0, medio: 0, bajo: 0 };
  for (const r of risks.risks) n[r.level] = (n[r.level] || 0) + 1;
  const chips = Object.entries(n).filter(([, k]) => k)
    .map(([lvl, k]) => `<span class="chip ${lvl}">${k} ${esc(LEVEL[lvl].toLowerCase())}</span>`).join("");
  $("counts").innerHTML = chips || `<span class="chip ok">Sin cláusulas riesgosas</span>`;

  // Bitácora persistente de lo que hicieron los agentes
  const stepsBox = $("steps-box");
  if (state.steps.length) {
    stepsBox.hidden = false;
    stepsBox.open = false;
    $("steps-count").textContent = `Ver qué revisaron tus agentes (${state.steps.length} acciones)`;
    $("steps-list").innerHTML = state.steps.map((st) => `
      <li>
        <span class="step-tag">${esc(AGENT_LABEL[st.agent] || st.agent)}</span>
        <span>${esc(st.action)}</span>
      </li>`).join("");
  } else {
    stepsBox.hidden = true;
  }
}

function renderMarket(m) {
  const box = $("market");
  box.hidden = !m;
  if (!m) return;

  const hasRange = m.market_min != null && m.market_max != null && m.offered_price != null;
  const top = Math.max(m.market_max || 0, m.offered_price || 0) * 1.12 || 1;
  const pct = (v) => Math.min(96, Math.max(4, (v / top) * 100)) + "%";
  const word = {
    bajo: "Por debajo del mercado",
    justo: "Dentro del mercado",
    alto: "Por encima del mercado",
  }[m.verdict] || (m.verdict || "");
  const okPin = m.verdict === "justo" || m.verdict === "alto";

  box.innerHTML = `
    <div class="market-head">
      <h3 class="section-title">${icon("chart")} Comparación de precio</h3>
      ${m.service_type ? `<span class="market-tag">${esc(m.service_type)}</span>` : ""}
    </div>
    ${m.offered_price != null ? `
      <div class="market-stats">
        <div class="stat-box ${m.verdict ? "accent-" + esc(m.verdict) : ""}">
          <span class="stat-label">Te ofrecen</span>
          <span class="stat-val">${money(m.offered_price)} ${esc(m.currency)}</span>
          ${word ? `<span class="stat-sub verdict-${esc(m.verdict)}">${esc(word)}</span>` : ""}
        </div>
        ${hasRange ? `
          <div class="stat-box">
            <span class="stat-label">Rango orientativo en México</span>
            <span class="stat-val">${money(m.market_min)} – ${money(m.market_max)}</span>
            <span class="stat-sub muted">${esc(m.currency)} (referencia)</span>
          </div>` : ""}
      </div>` : ""}
    ${hasRange ? `
      <div class="range-wrap" aria-hidden="true">
        <div class="range ${okPin ? "ok-pin" : ""}">
          <div class="band"></div>
          <div class="pin"></div>
        </div>
        <div class="range-legend ${okPin ? "ok-pin" : ""}">
          <span class="dot-you">Tu oferta: <b>${money(m.offered_price)}</b></span>
          <span class="dot-band">Rango normal: <b>${money(m.market_min)} – ${money(m.market_max)}</b></span>
        </div>
      </div>` : ""}
    ${(m.typical_terms || []).length ? `
      <p class="terms-heading">Condiciones usuales en México</p>
      <ul class="terms">${m.typical_terms.map((t) => `<li>${icon("check")}<span>${esc(t)}</span></li>`).join("")}</ul>` : ""}
    ${m.notes ? `<p class="market-notes">${esc(m.notes)}</p>` : ""}
    ${m.sources?.length ? `<p class="source">Fuente: ${m.sources.map(esc).join(" · ")}</p>` : ""}`;

  if (hasRange) {
    const range = box.querySelector(".range");
    range.style.setProperty("--from", pct(m.market_min));
    range.style.setProperty("--to", pct(m.market_max));
    range.style.setProperty("--at", pct(m.offered_price));
  }
}

function renderResults(clauses, risks, market) {
  renderVerdict(risks);
  renderMarket(market);

  const byClause = risks.risks.reduce((acc, r) => ((acc[r.clause_id] ||= []).push(r), acc), {});
  const proposal = Object.fromEntries(state.proposals.map((p) => [p.clause_id, p]));
  const riskyClausesCount = clauses.filter((c) => (byClause[c.id] || []).length > 0).length;

  $("clauses").innerHTML = clauses.map((c, idx) => {
    const rs = byClause[c.id] || [];
    const level = ["alto", "medio", "bajo"].find((l) => rs.some((r) => r.level === l));
    let text = esc(c.text);
    for (const r of rs) {
      if (r.quote) {
        const quoted = esc(r.quote);
        text = text.replace(quoted, `<mark id="q-${risks.risks.indexOf(r)}" class="m-${r.level}">${quoted}</mark>`);
      }
    }
    const p = proposal[c.id];
    const clauseLabel = c.number ? `Cláusula ${c.number}` : `Cláusula ${idx + 1}`;
    const statusBadge = level
      ? `<span class="badge ${level}">${esc(LEVEL[level])}</span>`
      : `<span class="badge ok">${icon("check")} Sin problema</span>`;

    return `
      <article class="clause ${level ? "risk-" + level : ""}">
        <div class="clause-head">
          <span class="clause-num">${esc(clauseLabel)}</span>
          ${statusBadge}
        </div>
        <p class="clause-text">${text}</p>
        ${rs.map((r) => `
          <details class="note finding">
            <summary class="note-title">${esc(r.title)}</summary>
            <div class="finding-content">
            <div class="note-badges">
              <span class="badge ${r.level}">${esc(LEVEL[r.level] || r.level)}</span>
              ${r.possibly_void ? `<span class="badge void">Posiblemente nula</span>` : ""}
            </div>
            <p class="note-body">${esc(r.explanation)}</p>
            <div class="note-actions">
              <button type="button" class="chip-btn see-quote" data-risk="${risks.risks.indexOf(r)}">${icon("search")} Ver en el contrato</button>
              ${r.legal_basis.map((l) =>
                `<button type="button" class="law" data-url="${esc(l.url)}" data-law="${esc(l.law)}" data-article="${esc(l.article)}" data-summary="${esc(l.summary)}" title="${esc(l.summary)}">${icon("scale")}${esc(l.law)} art. ${esc(l.article)}</button>`).join("")}
            </div>
            </div>
          </details>`).join("")}
        ${p ? `
          <div class="proposal-card">
            <div class="proposal-top">
              <label class="proposal-toggle">
                <input type="checkbox" data-accept="${esc(c.id)}" checked aria-label="Incluir este cambio en el contrato corregido">
                <span class="proposal-lbl">Incluir este cambio</span>
              </label>
              <button type="button" class="btn icon-btn mini copy-prop" data-clause="${esc(c.id)}" aria-label="Copiar cláusula propuesta">
                <span class="i-copy">${icon("copy")} Copiar</span>
                <span class="i-done">${icon("check")} Copiada</span>
              </button>
            </div>
            <p class="proposal-text">${esc(p.proposed)}</p>
            ${p.rationale ? `<p class="proposal-why"><strong>Por qué conviene:</strong> ${esc(p.rationale)}</p>` : ""}
          </div>` : ""}
      </article>`;
  }).join("");

  // Las cláusulas entran una tras otra (máximo 6 escalones para no hacer esperar)
  $("clauses").querySelectorAll(".clause").forEach((el, i) => el.style.setProperty("--i", Math.min(i, 6)));
  replay($("clauses"));
  $("clauses").classList.remove("only-risks");
  $("only-risks").setAttribute("aria-pressed", "false");
  $("only-risks").querySelector("span").textContent = `Solo con riesgo (${riskyClausesCount})`;
  renderMissing();
  setupTabs();
  $("only-risks").hidden = riskyClausesCount === 0 || riskyClausesCount === clauses.length;
  $("toggle-all").hidden = state.proposals.length === 0;
  updateDraftCount();
}

// ---------- Botones de la revisión ----------
const boxes = () => [...document.querySelectorAll("[data-accept]")];
function updateDraftCount() {
  const all = boxes();
  const n = all.filter((b) => b.checked).length;
  all.forEach((b) => {
    const lbl = b.closest(".proposal-toggle")?.querySelector(".proposal-lbl");
    if (lbl) lbl.textContent = b.checked ? "Incluir este cambio" : "Dejar como está";
  });
  $("selection-summary").textContent = all.length
    ? `${n} de ${all.length} cambio${all.length === 1 ? "" : "s"} seleccionado${n === 1 ? "" : "s"}`
    : "No se requieren cambios obligatorios";
  $("make-draft").querySelector("span").textContent = n
    ? `Generar contrato con ${n} cambio${n === 1 ? "" : "s"}`
    : "Generar contrato sin cambios";
  $("toggle-all").querySelector("span").textContent = n === all.length ? "Desmarcar todos" : "Seleccionar todos";
}
$("clauses").addEventListener("change", (e) => { if (e.target.matches("[data-accept]")) updateDraftCount(); });
$("toggle-all").addEventListener("click", () => {
  const allChecked = boxes().every((b) => b.checked);
  boxes().forEach((b) => (b.checked = !allChecked));
  updateDraftCount();
});
$("only-risks").addEventListener("click", (e) => {
  const on = $("clauses").classList.toggle("only-risks");
  e.currentTarget.setAttribute("aria-pressed", String(on));
});

// Lo que le falta al contrato: tarjetas con la cláusula nueva propuesta (se agrega al final si se marca)
function renderMissing() {
  const box = $("missing");
  const props = Object.fromEntries(state.proposals.map((p) => [p.clause_id, p]));
  const items = state.missing.filter((m) => props[m.id]);
  $("missing-section").hidden = items.length === 0;
  box.innerHTML = items.map((m) => {
    const p = props[m.id];
    return `
      <article class="missing-item">
        <div class="clause-head">
          <span class="clause-num">${icon("shield")} Falta</span>
          <span class="badge missing-badge">Cláusula nueva</span>
        </div>
        <strong class="note-title">${esc(m.title)}</strong>
        <p class="note-body">${esc(m.explanation)}</p>
        ${m.legal_basis.length ? `<div class="note-actions">${m.legal_basis.map((l) =>
          `<button type="button" class="law" data-url="${esc(l.url)}" data-law="${esc(l.law)}" data-article="${esc(l.article)}" data-summary="${esc(l.summary)}" title="${esc(l.summary)}">${icon("scale")}${esc(l.law)} art. ${esc(l.article)}</button>`).join("")}</div>` : ""}
        <div class="proposal-card">
          <div class="proposal-top">
            <label class="proposal-toggle">
              <input type="checkbox" data-accept="${esc(m.id)}" checked aria-label="Agregar esta cláusula al contrato corregido">
              <span class="proposal-lbl">Agregar al contrato</span>
            </label>
            <button type="button" class="btn icon-btn mini copy-prop" data-clause="${esc(m.id)}" aria-label="Copiar cláusula nueva">
              <span class="i-copy">${icon("copy")} Copiar</span>
              <span class="i-done">${icon("check")} Copiada</span>
            </button>
          </div>
          <p class="proposal-text">${esc(p.proposed)}</p>
          ${p.rationale ? `<p class="proposal-why"><strong>Por qué conviene:</strong> ${esc(p.rationale)}</p>` : ""}
        </div>
      </article>`;
  }).join("");
  updateDraftCount();
}

function onReviewClick(e) {
  const sq = e.target.closest(".see-quote");
  if (sq) return showEvidence(Number(sq.dataset.risk), sq);
  const cp = e.target.closest(".copy-prop");
  if (cp) {
    const p = state.proposals.find((x) => x.clause_id === cp.dataset.clause);
    return copyWithFeedback(cp, p?.proposed || "");
  }
  const chip = e.target.closest(".law");
  if (!chip) return;
  if (inDeska) return openUrl(chip.dataset.url); // en Deska: abre la ley oficial
  // En la web: cuadro animado con el artículo
  $("law-title").textContent = `${chip.dataset.law}, artículo ${chip.dataset.article}`;
  $("law-summary").textContent = chip.dataset.summary;
  $("law-modal").dataset.url = chip.dataset.url;
  openModal($("law-modal"), chip);
}
$("clauses").addEventListener("click", onReviewClick);
$("missing").addEventListener("click", onReviewClick);
$("missing").addEventListener("change", (e) => { if (e.target.matches("[data-accept]")) updateDraftCount(); });

$("pdf-marked").addEventListener("click", (e) => download(`/annotated/${state.analysisId}`, "ContratoBlindado_Reporte_Revision.pdf", e.currentTarget));

$("make-draft").addEventListener("click", async () => {
  const accepted = [...document.querySelectorAll("[data-accept]:checked")].map((i) => i.dataset.accept);
  state.accepted = accepted;
  $("rehearsal").innerHTML = "";
  $("rehearse-btn").hidden = false;
  $("make-draft").disabled = true;
  $("make-draft").querySelector("span").textContent = "El Redactor está armando tu contrato…";
  try {
    const out = await postJson("/draft", { analysis_id: state.analysisId, accepted_clause_ids: accepted, tone: $("tone").value });
    state.pkg = out.package;
    $("corrected-preview").textContent = out.package.corrected_contract;
    $("email").textContent = out.package.email_message;
    $("whatsapp").textContent = out.package.whatsapp_message;
    $("final-subtitle").textContent = accepted.length
      ? `Aplicamos ${accepted.length} cambio${accepted.length === 1 ? "" : "s"} a tu contrato. Descárgalo y envía uno de estos mensajes.`
      : "Tu contrato y tus mensajes están listos para descargar o copiar.";
    show("final");
  } catch (err) {
    showError("No se pudo generar: " + err.message);
  } finally {
    $("make-draft").disabled = false;
    updateDraftCount();
  }
});

// ---------- 4. Final ----------
$("dl-docx").addEventListener("click", (e) => download(`/download/${state.analysisId}`, "contrato_corregido.docx", e.currentTarget));
$("dl-pdf-final").addEventListener("click", (e) => download(`/annotated/${state.analysisId}`, "ContratoBlindado_Reporte_Revision.pdf", e.currentTarget));

async function download(path, name, btn) {
  const label = btn?.querySelector("span");
  const prev = label?.textContent;
  if (btn) btn.disabled = true;
  if (label) label.textContent = "Preparando archivo…";
  try {
    showError("");
    await saveFile(await api(path).then((r) => r.blob()), name);
  } catch (err) {
    showError("No se pudo descargar: " + err.message);
  } finally {
    if (btn) btn.disabled = false;
    if (label && prev) label.textContent = prev;
  }
}

async function copyWithFeedback(btn, text) {
  try {
    await copy(text);
    btn.classList.add("copied");
    setTimeout(() => btn.classList.remove("copied"), 1600);
  } catch {
    showError("No se pudo copiar. Selecciona el texto y cópialo a mano.");
  }
}
$("copy-contract").addEventListener("click", (e) => copyWithFeedback(e.currentTarget, state.pkg?.corrected_contract || ""));
$("copy-email").addEventListener("click", (e) => copyWithFeedback(e.currentTarget, state.pkg?.email_message || ""));
$("copy-wa").addEventListener("click", (e) => copyWithFeedback(e.currentTarget, state.pkg?.whatsapp_message || ""));
$("send-wa").addEventListener("click", () => openUrl("https://wa.me/?text=" + encodeURIComponent(state.pkg?.whatsapp_message || "")));
$("back").addEventListener("click", () => show("results"));
$("restart").addEventListener("click", () => {
  if (state.analysisId) api(`/analysis/${encodeURIComponent(state.analysisId)}`, { method: "DELETE" }).catch(() => {});
  Object.assign(state, { file: null, analysisId: null, risks: [], missing: [], proposals: [], accepted: [], steps: [], pkg: null });
  clearFile();
  $("text").value = "";
  updateInputHint();
  showError("");
  show("input");
});

// ---------- Prueba: "Ver en el contrato" ----------
// Muestra el recorte real del documento (con su recuadro) para que el usuario compruebe que sí lo dice.
async function showEvidence(i, origin) {
  const r = state.risks[i];
  if (!r) return;
  const modal = $("quote-modal");
  modal.dataset.risk = i;
  modal.dataset.level = r.level;
  $("quote-title").textContent = r.title;
  $("quote-text").textContent = `“${r.quote}”`;
  $("quote-page").textContent = "Buscando esta frase en tu documento…";
  $("quote-shot").hidden = true;
  $("quote-img").removeAttribute("src");
  openModal(modal, origin);
  try {
    const ev = await api(`/evidence/${state.analysisId}/${i}`).then((x) => x.json());
    if (modal.dataset.risk !== String(i)) return; // el usuario ya abrió otra
    if (!ev.found) {
      $("quote-page").textContent = "Esta es la frase exacta de tu contrato:";
      return;
    }
    $("quote-page").textContent = `Página ${ev.page} de ${ev.pages} de tu documento`;
    $("quote-img").onload = () => { $("quote-shot").hidden = false; };
    $("quote-img").onerror = () => { $("quote-shot").hidden = true; };
    $("quote-img").src = ev.image;
  } catch {
    $("quote-page").textContent = "Esta es la frase exacta de tu contrato:";
  }
}
$("quote-close").addEventListener("click", () => closeModal($("quote-modal")));
$("quote-x").addEventListener("click", () => closeModal($("quote-modal")));
$("quote-modal").addEventListener("click", (e) => { if (e.target === $("quote-modal")) closeModal($("quote-modal")); });
$("quote-modal").addEventListener("close", () => $("quote-modal").removeAttribute("style"));
$("quote-goto").addEventListener("click", () => {
  showTab("clauses");
  const mark = $("q-" + $("quote-modal").dataset.risk);
  $("quote-modal").close();
  $("quote-modal").removeAttribute("style");
  if (!mark) return;
  $("clauses").classList.remove("only-risks");
  $("only-risks").setAttribute("aria-pressed", "false");
  mark.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  mark.classList.remove("flash");
  void mark.offsetWidth;
  mark.classList.add("flash");
});

// ---------- Cuadro del artículo de ley (solo web) ----------
$("law-close").addEventListener("click", () => closeModal($("law-modal")));
$("law-x").addEventListener("click", () => closeModal($("law-modal")));
$("law-open").addEventListener("click", () => openUrl($("law-modal").dataset.url));
$("law-modal").addEventListener("click", (e) => { if (e.target === $("law-modal")) closeModal($("law-modal")); });
$("law-modal").addEventListener("close", () => $("law-modal").removeAttribute("style"));

// Entrada de la primera pantalla
$("view-input").classList.add("first");   // secuencia de carga (solo la primera vez, ver mono.css)
replay($("view-input"));

// ---------- Encabezado ----------
$("repo-link").addEventListener("click", () => openUrl("https://github.com/padilla205/auditorDeska"));
// Sombra del encabezado solo cuando la página ya se desplazó
const topbar = document.querySelector(".topbar");
const onScroll = () => topbar.classList.toggle("scrolled", scrollY > 8);
addEventListener("scroll", onScroll, { passive: true });
onScroll();

// Enlaces externos del pie de página: en Deska se abren con deska.openUrl y en la web en otra pestaña
document.querySelectorAll('.site-footer a[href^="http"]').forEach((a) => a.addEventListener("click", (e) => {
  e.preventDefault();
  openUrl(a.href);
}));

// ---------- Modo claro / oscuro ----------
function currentTheme() { return document.documentElement.dataset.theme || "light"; }
function labelTheme() {
  $("theme-toggle").setAttribute("aria-label", currentTheme() === "dark" ? "Cambiar a modo claro" : "Cambiar a modo oscuro");
}
$("theme-toggle").addEventListener("click", () => {
  const next = currentTheme() === "dark" ? "light" : "dark";
  const root = document.documentElement;
  const apply = () => {
    root.dataset.theme = next;
    try { localStorage.setItem("cb-theme", next); } catch { /* sin almacenamiento */ }
    labelTheme();
  };
  root.classList.add("theme-switching");          // sin transiciones de color durante el cambio
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!document.startViewTransition || reduce) {  // navegador sin soporte o movimiento reducido: cambio directo
    apply();
    void root.offsetWidth;
    requestAnimationFrame(() => root.classList.remove("theme-switching"));
    return;
  }
  // El tema nuevo se revela en un círculo que crece desde el botón (View Transitions + clip-path en mono.css)
  const r = $("theme-toggle").getBoundingClientRect();
  const x = r.left + r.width / 2, y = r.top + r.height / 2;
  root.style.setProperty("--vt-x", `${x}px`);
  root.style.setProperty("--vt-y", `${y}px`);
  root.style.setProperty("--vt-r", `${Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))}px`);
  const vt = document.startViewTransition(apply);
  vt.finished.finally(() => root.classList.remove("theme-switching"));
});
labelTheme();

// ---------- Pestañas de resultados (Cláusulas / Precio / Faltan) ----------
// Solo muestran u ocultan secciones que ya existen (clase .tab-off); no cambian cómo se generan.
const TABS = { clauses: "panel-clauses", market: "market", missing: "missing-section" };
function showTab(name, focus = false) {
  for (const [key, panel] of Object.entries(TABS)) {
    const on = key === name;
    $(panel).classList.toggle("tab-off", !on);
    const tab = $("tab-" + key);
    tab.setAttribute("aria-selected", String(on));
    tab.tabIndex = on ? 0 : -1;
    if (on && focus) tab.focus();
  }
  replay($(TABS[name]));
}
function setupTabs() {
  const risky = new Set(state.risks.map((r) => r.clause_id)).size;
  $("tab-count-clauses").textContent = risky || "";
  const nMissing = $("missing").querySelectorAll(".missing-item").length;
  $("tab-count-missing").textContent = nMissing || "";
  $("tab-market").hidden = $("market").hidden;          // sin datos de mercado no hay pestaña
  $("tab-missing").hidden = nMissing === 0;
  showTab("clauses");
}
document.querySelector(".tabs").addEventListener("click", (e) => {
  const tab = e.target.closest("[data-tab]");
  if (tab) showTab(tab.dataset.tab);
});
document.querySelector(".tabs").addEventListener("keydown", (e) => {
  if (!["ArrowRight", "ArrowLeft"].includes(e.key)) return;
  const tabs = [...document.querySelectorAll(".tabs [data-tab]")].filter((x) => !x.hidden);
  const i = tabs.findIndex((x) => x.getAttribute("aria-selected") === "true");
  const next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
  showTab(next.dataset.tab, true);
});

// ---------- Ensaya la negociación ----------
// Un agente responde como la otra parte (objeciones probables) y te da la respuesta con argumento.
$("rehearse-btn").addEventListener("click", async (e) => {
  const btn = e.currentTarget;
  btn.disabled = true;
  btn.querySelector("span").textContent = "Pensando como la otra parte…";
  showError("");
  try {
    const out = await postJson("/rehearse", {
      analysis_id: state.analysisId, accepted_clause_ids: state.accepted,
      tone: $("tone").value, user_role: $("role").value,
    });
    renderRehearsal(out.objections);
    btn.hidden = true;
  } catch (err) {
    showError("No se pudo ensayar: " + err.message);
  } finally {
    btn.disabled = false;
    btn.querySelector("span").textContent = "Ensayar con la otra parte";
  }
});
function renderRehearsal(objections) {
  const box = $("rehearsal");
  if (!objections.length) {
    box.innerHTML = `<p class="muted">No encontramos objeciones fuertes: tus cambios son razonables.</p>`;
    return;
  }
  box.innerHTML = objections.map((o, i) => `
    <div class="turn">
      <div class="bubble them"><span class="who">La otra parte</span>${esc(o.objection)}</div>
      <div class="bubble you">
        <span class="who">Tú puedes responder</span>${esc(o.reply)}
        <div class="bubble-actions">
          ${o.legal_basis.map((l) => `<button type="button" class="law" data-url="${esc(l.url)}" data-law="${esc(l.law)}" data-article="${esc(l.article)}" data-summary="${esc(l.summary)}" title="${esc(l.summary)}">${icon("scale")}${esc(l.law)} art. ${esc(l.article)}</button>`).join("")}
          <button type="button" class="btn icon-btn mini copy-reply" data-i="${i}" aria-label="Copiar respuesta">
            <span class="i-copy">${icon("copy")} Copiar</span><span class="i-done">${icon("check")} Copiada</span>
          </button>
        </div>
      </div>
    </div>`).join("");
  box._objections = objections;
  box.querySelectorAll(".turn").forEach((el, i) => el.style.setProperty("--i", Math.min(i, 4)));
  replay(box);
}
$("rehearsal").addEventListener("click", (e) => {
  const cr = e.target.closest(".copy-reply");
  if (cr) return copyWithFeedback(cr, $("rehearsal")._objections?.[Number(cr.dataset.i)]?.reply || "");
  if (e.target.closest(".law")) onReviewClick(e);
});

// ---------- Despertar el servidor al abrir el panel ----------
// Render (gratis) se duerme tras 15 min sin uso y tarda hasta ~1 min en despertar. Lo despertamos
// en cuanto se abre el panel, para que al subir el contrato ya esté listo.
let statusTimer;
function setServerStatus(kind) {
  const el = $("server-status");
  clearTimeout(statusTimer);
  if (kind === "hidden") { el.hidden = true; return; }
  el.dataset.kind = kind;
  $("server-status-text").textContent = kind === "waking"
    ? "Despertando el servidor… puede tardar hasta un minuto la primera vez."
    : kind === "ready" ? "Servidor listo" : "No pudimos conectar con el servidor. Revisa tu internet.";
  el.hidden = false;
  if (kind === "ready") statusTimer = setTimeout(() => setServerStatus("hidden"), 2500);
}
async function warmUp() {
  const slow = setTimeout(() => setServerStatus("waking"), 1500); // si responde rápido, no se muestra nada
  const until = Date.now() + 120000;
  while (Date.now() < until) {
    try {
      const r = await fetch(API + "/health", { cache: "no-store" });
      if (r.ok) {
        clearTimeout(slow);
        if (!$("server-status").hidden) setServerStatus("ready");
        return;
      }
    } catch { /* sigue intentando */ }
    await new Promise((r) => setTimeout(r, 4000));
  }
  clearTimeout(slow);
  setServerStatus("offline");
}
warmUp();
