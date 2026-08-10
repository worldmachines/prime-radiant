// GET /api/health  →  corpus stats + head registry
//
// Forwards to the trunk Worker's health endpoint. The inquiry page builds
// every control it offers from this response, so when it fails the page
// degrades to "the trunk server is not answering" — worth a log line.
//
// Same origin as ask.js, and for the same reason: see the long note at the
// head of functions/api/ask.js on why this is workers.dev and not the
// orange-clouded custom domain. Health is fast and would not trip the 524 by
// itself, but pointing both at one host means the banner is testing the hop
// the questions actually take.
const SERVER_ORIGIN = "https://prime-radiant-server.aneeshsathe.workers.dev";
const SERVER_URL = `${SERVER_ORIGIN}/api/health`;

const REQUEST_ID_HEADER = "x-pr-request-id";

export async function onRequestGet({ request }) {
    const started = Date.now();
    const requestId = request?.headers?.get(REQUEST_ID_HEADER) || crypto.randomUUID();
    try {
        const upstream = await fetch(SERVER_URL, {
            headers: { [REQUEST_ID_HEADER]: requestId },
        });
        console.log(JSON.stringify({
            ts: new Date().toISOString(), svc: "pages-fn", event: "health.end",
            request_id: requestId, path: "/api/health", method: "GET",
            status: upstream.status, duration_ms: Date.now() - started,
            upstream: SERVER_ORIGIN,
        }));
        return new Response(upstream.body, {
            status: upstream.status,
            headers: {
                "Content-Type": upstream.headers.get("Content-Type") || "application/json",
                [REQUEST_ID_HEADER]: requestId,
                "Access-Control-Expose-Headers": REQUEST_ID_HEADER,
            },
        });
    } catch (err) {
        console.log(JSON.stringify({
            ts: new Date().toISOString(), svc: "pages-fn", event: "health.end",
            request_id: requestId, path: "/api/health", method: "GET",
            status: 502, duration_ms: Date.now() - started, upstream: SERVER_ORIGIN,
            error_class: err?.name || "Error", error_message: String(err?.message || err),
        }));
        return new Response(
            JSON.stringify({
                error: {
                    code: "upstream_unreachable",
                    message: "The trunk API is not reachable.",
                    request_id: requestId,
                },
            }),
            {
                status: 502,
                headers: {
                    "Content-Type": "application/json",
                    "Cache-Control": "no-store",
                    [REQUEST_ID_HEADER]: requestId,
                    "Access-Control-Expose-Headers": REQUEST_ID_HEADER,
                },
            },
        );
    }
}
