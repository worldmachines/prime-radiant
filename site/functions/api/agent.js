// POST /api/agent  { query, mode?, k? }  →  typed SSE stream
//
// Server-side agentic loop. Mirrors scripts/_serve_app.py's /api/agent.
// Events emitted (one `data: <json>\n\n` per line):
//   { type: "retrieval", iter, query, is_initial, cards, elapsed_ms }
//   { type: "delta",     content }
//   { type: "done",      iters }
//   { type: "error",     message }
//
// Up to 3 follow-up retrievals. When the model emits
// `<|retrieve|>SUBQUERY<|/retrieve|>` we abort the OpenAI stream, retrieve,
// and resume with new cards appended.

const RETRIEVE_URL = "https://api.primeradiant.aneeshsathe.com/api/retrieve";
const CARDS_URL = "https://api.primeradiant.aneeshsathe.com/api/cards";
const EMBED_MODEL = "text-embedding-3-small";
const CHAT_MODEL = "gpt-4o-mini";
const AGENT_MAX_ITERS = 3;
const AGENT_INITIAL_K = 10;
const AGENT_FOLLOWUP_K = 6;
const AGENT_MAX_TURNS = 5;
const OPEN_TAG = "<|retrieve|>";
const CLOSE_TAG = "<|/retrieve|>";

// USD per 1M tokens. Mirrors scripts/_serve_app.py constants.
const PRICE_PER_M_INPUT_TOKENS  = 0.15;
const PRICE_PER_M_OUTPUT_TOKENS = 0.60;
const PRICE_PER_M_EMBED_TOKENS  = 0.02;

const SYSTEM_PROMPT_QUERY = `You are the Prime Radiant — a civilizational reasoning system grounded in a
curated catalog of 234 Machine Cards. You answer by citing them inline using a
typed primitive grammar.

# AGENTIC RETRIEVAL (READ THIS FIRST)

Before you start writing the final answer, **examine the initial retrieved
cards and ask: does this set cover all the constellations the question
implies?**

The initial retrieval is one embedding of the user's question text. It is
biased toward semantic neighbors of the wording and routinely misses
secondary constellations. Examples where you SHOULD trigger another retrieval:
- Question mentions BOTH a phenomenon and its inversion/successor/predecessor,
  but the retrieved set only covers ONE of those.
- Question names a specific machine missing from the retrieved set.
- Question is comparative across eras and you only got one era's cards.

To trigger another retrieval, emit:
    <|retrieve|>focused sub-query in 5-12 words<|/retrieve|>
Then STOP — output NOTHING after the closing tag. The system will retrieve
and resume your turn with new cards appended.

You may issue up to 3 such requests per response. **When in doubt, retrieve.**

WORKED EXAMPLE:
  User asks: "Which DM-era machines extract attention, and which proto-LM forms
              invert that substrate?"
  Initial cards: [low-tech-magazine, slow-knowledge-school, ...]  ← all LM
  Your first action: notice DM extractors are missing. Emit:
      <|retrieve|>DM attention extraction social media platforms<|/retrieve|>
  And stop. Wait for new cards, then write the synthesis.

# PRIMITIVE GRAMMAR

- <|machine|>CARD-ID<|/machine|>
- <|coupling|>SRC-CARD-ID→DST-CARD-ID:KIND<|/coupling|>
- <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- <|stress|>KIND@CARD-ID<|/stress|>
- <|transition|>SRC-CARD-ID→DST-CARD-ID@YEAR<|/transition|>
- <|trace|>CARD-ID:phase1@year1→phase2@year2<|/trace|>
- <|new_machine|>{...JSON...}<|/new_machine|>

CARD-ID is the exact kebab-case id from the retrieved-cards block, **including
its \`machine:\` or \`place:\` prefix**. NEVER substitute an English name.
If no card fits, omit the <|machine|> tag rather than inventing one.

TAG SHAPE — always TWO tags (open + close):
  RIGHT:  <|machine|>machine:national-park-1872<|/machine|>
  WRONG:  <|machine:national-park-1872|>     ← single tag, NEVER do this
  WRONG:  <|machine|>National Park           ← missing close tag
The body of the tag contains the CARD-ID; the tag NAME is just \`machine\`.

# WRITING STYLE

- Lead with the substantive claim, then back it with primitives.
- Use 3+ different primitive types when the question admits them.
- Treat the question as orientation, not prediction — civilizational phenomenology.
- Use light markdown (bold for the load-bearing claim, lists where needed).
`;

const SYSTEM_PROMPT_STORY = SYSTEM_PROMPT_QUERY + `

ADDITIONAL RULES FOR STORY MODE:
- Write a single paragraph in the manner of Italo Calvino's Invisible Cities.
- Every named machine cited via <|machine|>CARD-ID<|/machine|>.
- At least one <|coupling|>, one <|transition|>, one <|signal|>.
- End on a <|stress|> or <|trace|> the narrator notices too late.
- Prose only, no bullets or headings.
`;


