/**
 * prime-radiant-server — Cloudflare Worker fronting a Container that hosts the
 * Python trunk API (src/prime_radiant/trunk/server.py).
 *
 * Routing: singleton container (the corpus .duckdb is baked in and read-only).
 * `getByName("singleton")` guarantees one logical instance globally;
 * `sleepAfter` lets it idle out when traffic stops.
 *
 * Two routes, both live (see wrangler.jsonc):
 *   - `workers_dev: true` → https://prime-radiant-server.<subdomain>.workers.dev
 *     A workers.dev request does **not** traverse the zone proxy, so it is not
 *     subject to the ~100s proxy timeout that produces a 524. This is the route
 *     the Pages Function calls, because story/prophecy runs measure 45–115s.
 *   - api.primeradiant.worldmachines.org (custom domain) — kept for humans,
 *     curl and documentation. Anything on it that runs past ~100s gets a 524
 *     with no response headers, which is what the 2026-08-10 incident was.
 *
 * Public surface (proxied straight through to the container):
 *   POST /api/ask     → HeadResult JSON, incl. sidecar.atlas_view  (plan §18.1)
 *   GET  /api/health  → corpus stats + head registry
 *
 * Observability (docs/SERVING_LOGS.md): every request carries an
 * `X-PR-Request-Id` — minted by the Pages Function, forwarded here, forwarded
 * to the container, echoed back on the response. This Worker logs one JSON
 * object per line for the start and the end of each request; `observability`
 * in wrangler.jsonc keeps them queryable in the dashboard, and
 * `npx wrangler tail prime-radiant-server` streams them live.
 *
 * The container calls Cloudflare Workers AI over HTTPS to reach Gemma, so
 * unlike the retired POC image this one needs outbound internet and the two
 * Workers AI credentials. Set them once per environment:
 *
 *   npx wrangler secret put CLOUDFLARE_ACCOUNT_ID
 *   npx wrangler secret put CF_AI_TOKEN
 */

import { Container } from "@cloudflare/containers";

/** The correlation header, spelled the same at all three hops. */
const REQUEST_ID_HEADER = "x-pr-request-id";

export class RetrieveServer extends Container<Env> {
  defaultPort = 8000;
  // A cold start reopens a 50 MB DuckDB; keep it warm well past a reading
  // session. Story runs take ~70s, so an idle timeout that is too tight
  // would cost a boot on every other question.
  sleepAfter = "45m";
  // Workers AI is an outbound HTTPS call from inside the container.
  enableInternet = true;
  pingEndpoint = "/api/health";

  // Forward the Workers AI credentials into the container's environment;
  // prime_radiant.cf_workers reads them from os.environ.
  envVars = {
    CLOUDFLARE_ACCOUNT_ID: this.env.CLOUDFLARE_ACCOUNT_ID ?? "",
    CF_AI_TOKEN: this.env.CF_AI_TOKEN ?? "",
  };
}

export interface Env {
  RETRIEVE: DurableObjectNamespace<RetrieveServer>;
  CLOUDFLARE_ACCOUNT_ID?: string;
  CF_AI_TOKEN?: string;
}

/** One structured line. `wrangler tail` shows it; Workers Logs indexes it. */
function log(event: string, fields: Record<string, unknown>): void {
  const record: Record<string, unknown> = {
    ts: new Date().toISOString(),
    svc: "worker",
    event,
  };
  for (const [k, v] of Object.entries(fields)) {
    if (v !== undefined && v !== null) record[k] = v;
  }
  console.log(JSON.stringify(record));
}

/**
 * An id from outside is untrusted text: it goes into a response header and
 * into log lines, and neither wants a newline in it. Mirrors
 * `clean_request_id` in src/prime_radiant/trunk/server.py.
 */
function cleanRequestId(raw: string | null): string {
  const cleaned = (raw ?? "").trim().replace(/[^A-Za-z0-9._:-]/g, "").slice(0, 200);
  return cleaned || `wk-${crypto.randomUUID()}`;
}

/** The few request fields worth logging — never the question's text. */
function askFields(body: string): Record<string, unknown> {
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

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const started = Date.now();
    const url = new URL(request.url);
    const requestId = cleanRequestId(request.headers.get(REQUEST_ID_HEADER));
    const path = url.pathname;

    // Ignore non-API paths so health probes and curious browsers don't spin
    // up the container.
    if (!path.startsWith("/api/")) {
      return new Response(
        "Prime Radiant trunk API. Endpoints: POST /api/ask, GET /api/health.",
        {
          status: 200,
          headers: {
            "Content-Type": "text/plain; charset=utf-8",
            [REQUEST_ID_HEADER]: requestId,
          },
        },
      );
    }

    // The body is a question, not an upload — reading it whole costs nothing
    // and buys the one thing a 524 post-mortem needs: *what was asked*.
    let body: string | undefined;
    let fields: Record<string, unknown> = {};
    if (request.method !== "GET" && request.method !== "HEAD") {
      try {
        body = await request.text();
        if (path.startsWith("/api/ask")) fields = askFields(body);
      } catch (err) {
        log("worker.end", {
          request_id: requestId,
          method: request.method,
          path,
          status: 400,
          duration_ms: Date.now() - started,
          error_class: (err as Error)?.name ?? "Error",
          error_message: String((err as Error)?.message ?? err),
        });
        return jsonError(400, "bad_request", "could not read the request body", requestId);
      }
    }

    log("worker.start", {
      request_id: requestId,
      method: request.method,
      path,
      cf_colo: (request as { cf?: { colo?: string } }).cf?.colo,
      ...fields,
    });

    const headers = new Headers(request.headers);
    headers.set(REQUEST_ID_HEADER, requestId);
    // The body is re-framed below (string, not stream); a carried-over length
    // or chunked marker would describe the old framing.
    headers.delete("content-length");
    headers.delete("transfer-encoding");

    let bootMs: number | undefined;
    try {
      const container = env.RETRIEVE.getByName("singleton");
      const bootStarted = Date.now();
      await container.startAndWaitForPorts();
      bootMs = Date.now() - bootStarted;

      const upstream = await container.fetch(
        new Request(url.toString(), { method: request.method, headers, body }),
      );

      const out = new Headers(upstream.headers);
      out.set(REQUEST_ID_HEADER, requestId);
      log("worker.end", {
        request_id: requestId,
        method: request.method,
        path,
        status: upstream.status,
        duration_ms: Date.now() - started,
        container_boot_ms: bootMs,
        ...fields,
      });
      return new Response(upstream.body, { status: upstream.status, headers: out });
    } catch (err) {
      const error = err as Error;
      log("worker.end", {
        request_id: requestId,
        method: request.method,
        path,
        status: 502,
        duration_ms: Date.now() - started,
        container_boot_ms: bootMs,
        ...fields,
        error_class: error?.name ?? "Error",
        error_message: String(error?.message ?? err),
        error_stack: error?.stack,
      });
      return jsonError(
        502,
        "container_unreachable",
        `${error?.name ?? "Error"}: ${error?.message ?? String(err)}`,
        requestId,
      );
    }
  },
};

/** The same error envelope the trunk uses, so one client shape reads both. */
function jsonError(status: number, code: string, message: string, requestId: string): Response {
  return new Response(
    JSON.stringify({ error: { code, message, request_id: requestId } }),
    {
      status,
      headers: {
        "Content-Type": "application/json; charset=utf-8",
        "Cache-Control": "no-store",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Expose-Headers": REQUEST_ID_HEADER,
        [REQUEST_ID_HEADER]: requestId,
      },
    },
  );
}
