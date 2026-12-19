export const BASE = "http://127.0.0.1:8000/api";

async function request(path, options) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) throw new Error(`Request failed (${res.status})`);
  return res.json();
}

export const analyze = (skills, jobs) =>
  request("/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ skills, jobs }),
  });

export const listAnalyses = () => request("/analyses");
export const getAnalysis = (id) => request(`/analyses/${id}`);
export const deleteAnalysis = (id) =>
  request(`/analyses/${id}`, { method: "DELETE" });