// Panel de ContratoBlindado. Responsable: alanem.
// Funciona dentro de Deska (window.deska) y en un navegador normal (alternativas abajo).
// Formatos de datos: docs/API.md y backend/app/mock_response.json.

import { enableWebModal, openModal, closeModal } from "./web-modal.js";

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
function show(view) {
  for (const v of ["input", "progress", "results", "final"]) $("view-" + v).hidden = v !== view;
}
function log(steps) {
  for (const s of steps) {
    const li = document.createElement("li");
    li.textContent = `${s.agent}: ${s.action}`;
    $("log").append(li);
  }
}
function setAgent(name, status) {
  const li = document.querySelector(`[data-agent="${name}"]`);
  if (li) li.dataset.status = status; // working | done
}
const money = (n) => (n == null ? "?" : "$" + Number(n).toLocaleString("es-MX"));

// ---------- 1. Subir ----------
const drop = $("drop");
drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("over"); });
drop.addEventListener("dragleave", () => drop.classList.remove("over"));
drop.addEventListener("drop", (e) => {
  e.preventDefault();
  drop.classList.remove("over");
  pickFile(e.dataTransfer.files[0]);
});
$("file").addEventListener("change", (e) => pickFile(e.target.files[0]));
function pickFile(file) {
  if (!file) return;
  if (file.type !== "application/pdf") return showError("Por ahora solo aceptamos PDF.");
  state.file = file;
  $("file-name").textContent = "📄 " + file.name;
}
function showError(msg) {
  $("error").textContent = msg;
  $("error").hidden = !msg;
}

$("analyze").addEventListener("click", async () => {
  showError("");
  const text = $("text").value.trim();
  if (!state.file && !text) return showError("Sube un PDF o escribe el texto del contrato.");
  const role = $("role").value, tone = $("tone").value;
  show("progress");
  $("log").innerHTML = "";
  try {
    const form = new FormData();
    if (state.file) form.append("file", state.file);
    if (text) form.append("text", text);
    const ex = await api("/extract", { method: "POST", body: form }).then((r) => r.json());
    state.analysisId = ex.analysis_id;
    const body = { analysis_id: ex.analysis_id, user_role: role, tone };

    setAgent("detector", "working");
    const risks = await postJson("/risks", body);
    log(risks.steps); setAgent("detector", "done");

    setAgent("mercado", "working");
    const market = await postJson("/market", body);
    log(market.steps); setAgent("mercado", "done");

    setAgent("negociador", "working");
    const neg = await postJson("/negotiate", body);
    log(neg.steps); setAgent("negociador", "done");

    state.risks = risks.risks;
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
function renderResults(clauses, risks, market) {
  const score = $("score");
  score.textContent = risks.score;
  score.className = "score " + (risks.score < 40 ? "bad" : risks.score < 70 ? "mid" : "good");
  $("summary").textContent = risks.summary;

  if (market) {
    $("market").innerHTML = `
      <h3>📊 Comparación con el mercado</h3>
      <p><b>${esc(market.service_type)}</b>: te ofrecen <b>${money(market.offered_price)}</b>;
      lo usual es ${money(market.market_min)} a ${money(market.market_max)} ${esc(market.currency)}.
      Precio <b class="verdict-${esc(market.verdict)}">${esc(market.verdict)}</b>.</p>
      <ul>${market.typical_terms.map((t) => `<li>${esc(t)}</li>`).join("")}</ul>
      <p class="muted small">${esc(market.notes)}</p>`;
  }

  const byClause = Object.groupBy ? Object.groupBy(risks.risks, (r) => r.clause_id) : groupBy(risks.risks);
  const proposal = Object.fromEntries(state.proposals.map((p) => [p.clause_id, p]));
  $("clauses").innerHTML = clauses.map((c) => {
    const rs = byClause[c.id] || [];
    const level = rs.find((r) => r.level === "alto") ? "alto" : rs[0]?.level;
    let text = esc(c.text);
    for (const r of rs) text = text.replace(esc(r.quote), `<mark class="m-${r.level}">${esc(r.quote)}</mark>`);
    const p = proposal[c.id];
    return `
      <article class="clause ${level ? "risk-" + level : ""}">
        <p><b>${esc(c.number || "")}</b> ${text}</p>
        ${rs.map((r) => `
          <div class="risk">
            <b>${r.possibly_void ? "⚠️ Posiblemente nula · " : ""}${esc(r.title)}</b>
            <p>${esc(r.explanation)}</p>
            <div class="laws">${r.legal_basis.map((l) =>
              `<button class="law" data-url="${esc(l.url)}" data-law="${esc(l.law)}" data-article="${esc(l.article)}" data-summary="${esc(l.summary)}" title="${esc(l.summary)}">${esc(l.law)} art. ${esc(l.article)}</button>`).join("")}</div>
          </div>`).join("")}
        ${p ? `
          <label class="proposal">
            <input type="checkbox" data-accept="${esc(c.id)}" checked>
            <span><b>Propuesta:</b> ${esc(p.proposed)}<br><span class="muted small">${esc(p.rationale)}</span></span>
          </label>` : ""}
      </article>`;
  }).join("");
}
function groupBy(list) {
  return list.reduce((acc, r) => ((acc[r.clause_id] ||= []).push(r), acc), {});
}
$("clauses").addEventListener("click", (e) => {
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
  $("make-draft").textContent = "✍️ El Redactor está escribiendo…";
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
    $("make-draft").textContent = "Generar contrato corregido";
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
$("copy-email").addEventListener("click", () => copy(state.pkg.email_message));
$("copy-wa").addEventListener("click", () => copy(state.pkg.whatsapp_message));
$("send-wa").addEventListener("click", () => openUrl("https://wa.me/?text=" + encodeURIComponent(state.pkg.whatsapp_message)));
$("restart").addEventListener("click", () => {
  Object.assign(state, { file: null, analysisId: null, risks: [], proposals: [], pkg: null });
  $("file-name").textContent = "";
  $("text").value = "";
  show("input");
});

// ---------- Cuadro del artículo de ley (solo web) ----------
$("law-close").addEventListener("click", () => closeModal($("law-modal")));
$("law-open").addEventListener("click", () => openUrl($("law-modal").dataset.url));
$("law-modal").addEventListener("click", (e) => { if (e.target === $("law-modal")) closeModal($("law-modal")); });
$("law-modal").addEventListener("close", () => $("law-modal").removeAttribute("style"));
