// 410 Gone — /api/agent
//
// Was: POST /api/agent { query, mode?, k? } → typed SSE — the POC's
// server-side agentic loop (up to 3 follow-up retrievals, OpenAI embeddings +
// gpt-4o-mini, `<|retrieve|>` mid-stream re-queries).
//
// Retired 2026-08-09 (plan §18.1). Its successor is the trunk API: the same
// idea — a model that retrieves mid-reasoning — but over the Machine Card
// knowledge graph through seventeen typed tools, with every citation verified
// against the graph and an atlas_view deep link showing how the answer was
// arrived at:
//
//     POST /api/ask  { question, head?, register?, pivot_year?, hearer? }
//
// `head` selects the output: "query" explains from the graph, "story" narrates
// a year in one of five narrator voices.
//
// The file is kept rather than deleted so the route answers with a reason
// instead of a bare 404, and so the OPENAI_API_KEY binding is removed from the
// Pages project deliberately rather than discovered missing.

const GONE = {
  error: {
    code: "endpoint_retired",
    message:
      "POST /api/agent was retired on 2026-08-09. The inquiry surface now calls " +
      "POST /api/ask (the Prime Radiant trunk API), which runs the tool loop " +
      "server-side over the card corpus and returns cited answers.",
    replacement: "/api/ask",
  },
};

function gone() {
  return new Response(JSON.stringify(GONE), {
    status: 410,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

export const onRequest = gone;
