// Panel de ContratoBlindado. Responsable: alanem.
// Funciona dentro de Deska (window.deska) y en un navegador normal (alternativas abajo).
// Formatos de datos: docs/API.md y backend/app/mock_response.json.
// Nota CSP: nunca uses style="" dentro de innerHTML; las variables CSS se ponen con el.style.setProperty().

import { enableWebModal, openModal, closeModal } from "./web-modal.js";
import { SAMPLE } from "./sample.js";
import { icon } from "./icons.js";

const API = window.API_URL;
const $ = (id) => document.getElementById(id);
const state = { file: null, analysisId: null, risks: [], proposals: [], pkg: null };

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
  try {
    res = await fetch(API + path, options);
  } catch {
    throw new Error("no hay conexión con el servidor. Si es la primera vez en un rato, espera un minuto (se está despertando) y vuelve a intentar.");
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
const STEP_OF = { input: "input", progress: "results", results: "results", final: "final" };
const ORDER = ["input", "results", "final"];

// Reinicia la entrada escalonada (better-motion: solo en cambios de pantalla, que son poco frecuentes)
function replay(el) {
  el.classList.remove("entering");
  void el.offsetWidth;
  el.classList.add("entering");
}
function show(view) {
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
  $("error").textContent = msg;
  $("error").hidden = !msg;
}

// ---------- 1. Subir ----------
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
function pickFile(file) {
  if (!file) return;
  if (file.type !== "application/pdf") return showError("Por ahora solo aceptamos PDF. También puedes pegar el texto abajo.");
  showError("");
  state.file = file;
  $("file-name").innerHTML = icon("file") + " " + esc(file.name);
}
$("example").addEventListener("click", () => {
  $("text").value = SAMPLE;
  $("text").focus();
});

// ---------- 2. Agentes trabajando ----------
function setAgent(name, status) {
  const li = document.querySelector(`[data-agent="${name}"]`);
  if (!li) return;
  li.dataset.status = status; // working | done
  li.querySelector(".state").textContent = status === "working" ? "Trabajando…" : status === "done" ? "Listo" : "En espera";
}
function log(name, steps) {
  const box = document.querySelector(`[data-agent="${name}"] .agent-log`);
  for (const s of steps) {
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
  document.querySelectorAll("[data-agent]").forEach((li) => {
    delete li.dataset.status;
    li.querySelector(".state").textContent = "En espera";
    li.querySelector(".agent-log").innerHTML = "";
  });
  $("log").innerHTML = "";
}

$("analyze").addEventListener("click", async () => {
  showError("");
  const text = $("text").value.trim();
  if (!state.file && !text) return showError("Sube un PDF o pega el texto del contrato (o prueba el ejemplo).");
  const role = $("role").value, tone = $("tone").value;
  resetAgents();
  show("progress");
  try {
    const form = new FormData();
    if (state.file) form.append("file", state.file);
    if (text) form.append("text", text);
    const ex = await api("/extract", { method: "POST", body: form }).then((r) => r.json());
    state.analysisId = ex.analysis_id;
    const body = { analysis_id: ex.analysis_id, user_role: role, tone };

    setAgent("detector", "working");
    const risks = await postJson("/risks", body);
    log("detector", risks.steps); setAgent("detector", "done");

    setAgent("mercado", "working");
    const market = await postJson("/market", body);
    log("mercado", market.steps); setAgent("mercado", "done");

    setAgent("negociador", "working");
    const neg = await postJson("/negotiate", body);
    log("negociador", neg.steps); setAgent("negociador", "done");

    state.risks = risks.risks;
    state.proposals = neg.counterproposals;
    renderResults(ex.clauses, risks, market.market);
    notify("Contrato revisado", `${risks.risks.length} cláusulas con riesgo`);
    await new Promise((r) => setTimeout(r, 450)); // deja ver el último "Listo"
    show("results");
  } catch (err) {
    show("input");
    showError("No se pudo revisar: " + err.message);
  }
});

// ---------- 3. Resultados ----------
function renderVerdict(risks) {
  const s = Number(risks.score) || 0;
  const score = $("score");
  score.dataset.score = s;
  score.style.setProperty("--score", s);
  score.className = "score " + (s < 40 ? "bad" : s < 70 ? "mid" : "good");
  score.setAttribute("aria-label", `Calificación del contrato: ${s} de 100`);
  $("verdict-title").textContent = s < 40 ? "No firmes así" : s < 70 ? "Firma con cambios" : "Se ve bien";
  $("summary").textContent = risks.summary;
  const n = { alto: 0, medio: 0, bajo: 0 };
  for (const r of risks.risks) n[r.level] = (n[r.level] || 0) + 1;
  $("counts").innerHTML = Object.entries(n).filter(([, k]) => k)
    .map(([lvl, k]) => `<span class="chip ${lvl}">${k} ${esc(LEVEL[lvl].toLowerCase())}</span>`).join("");
}

function renderMarket(m) {
  const box = $("market");
  box.hidden = !m;
  if (!m) return;
  const top = Math.max(m.market_max || 0, m.offered_price || 0) * 1.12 || 1;
  const pct = (v) => Math.min(98, Math.max(2, (v / top) * 100)) + "%";
  const word = { bajo: "por debajo del mercado", justo: "dentro del mercado", alto: "por encima del mercado" }[m.verdict] || m.verdict;
  const hasRange = m.market_min != null && m.market_max != null && m.offered_price != null;
  box.innerHTML = `
    <h3 class="section-title">${icon("chart")} Tu precio</h3>
    ${m.offered_price != null && m.verdict
      ? `<p class="big-line"><b>${money(m.offered_price)} ${esc(m.currency)}</b>: <b class="verdict-${esc(m.verdict)}">${esc(word)}</b></p>`
      : `<p class="big-line"><b>${esc(m.service_type)}</b>${m.notes ? ": " + esc(m.notes) : ""}</p>`}
    ${hasRange ? `<div class="range" aria-hidden="true">
      <div class="band"><span>Normal: ${money(m.market_min)}–${money(m.market_max)}</span></div>
      <div class="pin"><span>Tú: ${money(m.offered_price)}</span></div>
    </div>` : ""}
    <ul class="terms">${(m.typical_terms || []).map((t) => `<li>${icon("check")}${esc(t)}</li>`).join("")}</ul>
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
  $("clauses").innerHTML = clauses.map((c) => {
    const rs = byClause[c.id] || [];
    const level = ["alto", "medio", "bajo"].find((l) => rs.some((r) => r.level === l));
    let text = esc(c.text);
    for (const r of rs) text = text.replace(esc(r.quote), `<mark id="q-${risks.risks.indexOf(r)}" class="m-${r.level}">${esc(r.quote)}</mark>`);
    const p = proposal[c.id];
    return `
      <article class="clause ${level ? "risk-" + level : ""}">
        <p><span class="num">${esc(c.number || "")}</span> ${text}</p>
        ${rs.map((r) => `
          <div class="note">
            <span class="badge ${r.level}">${esc(LEVEL[r.level] || r.level)}</span>
            ${r.possibly_void ? `<span class="badge void">Posiblemente nula</span>` : ""}
            <strong class="note-title">${esc(r.title)}</strong>
            <p>${esc(r.explanation)}</p>
            <button class="chip-btn see-quote" data-risk="${risks.risks.indexOf(r)}">${icon("search")} Ver en el contrato</button>
            <div class="laws">${r.legal_basis.map((l) =>
              `<button class="law" data-url="${esc(l.url)}" data-law="${esc(l.law)}" data-article="${esc(l.article)}" data-summary="${esc(l.summary)}" title="${esc(l.summary)}">${icon("scale")}${esc(l.law)} art. ${esc(l.article)}</button>`).join("")}</div>
          </div>`).join("")}
        ${p ? `
          <label class="proposal">
            <input type="checkbox" data-accept="${esc(c.id)}" checked aria-label="Pedir este cambio">
            <span><span class="lbl">Pedir cambio</span>${esc(p.proposed)}<span class="why">${esc(p.rationale)}</span></span>
          </label>
          <button class="btn icon-btn mini copy-prop" data-clause="${esc(c.id)}" aria-label="Copiar la cláusula propuesta"><span class="i-copy">${icon("copy")} Copiar propuesta</span><span class="i-done">${icon("check")} Copiada</span></button>` : ""}
      </article>`;
  }).join("");
  // Las cláusulas entran una tras otra (máximo 6 escalones para no hacer esperar)
  $("clauses").querySelectorAll(".clause").forEach((el, i) => el.style.setProperty("--i", Math.min(i, 6)));
  replay($("clauses"));
  $("clauses").classList.remove("only-risks");
  $("only-risks").setAttribute("aria-pressed", "false");
  updateDraftCount();
}

// ---------- Botones de la revisión ----------
const boxes = () => [...document.querySelectorAll("[data-accept]")];
function updateDraftCount() {
  const n = boxes().filter((b) => b.checked).length;
  $("make-draft").querySelector("span").textContent = n ? `Generar contrato con ${n} cambio${n === 1 ? "" : "s"}` : "Generar contrato sin cambios";
  $("toggle-all").querySelector("span").textContent = n === boxes().length ? "Quitar todos" : "Marcar todos";
}
$("clauses").addEventListener("change", (e) => { if (e.target.matches("[data-accept]")) updateDraftCount(); });
$("toggle-all").addEventListener("click", () => {
  const all = boxes().every((b) => b.checked);
  boxes().forEach((b) => (b.checked = !all));
  updateDraftCount();
});
$("only-risks").addEventListener("click", (e) => {
  const on = $("clauses").classList.toggle("only-risks");
  e.currentTarget.setAttribute("aria-pressed", String(on));
});

$("clauses").addEventListener("click", (e) => {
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
});

$("pdf-marked").addEventListener("click", () => download(`/annotated/${state.analysisId}`, "contrato_marcado.pdf"));

$("make-draft").addEventListener("click", async () => {
  const accepted = [...document.querySelectorAll("[data-accept]:checked")].map((i) => i.dataset.accept);
  $("make-draft").disabled = true;
  $("make-draft").querySelector("span").textContent = "El Redactor está escribiendo…";
  try {
    const out = await postJson("/draft", { analysis_id: state.analysisId, accepted_clause_ids: accepted, tone: $("tone").value });
    state.pkg = out.package;
    $("email").textContent = out.package.email_message;
    $("whatsapp").textContent = out.package.whatsapp_message;
    show("final");
  } catch (err) {
    showError("No se pudo generar: " + err.message);
  } finally {
    $("make-draft").disabled = false;
    updateDraftCount();
  }
});

// ---------- 4. Final ----------
$("dl-docx").addEventListener("click", () => download(`/download/${state.analysisId}`, "contrato_corregido.docx"));
async function download(path, name) {
  try {
    showError("");
    await saveFile(await api(path).then((r) => r.blob()), name);
  } catch (err) {
    showError("No se pudo descargar: " + err.message);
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
$("copy-email").addEventListener("click", (e) => copyWithFeedback(e.currentTarget, state.pkg.email_message));
$("copy-wa").addEventListener("click", (e) => copyWithFeedback(e.currentTarget, state.pkg.whatsapp_message));
$("send-wa").addEventListener("click", () => openUrl("https://wa.me/?text=" + encodeURIComponent(state.pkg.whatsapp_message)));
$("back").addEventListener("click", () => show("results"));
$("restart").addEventListener("click", () => {
  Object.assign(state, { file: null, analysisId: null, risks: [], proposals: [], pkg: null });
  $("file-name").textContent = "";
  $("file").value = "";
  $("text").value = "";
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
  $("quote-page").textContent = "Buscando en tu documento…";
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
$("quote-modal").addEventListener("click", (e) => { if (e.target === $("quote-modal")) closeModal($("quote-modal")); });
$("quote-modal").addEventListener("close", () => $("quote-modal").removeAttribute("style"));
$("quote-goto").addEventListener("click", () => {
  const mark = $("q-" + $("quote-modal").dataset.risk);
  $("quote-modal").close();
  $("quote-modal").removeAttribute("style");
  if (!mark) return;
  $("clauses").classList.remove("only-risks");
  mark.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  mark.classList.remove("flash");
  void mark.offsetWidth;
  mark.classList.add("flash");
});

// ---------- Cuadro del artículo de ley (solo web) ----------
$("law-close").addEventListener("click", () => closeModal($("law-modal")));
$("law-open").addEventListener("click", () => openUrl($("law-modal").dataset.url));
$("law-modal").addEventListener("click", (e) => { if (e.target === $("law-modal")) closeModal($("law-modal")); });
$("law-modal").addEventListener("close", () => $("law-modal").removeAttribute("style"));

// Entrada de la primera pantalla
replay($("view-input"));
