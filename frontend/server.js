import express from "express";

const app = express();
const port = Number(process.env.PORT || 8080);
const backendUrl = process.env.BACKEND_URL || "http://backend:8000";
const requestTimeoutMs = Number(process.env.REQUEST_TIMEOUT_MS || 4000);

async function fetchWithTimeout(path, timeoutMs = requestTimeoutMs) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  const url = `${backendUrl}${path}`;

  try {
    const response = await fetch(url, { signal: controller.signal });
    const body = await response.json().catch(() => null);
    return { response, body, url };
  } finally {
    clearTimeout(timer);
  }
}

app.get("/healthz", async (_req, res) => {
  try {
    const { response } = await fetchWithTimeout("/healthz", 1500);
    return res.json({
      status: "ok",
      backend: response.ok ? "up" : "degraded",
      backendStatus: response.status,
    });
  } catch (err) {
    return res.status(503).json({
      status: "degraded",
      backendError: err instanceof Error ? err.message : String(err),
    });
  }
});

app.get("/", async (_req, res) => {
  try {
    const { response, body, url } = await fetchWithTimeout("/contacts");
    return res.status(response.ok ? 200 : response.status).json({
      frontend: "ok",
      backend_url: url,
      backend_status: response.status,
      backend_body: body,
    });
  } catch (err) {
    return res.status(502).json({
      frontend: "ok",
      backend_url: backendUrl,
      error: "backend not reachable",
      detail: err instanceof Error ? err.message : String(err),
    });
  }
});

app.listen(port, () => {
  console.log(`Frontend listening on :${port}, forwarding to ${backendUrl}`);
});
