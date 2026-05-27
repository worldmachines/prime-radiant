// POST /api/embed  { text: string }  →  { embedding: number[] }
//
// Proxies OpenAI's text-embedding-3-small endpoint. The key lives in
// env.OPENAI_API_KEY (Cloudflare Pages secret); the browser never sees it.

const MODEL = "text-embedding-3-small";

export async function onRequestPost({ request, env }) {
    let body;
    try { body = await request.json(); }
    catch { return json({ error: "invalid JSON body" }, 400); }

    const text = body.text ?? body.input;
    if (typeof text !== "string" || !text.trim()) {
        return json({ error: "missing 'text' (string)" }, 400);
    }
    if (!env.OPENAI_API_KEY) {
        return json({ error: "server misconfigured: OPENAI_API_KEY not bound" }, 500);
    }

    const r = await fetch("https://api.openai.com/v1/embeddings", {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ model: MODEL, input: text }),
    });
    if (!r.ok) {
        return json({ error: `openai ${r.status}`, detail: await r.text() }, 502);
    }
    const data = await r.json();
    return json({ embedding: data.data[0].embedding });
}

function json(body, status = 200) {
    return new Response(JSON.stringify(body), {
        status,
        headers: { "Content-Type": "application/json; charset=utf-8" },
    });
}
