// POST /api/ask  { question, head?, register?, pivot_year?, hearer? }
//   → HeadResult JSON (text, cited_card_ids, trace, sidecar incl. atlas_view)
//
// Forwards to the trunk API running in the container Worker. This is what
// makes the same-origin endpoint work in production: the inquiry page and the
// in-Atlas ask surface both post to /api/ask on their own origin, and this
// function is the hop to api.primeradiant.aneeshsathe.com.
//
// See functions/api/retrieve.js for the URL provenance note.
const SERVER_URL = "https://api.primeradiant.aneeshsathe.com/api/ask";

// A story run gathers a constraint pack and then composes: ~70s observed
// against Gemma on the 338-card corpus. Give it room, but fail with a readable
// message rather than hanging the page forever.
const TIMEOUT_MS = 180_000;

export async function onRequestPost({ request }) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
    try {
        const upstream = await fetch(SERVER_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: await request.text(),
            signal: controller.signal,
        });
        return new Response(upstream.body, {
            status: upstream.status,
            headers: {
                "Content-Type": upstream.headers.get("Content-Type") || "application/json",
                "Cache-Control": "no-store",
            },
        });
    } catch (err) {
        const timedOut = err?.name === "AbortError";
        return new Response(
            JSON.stringify({
                error: {
                    code: timedOut ? "upstream_timeout" : "upstream_unreachable",
                    message: timedOut
                        ? `The trunk did not answer within ${TIMEOUT_MS / 1000}s. Long story runs can outlast this; try a shorter question.`
                        : "The trunk API is not reachable. The corpus container may be starting up — try again in a moment.",
                },
            }),
            { status: 504, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } },
        );
    } finally {
        clearTimeout(timer);
    }
}
