// Empty base = same origin (Vite proxy in dev). Set VITE_API_URL for production.
const BASE = import.meta.env.VITE_API_URL ?? "";

async function readError(res) {
  let detail = `Request failed (${res.status})`;
  try {
    const body = await res.json();
    if (body?.detail) {
      detail =
        typeof body.detail === "string"
          ? body.detail
          : body.detail.map?.((d) => d.msg).join(", ") || detail;
    }
  } catch {
    /* non-JSON error body */
  }
  return detail;
}

export async function runResearch(topic, signal) {
  const res = await fetch(`${BASE}/api/research`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic }),
    signal,
  });
  if (!res.ok) throw new Error(await readError(res));
  return res.json();
}

export async function getHealth() {
  const res = await fetch(`${BASE}/api/health`);
  if (!res.ok) throw new Error("API unreachable");
  return res.json();
}
