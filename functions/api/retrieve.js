// POST /api/retrieve  { qvec, qtext, k }  →  { cards, elapsed_ms }
//
// Forwards the request to the Container Worker hosting the DuckDB server.
// The Pages domain and the container live on different hostnames so we go
// over HTTPS; CF colocates them so latency is minimal.

// Container Worker URL. Initially the workers.dev default; switch to
// https://api.primeradiant.aneeshsathe.com/api/retrieve once the custom-domain
// CNAME is added in CF DNS and the container's wrangler.jsonc routes binding
// is enabled.
const SERVER_URL = "https://prime-radiant-server.aneeshsathe.workers.dev/api/retrieve";

export async function onRequestPost({ request }) {
    return forward(request, SERVER_URL);
}

async function forward(request, target) {
    const body = await request.arrayBuffer();
    const upstream = await fetch(target, {
        method: "POST",
        headers: {
            "Content-Type": request.headers.get("Content-Type") || "application/json",
        },
        body,
    });
    return new Response(upstream.body, {
        status: upstream.status,
        headers: { "Content-Type": upstream.headers.get("Content-Type") || "application/json" },
    });
}
