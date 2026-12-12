// URL del backend. En Deska DEBE ser https y su host debe estar en "network" de panel.json.
// chinaski: cuando hagas deploy, cambia la URL aquí y en panel.json.
window.API_URL =
  location.hostname === "localhost" || location.hostname === "127.0.0.1"
    ? "http://localhost:8000"
    : "https://contratoblindado-api.onrender.com";
