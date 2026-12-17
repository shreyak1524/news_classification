// All requests use relative URLs: /api/* is served by the Vercel Python functions in production
// and proxied to dev_server.py by Vite in development. No localhost URLs, no secrets here.
export class ApiError extends Error {
  constructor(message, code) {
    super(message);
    this.code = code;
  }
}

async function request(path, options) {
  let res;
  try {
    res = await fetch(path, options);
  } catch {
    throw new ApiError("Could not reach the server. Check your connection and try again.", "network");
  }
  let body = null;
  try {
    body = await res.json();
  } catch {
    /* non-JSON response */
  }
  if (!res.ok) {
    throw new ApiError(body?.error || `Request failed (HTTP ${res.status}).`, body?.code || "http_error");
  }
  return body;
}

export const api = {
  overview: () => request("/api/overview"),
  performance: () => request("/api/performance"),
  dataset: () => request("/api/dataset"),
  news: () => request("/api/news"),
  classify: (text) =>
    request("/api/classify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    }),
};
