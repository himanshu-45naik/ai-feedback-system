// Where the dashboards send API calls.
// - Local dev: the FastAPI backend serves these pages (SERVE_FRONTEND=true), so the API is the same origin.
// - Deployed (Netlify): call the hosted API on Render.
const PROD_API_BASE = "https://ai-feedback-system-ksy7.onrender.com";
const IS_LOCAL = ["localhost", "127.0.0.1"].includes(window.location.hostname);
const API_BASE = IS_LOCAL ? window.location.origin : PROD_API_BASE;
