// Tema claro/oscuro: se aplica ANTES de pintar (script normal en <head>, sin módulos) para que no parpadee.
// Si el usuario nunca eligió, se sigue al sistema. app.js maneja el botón.
(function () {
  try {
    var saved = localStorage.getItem("cb-theme");
    var theme = saved || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    document.documentElement.dataset.theme = theme;
  } catch (e) { /* sin localStorage: se queda el tema del sistema */ }
})();
