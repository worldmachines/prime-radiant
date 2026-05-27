/**
 * prime-radiant-server — Cloudflare Worker that fronts a Container hosting
 * the Python/DuckDB retrieval API.
 *
 * Routing: singleton container (the .duckdb file is shared and read-only).
 * `getByName("singleton")` guarantees one logical instance globally;
 * `sleepAfter` lets it idle out when traffic stops.
 *
 * Custom domain: api.primeradiant.aneeshsathe.com (see wrangler.jsonc routes).
 *
 * Public surface (all proxied straight through to the container):
 *   GET  /api/health    → container /api/health
 *   POST /api/retrieve  → container /api/retrieve
 */

import { Container } from "@cloudflare/containers";

export class RetrieveServer extends Container<Env> {
  defaultPort = 8000;
  sleepAfter = "30m";
  // No outbound traffic needed: corpus is baked into the image.
  enableInternet = false;
  pingEndpoint = "/api/health";
}

export interface Env {
  RETRIEVE: DurableObjectNamespace<RetrieveServer>;
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);

    // Only respond to the API surface; ignore the root path so health probes
    // and curious browsers don't spin up the container.
    if (!url.pathname.startsWith("/api/")) {
      return new Response("Prime Radiant retrieval API. Endpoints: GET /api/health, POST /api/retrieve.", {
        status: 200,
        headers: { "Content-Type": "text/plain; charset=utf-8" },
      });
    }

    const container = env.RETRIEVE.getByName("singleton");
    await container.startAndWaitForPorts();
    return container.fetch(request);
  },
};
