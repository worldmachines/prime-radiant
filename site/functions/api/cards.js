// GET /api/cards?ids=a,b,c  → { cards: [{id, name, description, era}, ...] }
// Forwards to the Container Worker. Used by the branch-from-node flow.

const SERVER_URL = "https://api.primeradiant.aneeshsathe.com/api/cards";

export async function onRequestGet({ request }) {
    const url = new URL(request.url);
    const upstream = await fetch(`${SERVER_URL}${url.search}`);
    return new Response(upstream.body, {
        status: upstream.status,
        headers: {
            "Content-Type": upstream.headers.get("Content-Type") || "application/json",
            "Cache-Control": "no-cache",
        },
    });
}
