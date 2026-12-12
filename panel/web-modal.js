// Modal animado SOLO para la versión web (Vercel). En Deska no se carga (app.js lo decide).
// Adaptado de PrettyModal de srdavo (MIT): https://github.com/srdavo/pretty-modal
// Cambios: recibe el botón de origen explícito, estilos en app.css (Deska bloquea <style> inyectado),
// GSAP local en panel/vendor (sin CDN) y cierre seguro si el botón ya no existe.
// GSAP 3.14.1 + Flip + CustomEase: https://gsap.com/standard-license

const VENDOR = ["vendor/gsap.min.js", "vendor/Flip.min.js", "vendor/CustomEase.min.js"];
let ready = Promise.resolve(false);
const reducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function loadScript(src) {
  return new Promise((resolve, reject) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = resolve;
    s.onerror = reject;
    document.head.append(s);
  });
}

export function enableWebModal() {
  ready = VENDOR.reduce((p, src) => p.then(() => loadScript(src)), Promise.resolve())
    .then(() => {
      window.gsap.registerPlugin(window.Flip, window.CustomEase);
      window.CustomEase.create("pretty", "M0,0 C0.305,0.206 0.116,0.567 0.3,0.8 0.394,0.921 0.491,1 1,1");
      return true;
    })
    .catch(() => false); // si falla la carga, el modal se abre sin animación
  return ready;
}

export async function openModal(dialog, origin) {
  const animated = await ready;
  dialog._origin = origin;
  if (!animated || !origin || reducedMotion()) return dialog.showModal();
  const id = Math.random().toString(16).slice(2);
  dialog.dataset.flipId = id;
  origin.dataset.flipId = id;
  const state = window.Flip.getState(origin);
  dialog.showModal();
  window.Flip.from(state, { targets: dialog, scale: true, ease: "pretty", duration: 0.7, toggleClass: "pretty-modal-opening" });
}

export async function closeModal(dialog) {
  const animated = await ready;
  const origin = dialog._origin;
  if (!animated || !origin?.isConnected || reducedMotion()) return dialog.close();
  const state = window.Flip.getState(origin);
  window.Flip.to(state, {
    targets: dialog, scale: true, ease: "pretty", duration: 0.7, toggleClass: "pretty-modal-closing",
    onComplete: () => { dialog.removeAttribute("style"); dialog.close(); },
  });
}
