// GET /api/health  →  { ok: true, cards: N }
//
// Forwards to the container's health endpoint.

// See functions/api/retrieve.js for the URL provenance note.
const SERVER_URL = "https://api.primeradiant.aneeshsathe.com/api/health";

export async function onRequestGet() {
    const upstream = await fetch(SERVER_URL);
    return new Response(upstream.body, {
        status: upstream.status,
        headers: { "Content-Type": upstream.headers.get("Content-Type") || "application/json" },
    });
}
