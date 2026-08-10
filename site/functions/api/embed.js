// 410 Gone — /api/embed
//
// Was: POST /api/embed { text } → { embedding } — a proxy to OpenAI's
// text-embedding-3-small, used by the POC inquiry page to build a query vector
// in the browser before calling /api/retrieve.
//
// Retired 2026-08-09 (plan §18.1). The inquiry page no longer retrieves or
// reasons in the browser. It makes one call to the trunk API, which runs the
// multi-turn tool loop server-side over the Machine Card corpus and returns a
// HeadResult with verified citations and an atlas_view deep link:
//
//     POST /api/ask  { question, head?, register?, pivot_year?, hearer? }
//
// The file is kept rather than deleted so the route answers with a reason
// instead of a bare 404, and so the OPENAI_API_KEY binding is removed from the
// Pages project deliberately rather than discovered missing.

const GONE = {
  error: {
    code: "endpoint_retired",
    message:
      "POST /api/embed was retired on 2026-08-09. The inquiry surface now calls " +
      "POST /api/ask (the Prime Radiant trunk API), which retrieves and reasons " +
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
