/**
 * prime-radiant-server — Cloudflare Worker fronting a Container that hosts the
 * Python trunk API (src/prime_radiant/trunk/server.py).
 *
 * Routing: singleton container (the corpus .duckdb is baked in and read-only).
 * `getByName("singleton")` guarantees one logical instance globally;
 * `sleepAfter` lets it idle out when traffic stops.
 *
 * Custom domain: api.primeradiant.aneeshsathe.com (see wrangler.jsonc routes).
 *
 * Public surface (proxied straight through to the container):
 *   POST /api/ask     → HeadResult JSON, incl. sidecar.atlas_view  (plan §18.1)
 *   GET  /api/health  → corpus stats + head registry
 *
 * The container calls Cloudflare Workers AI over HTTPS to reach Gemma, so
 * unlike the retired POC image this one needs outbound internet and the two
 * Workers AI credentials. Set them once per environment:
 *
 *   npx wrangler secret put CLOUDFLARE_ACCOUNT_ID
 *   npx wrangler secret put CF_AI_TOKEN
 */

import { Container } from "@cloudflare/containers";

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

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    // Ignore non-API paths so health probes and curious browsers don't spin
    // up the container.
    if (!url.pathname.startsWith("/api/")) {
      return new Response(
        "Prime Radiant trunk API. Endpoints: POST /api/ask, GET /api/health.",
        { status: 200, headers: { "Content-Type": "text/plain; charset=utf-8" } },
      );
    }

    const container = env.RETRIEVE.getByName("singleton");
    await container.startAndWaitForPorts();
    return container.fetch(request);
  },
};
