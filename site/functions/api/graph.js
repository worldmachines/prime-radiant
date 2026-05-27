// GET /api/graph?ids=card_id_1,card_id_2,...&bridges=1
//   → { nodes: [...], edges: [...] }
//
// Forwards the request to the Container Worker hosting the DuckDB server.

const SERVER_URL = "https://api.primeradiant.aneeshsathe.com/api/graph";

export async function onRequestGet({ request }) {
    const url = new URL(request.url);
    const target = `${SERVER_URL}${url.search}`;
    const upstream = await fetch(target);
    return new Response(upstream.body, {
        status: upstream.status,
        headers: {
            "Content-Type": upstream.headers.get("Content-Type") || "application/json",
            "Cache-Control": "no-cache",
        },
    });
}