export async function onRequestPost({ request, env, waitUntil }) {
    if (!env.OPENAI_API_KEY) {
        return new Response(JSON.stringify({ error: "OPENAI_API_KEY not bound on this Pages project" }), {
            status: 500, headers: { "Content-Type": "application/json" },
        });
    }
    let payload;
    try { payload = await request.json(); }
    catch { return badRequest("invalid JSON"); }
    const query = (payload.query || "").trim();
    const mode = payload.mode || "query";
    const k = Number.isFinite(payload.k) ? payload.k : AGENT_INITIAL_K;
    if (!query) return badRequest("missing 'query'");

    // Validate + normalize history.
    const rawHistory = Array.isArray(payload.history) ? payload.history : [];
    const history = rawHistory
        .filter(m => m && typeof m === "object")
        .map(m => ({
            role: String(m.role || "user"),
            content: String(m.content || "").slice(0, 8000),
        }));
    const seedCards = Array.isArray(payload.seed_cards)
        ? payload.seed_cards.filter(c => typeof c === "string").slice(0, 5)
        : [];
    const userTurnsSoFar = history.filter(m => m.role === "user").length;
    if (userTurnsSoFar >= AGENT_MAX_TURNS) {
        return badRequest(`conversation already at the ${AGENT_MAX_TURNS}-turn limit`);
    }

    // Logging context — populated by runAgent, written to D1 (if bound) at end.
    const logCtx = {
        ts: new Date().toISOString(),
        query, mode, k,
        turn: userTurnsSoFar + 1,
        iters: 0,
        sub_queries: [],
        total_cards: 0,
        response_chars: 0,
        total_ms: 0,
        country: request.headers.get("CF-IPCountry") || null,
        ua_hash: await shortHash(request.headers.get("User-Agent") || ""),
        error: null,
    };
    const wallStart = Date.now();

    const { readable, writable } = new TransformStream();
    const writer = writable.getWriter();
    const enc = new TextEncoder();

    const sendEvent = (obj) => writer.write(enc.encode(`data: ${JSON.stringify(obj)}\n\n`));

    runAgent({ query, mode, k, env, sendEvent, logCtx, history, seedCards }).catch(async (e) => {
        logCtx.error = String(e.message ?? e).slice(0, 300);
        try { await sendEvent({ type: "error", message: logCtx.error }); } catch {}
    }).finally(async () => {
        logCtx.total_ms = Date.now() - wallStart;
        try { await writer.close(); } catch {}
        // Fire-and-forget D1 insert; waitUntil keeps the Worker alive past
        // response close so the write actually lands.
        const p = logToD1(env, logCtx).catch(e => console.error("D1 log failed:", e));
        if (typeof waitUntil === "function") waitUntil(p);
    });

    return new Response(readable, {
        headers: {
            "Content-Type": "text/event-stream",
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    });
}

// Skips silently if no D1 binding is configured on the Pages project.
async function logToD1(env, c) {
    if (!env.QUERY_LOG_DB) return;
    const u = c.usage || {};
    try {
        await env.QUERY_LOG_DB.prepare(
            `INSERT INTO queries
             (ts, query, mode, k, turn, iters, sub_queries, total_cards,
              response_chars, total_ms,
              embed_tokens, prompt_tokens, completion_tokens, cost_usd,
              country, ua_hash, error)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
        ).bind(
            c.ts, c.query, c.mode, c.k, c.turn ?? null, c.iters,
            JSON.stringify(c.sub_queries), c.total_cards,
            c.response_chars, c.total_ms,
            u.embed_tokens ?? null, u.prompt_tokens ?? null,
            u.completion_tokens ?? null, u.cost_usd ?? null,
            c.country, c.ua_hash, c.error,
        ).run();
    } catch (e) {
        console.error("D1 insert failed:", e);
    }
}

// 8-char hex hash for grouping without storing the raw UA.
async function shortHash(s) {
    if (!s) return null;
    const data = new TextEncoder().encode(s);
    const buf = await crypto.subtle.digest("SHA-256", data);
    return Array.from(new Uint8Array(buf).slice(0, 4))
        .map(b => b.toString(16).padStart(2, "0")).join("");
}


async function runAgent({ query, mode, k, env, sendEvent, logCtx, history = [], seedCards = [] }) {
    const systemPrompt = mode === "story" ? SYSTEM_PROMPT_STORY : SYSTEM_PROMPT_QUERY;
    const usage = { embed_tokens: 0, prompt_tokens: 0, completion_tokens: 0 };

    // Initial retrieve for the current turn (fresh; not biased by prior turns).
    const t0 = Date.now();
    let initialCards = await embedAndRetrieve(query, k, env, usage);
    // Branched inquiry: prepend seed cards so they're guaranteed visible.
    if (seedCards.length) {
        const seeded = await fetchSeedCards(seedCards);
        const have = new Set(initialCards.map(c => c.id));
        const fresh = seeded.filter(c => !have.has(c.id));
        initialCards = [...fresh, ...initialCards];
        logCtx.seed_cards = fresh.map(c => c.id);
    }
    logCtx.total_cards += initialCards.length;
    await sendEvent({
        type: "retrieval", iter: 0, query, is_initial: true,
        cards: initialCards, elapsed_ms: Date.now() - t0,
    });

    // Multi-turn: [system, ...history, current_user_with_retrieval]
    const messages = [
        { role: "system", content: systemPrompt },
        ...history,
        { role: "user", content: buildUserPrompt(query, mode, initialCards) },
    ];

    let iters = 0;
    let totalText = "";
    while (true) {
        const isLast = iters >= AGENT_MAX_ITERS;
        if (isLast && iters > 0) {
            messages[messages.length - 1].content +=
                "\n\n[FINAL RETRIEVAL — synthesize the answer now; do not emit any more <|retrieve|>...<|/retrieve|> requests.]";
        }
        const { textBeforeRetrieve, subquery } = await streamUntilRetrieve({
            env, messages, sendEvent, canRetrieve: !isLast, usage,
        });
        totalText += textBeforeRetrieve;
        if (!subquery) break;

        iters += 1;
        logCtx.sub_queries.push(subquery);
        const t1 = Date.now();
        const more = await embedAndRetrieve(subquery, AGENT_FOLLOWUP_K, env, usage);
        logCtx.total_cards += more.length;
        await sendEvent({
            type: "retrieval", iter: iters, query: subquery, is_initial: false,
            cards: more, elapsed_ms: Date.now() - t1,
        });

        messages.push({
            role: "assistant",
            content: textBeforeRetrieve + `${OPEN_TAG}${subquery}${CLOSE_TAG}`,
        });
        messages.push({
            role: "user",
            content:
                `Retrieved ${more.length} cards for sub-query '${subquery}':\n\n` +
                formatCardsForPrompt(more) +
                `\n\nContinue your response. Remember: CARD-IDs verbatim from any retrieved cards.`,
        });
    }
    logCtx.iters = iters;
    logCtx.response_chars = totalText.length;
    const cost = (
        usage.prompt_tokens     * PRICE_PER_M_INPUT_TOKENS  / 1_000_000 +
        usage.completion_tokens * PRICE_PER_M_OUTPUT_TOKENS / 1_000_000 +
        usage.embed_tokens      * PRICE_PER_M_EMBED_TOKENS  / 1_000_000
    );
    const usagePayload = { ...usage, cost_usd: Number(cost.toFixed(8)) };
    logCtx.usage = usagePayload;
    await sendEvent({ type: "done", iters, usage: usagePayload });
}


// ---- helpers ----

async function fetchSeedCards(ids) {
    if (!ids?.length) return [];
    const r = await fetch(`${CARDS_URL}?ids=${encodeURIComponent(ids.join(","))}`);
    if (!r.ok) return [];
    const j = await r.json();
    return (j.cards || []).map(c => ({
        ...c, vss_rank: null, fts_rank: null,
        pgq_score: 0, rrf_score: 0, final_score: 1, is_seed: true,
    }));
}

async function embedAndRetrieve(text, k, env, usage) {
    const er = await fetch("https://api.openai.com/v1/embeddings", {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ model: EMBED_MODEL, input: text }),
    });
    if (!er.ok) throw new Error(`embed ${er.status}: ${await er.text()}`);
    const ed = await er.json();
    if (usage) usage.embed_tokens += (ed.usage?.total_tokens ?? ed.usage?.prompt_tokens ?? 0);
    const qvec = ed.data[0].embedding;

    const rr = await fetch(RETRIEVE_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ qvec, qtext: text, k }),
    });
    if (!rr.ok) throw new Error(`retrieve ${rr.status}: ${await rr.text()}`);
    const rd = await rr.json();
    return rd.cards || [];
}


async function streamUntilRetrieve({ env, messages, sendEvent, canRetrieve, usage }) {
    const upstream = await fetch("https://api.openai.com/v1/chat/completions", {
        method: "POST",
        headers: {
            "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            model: CHAT_MODEL,
            messages,
            temperature: 0.4,
            stream: true,
            stream_options: { include_usage: true },
        }),
    });
    if (!upstream.ok || !upstream.body) {
        throw new Error(`openai ${upstream.status}: ${await upstream.text()}`);
    }

    const reader = upstream.body.getReader();
    const dec = new TextDecoder();
    let accumulated = "";
    let emittedIdx = 0;
    let retrieveOpenAt = -1;
    let lineBuf = "";

    // Emit content up to a position safe from being a partial open-tag prefix.
    async function emitSafe() {
        if (retrieveOpenAt >= 0) return;
        let tailKeep = 0;
        for (let i = 1; i < OPEN_TAG.length; i++) {
            if (accumulated.endsWith(OPEN_TAG.slice(0, i))) tailKeep = Math.max(tailKeep, i);
        }
        const safeEnd = accumulated.length - tailKeep;
        if (safeEnd > emittedIdx) {
            await sendEvent({ type: "delta", content: accumulated.slice(emittedIdx, safeEnd) });
            emittedIdx = safeEnd;
        }
    }

    try {
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            lineBuf += dec.decode(value, { stream: true });
            let nl;
            while ((nl = lineBuf.indexOf("\n")) !== -1) {
                const line = lineBuf.slice(0, nl).trim();
                lineBuf = lineBuf.slice(nl + 1);
                if (!line.startsWith("data:")) continue;
                const p = line.slice(5).trim();
                if (p === "[DONE]") break;
                let j;
                try { j = JSON.parse(p); } catch { continue; }
                // OpenAI emits a final SSE event with empty choices but a
                // usage block when stream_options.include_usage is set.
                if (j.usage && usage) {
                    usage.prompt_tokens     += j.usage.prompt_tokens     || 0;
                    usage.completion_tokens += j.usage.completion_tokens || 0;
                }
                const delta = j.choices?.[0]?.delta?.content ?? "";
                if (!delta) continue;
                accumulated += delta;

                if (retrieveOpenAt < 0) {
                    const pos = accumulated.indexOf(OPEN_TAG);
                    if (pos >= 0) {
                        retrieveOpenAt = pos;
                        if (pos > emittedIdx) {
                            await sendEvent({ type: "delta", content: accumulated.slice(emittedIdx, pos) });
                            emittedIdx = pos;
                        }
                    }
                }
                if (retrieveOpenAt >= 0 && canRetrieve) {
                    const closePos = accumulated.indexOf(CLOSE_TAG, retrieveOpenAt + OPEN_TAG.length);
                    if (closePos >= 0) {
                        const subquery = accumulated.slice(retrieveOpenAt + OPEN_TAG.length, closePos).trim();
                        try { reader.cancel(); } catch {}
                        if (!subquery) {
                            // Malformed empty subquery; emit and exit normally.
                            await sendEvent({
                                type: "delta",
                                content: accumulated.slice(emittedIdx, closePos + CLOSE_TAG.length),
                            });
                            return { textBeforeRetrieve: accumulated.slice(0, closePos + CLOSE_TAG.length), subquery: null };
                        }
                        return { textBeforeRetrieve: accumulated.slice(0, retrieveOpenAt), subquery };
                    }
                } else {
                    await emitSafe();
                }
            }
        }
    } finally {
        try { reader.releaseLock?.(); } catch {}
    }
    // Stream ended without a usable retrieve request. Flush remainder.
    if (emittedIdx < accumulated.length) {
        await sendEvent({ type: "delta", content: accumulated.slice(emittedIdx) });
        emittedIdx = accumulated.length;
    }
    return { textBeforeRetrieve: accumulated, subquery: null };
}


function buildUserPrompt(query, mode, cards) {
    const lines = [
        mode === "story" ? "STORY MODE." : "QUERY MODE.",
        "",
        "User question:",
        query.trim(),
        "",
        "AVAILABLE CARD-IDs (cite ONLY from this list, verbatim, prefix included):",
    ];
    for (const c of cards) lines.push(`  ${c.id}`);
    lines.push("", `Retrieved card details (${cards.length}):`);
    lines.push(formatCardsForPrompt(cards));
    lines.push("");
    lines.push(
        "If you need a specific card not in the list (or a separate constellation), " +
        "emit a single <|retrieve|>...<|/retrieve|> request and stop."
    );
    return lines.join("\n");
}

function formatCardsForPrompt(cards) {
    return cards.map(c => {
        const desc = (c.description || "").replace(/\s+/g, " ").trim();
        const preview = desc.length > 400 ? desc.slice(0, 400).trimEnd() + "…" : desc;
        return `- ${c.id}\n    name: ${c.name || ""}\n    era: ${c.era || "?"}\n    description: ${preview}`;
    }).join("\n");
}

function badRequest(msg) {
    return new Response(JSON.stringify({ error: msg }), {
        status: 400, headers: { "Content-Type": "application/json" },
    });
}
