// POST /api/llm  { messages, temperature?, model? }  →  SSE stream
//
// Proxies OpenAI's chat-completions endpoint with stream=true. The upstream
// SSE body is piped straight through; the browser parses it the same way it
// would parse a direct OpenAI stream.

const DEFAULT_MODEL = "gpt-4o-mini";

export async function onRequestPost({ request, env }) {
    let body;
    try { body = await request.json(); }
    catch { return json({ error: "invalid JSON body" }, 400); }

    const messages = body.messages;
    if (!Array.isArray(messages) || messages.length === 0) {
        return json({ error: "missing 'messages' array" }, 400);
    }
    if (!env.OPENAI_API_KEY) {
        return json({ error: "server misconfigured: OPENAI_API_KEY not bound" }, 500);
    }

    const upstream = await fetch("https://api.openai.com/v1/chat/completions", {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            model: body.model ?? DEFAULT_MODEL,
            messages,
            temperature: typeof body.temperature === "number" ? body.temperature : 0.4,
            stream: true,
        }),
    });

    if (!upstream.ok || !upstream.body) {
        return json({ error: `openai ${upstream.status}`, detail: await upstream.text() }, 502);
    }

    return new Response(upstream.body, {
        status: upstream.status,
        headers: {
            "Content-Type": "text/event-stream",
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    });
}

function json(body, status = 200) {
    return new Response(JSON.stringify(body), {
        status,
        headers: { "Content-Type": "application/json; charset=utf-8" },
    });
}
