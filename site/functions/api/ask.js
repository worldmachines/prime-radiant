// POST /api/ask  { question, head?, register?, pivot_year?, hearer? }
//   → HeadResult JSON (text, cited_card_ids, trace, sidecar incl. atlas_view)
//
// Forwards to the trunk API running in the container Worker. This is what
// makes the same-origin endpoint work in production: the inquiry page and the
// in-Atlas ask surface both post to /api/ask on their own origin, and this
// function is the hop to the `prime-radiant-server` Worker.
//
// ── why workers.dev and not the custom domain ──────────────────────────────
// This used to call the API custom domain (today
// https://api.primeradiant.worldmachines.org/api/ask; before the 2026-08-27
// domain move, api.primeradiant.aneeshsathe.com). That hostname is
// orange-clouded, and a Worker on a Custom Domain "is treated as
// an origin" — so the fetch rides the zone proxy and is killed with a **524**
// if no response headers appear inside the Proxy Read Timeout (documented
// default 125s; adjustable on Enterprise zones only). Story and prophecy runs
// measure 45–115s, which puts that ceiling inside our ordinary working range:
// on 2026-08-10 a reader got "The trunk did not answer. 524" and nothing was
// written down anywhere.
//
// A *.workers.dev request does not enter the zone, so it does not meet that
// timer, and HTTP-triggered Workers have no documented duration limit — "As
// long as the client remains connected, the Worker can continue processing"
// (developers.cloudflare.com/workers/platform/limits/). The URL is hardcoded
// rather than derived because there is nothing to derive it from at the edge.
//
// Fallback, if the workers.dev subdomain is ever disabled: swap SERVER_ORIGIN
// back to "https://api.primeradiant.worldmachines.org" — every path below is
// identical, you simply re-acquire the ~125s ceiling. The durable fix for that
// ceiling is streaming the answer (Proxy Read Timeout measures the gap between
// successive reads, not total duration); see docs/SERVING_LOGS.md.
const SERVER_ORIGIN = "https://prime-radiant-server.aneeshsathe.workers.dev";
const SERVER_URL = `${SERVER_ORIGIN}/api/ask`;

// A story run gathers a constraint pack and then composes. Measured live on
// 2026-08-10 against the deployed corpus: the same story at pivot_year 2100
// took 71s once and 192.5s the next time (4 turns, container already warm —
// the spread is the model's, not the platform's). A panel multiplies that by
// lenses + 1. The old 180s ceiling would have failed the 192s run *after* the
// answer was already composed, which is the worst possible moment. Five
// minutes, and a readable message rather than hanging the page forever.
const TIMEOUT_MS = 300_000;

// The correlation header, spelled the same at all three hops:
// this function → Worker → container (src/prime_radiant/trunk/server.py).
const REQUEST_ID_HEADER = "x-pr-request-id";

// One structured line. Pages Functions have no persistent log store — see
// docs/SERVING_LOGS.md — so these are read live with
// `npx wrangler pages deployment tail --project-name prime-radiant`. Being one
// JSON object per line is what makes that stream greppable by request id.
function log(event, fields) {
    const record = { ts: new Date().toISOString(), svc: "pages-fn", event };
    for (const [k, v] of Object.entries(fields)) {
        if (v !== undefined && v !== null) record[k] = v;
    }
    console.log(JSON.stringify(record));
}

// The few request fields worth logging — never the question's text.
function askFields(body) {
    try {
        const parsed = JSON.parse(body);
        if (!parsed || typeof parsed !== "object") return {};
        return {
            head: parsed.head ?? "query",
            register: parsed.register,
            pivot_year: parsed.pivot_year,
            panel: Array.isArray(parsed.panel) ? parsed.panel.join(",") : parsed.panel,
            question_chars: typeof parsed.question === "string" ? parsed.question.length : undefined,
        };
    } catch {
        return { body_unparseable: true };
    }
}

export async function onRequestPost({ request }) {
    const started = Date.now();
    // The reader is asked to quote this id when something fails, and it is the
    // string that ties their screenshot to every log line on the way down.
    const requestId = request.headers.get(REQUEST_ID_HEADER) || crypto.randomUUID();

    const body = await request.text();
    const fields = askFields(body);
    log("ask.start", { request_id: requestId, path: "/api/ask", method: "POST", ...fields });

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
    try {
        const upstream = await fetch(SERVER_URL, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                [REQUEST_ID_HEADER]: requestId,
            },
            body,
            signal: controller.signal,
        });

        // The Worker echoes the id; trust ours if it somehow did not.
        const upstreamId = upstream.headers.get(REQUEST_ID_HEADER) || requestId;
        log("ask.end", {
            request_id: requestId,
            upstream_request_id: upstreamId === requestId ? undefined : upstreamId,
            path: "/api/ask",
            method: "POST",
            status: upstream.status,
            duration_ms: Date.now() - started,
            upstream: SERVER_ORIGIN,
            ...fields,
        });

        return new Response(upstream.body, {
            status: upstream.status,
            headers: {
                "Content-Type": upstream.headers.get("Content-Type") || "application/json",
                "Cache-Control": "no-store",
                [REQUEST_ID_HEADER]: requestId,
                "Access-Control-Expose-Headers": REQUEST_ID_HEADER,
            },
        });
    } catch (err) {
        const timedOut = err?.name === "AbortError";
        const duration = Date.now() - started;
        log("ask.end", {
            request_id: requestId,
            path: "/api/ask",
            method: "POST",
            status: 504,
            duration_ms: duration,
            upstream: SERVER_ORIGIN,
            ...fields,
            error_class: err?.name || "Error",
            error_message: String(err?.message || err),
            error_stack: err?.stack,
        });
        return new Response(
            JSON.stringify({
                error: {
                    code: timedOut ? "upstream_timeout" : "upstream_unreachable",
                    message: timedOut
                        ? `The trunk did not answer within ${TIMEOUT_MS / 1000}s. Long story runs can outlast this; try a shorter question.`
                        : "The trunk API is not reachable. The corpus container may be starting up — try again in a moment.",
                    request_id: requestId,
                },
            }),
            {
                status: 504,
                headers: {
                    "Content-Type": "application/json",
                    "Cache-Control": "no-store",
                    [REQUEST_ID_HEADER]: requestId,
                    "Access-Control-Expose-Headers": REQUEST_ID_HEADER,
                },
            },
        );
    } finally {
        clearTimeout(timer);
    }
}
