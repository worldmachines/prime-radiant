// Prime Radiant PoC — browser app (POC_PLAN §5, Stage 1 local-only).
//
// Pipeline:
//   1. Fetch scenarios.json (onboarding panel) + verify /api/health.
//   2. On submit:
//      a. Embed query via OpenAI realtime API.
//      b. POST /api/retrieve  { qvec, qtext, k } → cards JSON.
//      c. Stream chat-completion from OpenAI with primitive-grammar prompts.
//      d. Highlight primitive tokens in the response panel.
//
// Architecture note (deviation from POC_PLAN [LOCKED]): we use a same-origin
// HTTP endpoint instead of duckdb-wasm + Quack ATTACH. Quack ATTACH did not
// push down server-side FTS/VSS functions on DuckDB 1.5.3. See
// site/poc/retrieval.sql header for the full rationale.

import { marked } from "https://cdn.jsdelivr.net/npm/marked@12.0.2/+esm";
import { SYSTEM_PROMPT_QUERY, SYSTEM_PROMPT_STORY, formatUserPrompt } from "./prompts.js";

// All OpenAI traffic goes through same-origin Pages Functions (/api/embed,
// /api/llm) so the key never reaches the browser. In local dev, the same
// paths are served by scripts/_serve_app.py reading OPENAI_API_KEY from .env.

const $status     = document.getElementById("status");
const $queryEl    = document.getElementById("query");
const $modeEl     = document.getElementById("mode");
const $runBtn     = document.getElementById("run");
const $cancelBtn  = document.getElementById("cancel");
const $form       = document.getElementById("query-form");
const $response   = document.getElementById("response");
const $retrieval  = document.getElementById("retrieval");
const $scenarios  = document.getElementById("scenarios");

// The model name is set server-side (Pages Function / local _serve_app.py).
// Browser only knows the abstract endpoint.

const PRIM_RE = /<\|(machine|coupling|signal|stress|transition|trace|new_machine)\|>([\s\S]*?)<\|\/\1\|>/g;


// --- status helpers ---
function setStatus(msg, kind = "info") {
    $status.textContent = msg;
    $status.classList.remove("poc-status--ready", "poc-status--error");
    if (kind === "ready") $status.classList.add("poc-status--ready");
    if (kind === "error") $status.classList.add("poc-status--error");
}


let scenariosData = null;
let activeAbort = null;


// --- shared floating tooltip (hover-preview of cards) ------------------
const $tooltip = document.createElement("div");
$tooltip.className = "card-tooltip";
$tooltip.hidden = true;
document.body.appendChild($tooltip);

let tooltipShowTimer = null;
let tooltipHideTimer = null;

function tooltipHtmlForCard(card) {
    if (!card) return null;
    const desc = (card.description || "").replace(/\s+/g, " ").trim();
    const preview = desc.length > 320 ? desc.slice(0, 320).trimEnd() + "…" : desc;
    const era = card.era ? `<span class="card-tooltip__era">${escapeHtml(card.era)}</span>` : "";
    return (
        `<header class="card-tooltip__head">` +
          `<span class="card-tooltip__id">${escapeHtml(card.id)}</span>` +
          era +
        `</header>` +
        `<div class="card-tooltip__name">${escapeHtml(card.name || "")}</div>` +
        `<p class="card-tooltip__desc">${escapeHtml(preview)}</p>` +
        `<footer class="card-tooltip__foot">click to open card page →</footer>`
    );
}

function placeTooltipNear(trigger) {
    const r = trigger.getBoundingClientRect();
    const margin = 10;
    $tooltip.style.maxWidth = "360px";
    $tooltip.style.visibility = "hidden";
    $tooltip.style.left = "0px";
    $tooltip.style.top = "0px";
    $tooltip.hidden = false;
    const tt = $tooltip.getBoundingClientRect();

    let top  = r.bottom + 8;
    let left = r.left;
    if (top + tt.height > window.innerHeight - margin) top = r.top - tt.height - 8;
    if (top < margin) top = margin;
    const maxLeft = window.innerWidth - tt.width - margin;
    if (left > maxLeft) left = maxLeft;
    if (left < margin) left = margin;

    $tooltip.style.left = `${left + window.scrollX}px`;
    $tooltip.style.top  = `${top  + window.scrollY}px`;
    $tooltip.style.visibility = "";
}

function attachCardHover(el, card) {
    if (!card) return;
    el.addEventListener("mouseenter", () => {
        clearTimeout(tooltipHideTimer);
        clearTimeout(tooltipShowTimer);
        tooltipShowTimer = setTimeout(() => {
            $tooltip.innerHTML = tooltipHtmlForCard(card);
            placeTooltipNear(el);
        }, 180);
    });
    el.addEventListener("mouseleave", () => {
        clearTimeout(tooltipShowTimer);
        tooltipHideTimer = setTimeout(() => { $tooltip.hidden = true; }, 120);
    });
    el.addEventListener("focusin", () => {
        $tooltip.innerHTML = tooltipHtmlForCard(card);
        placeTooltipNear(el);
    });
    el.addEventListener("focusout", () => { $tooltip.hidden = true; });
}


// --- boot: health check + scenarios + draft restore ---
async function checkHealth() {
    setStatus("Checking /api/health…");
    const r = await fetch("/api/health");
    if (!r.ok) throw new Error(`/api/health ${r.status}`);
    const j = await r.json();
    setStatus(`Retrieval server ready — ${j.cards} cards loaded.`, "ready");
    $runBtn.disabled = false;
}

async function loadScenarios() {
    // User-facing onboarding questions. Committed source of truth at
    // site/poc/onboarding.json (orientation-style phenomenology questions,
    // distinct from tests/scenarios.yaml which is benchmark ground-truth).
    const data = await fetch("./onboarding.json").then(r => r.json());
    scenariosData = data;
    renderScenarios(data.questions || []);
}

function renderScenarios(questions) {
    const groups = new Map();
    for (const s of questions) {
        const cat = s.category || "uncategorized";
        if (!groups.has(cat)) groups.set(cat, []);
        groups.get(cat).push(s);
    }
    $scenarios.innerHTML = "";
    for (const [cat, items] of groups) {
        const grp = document.createElement("div");
        grp.className = "scenario-group";
        const title = document.createElement("h3");
        title.className = "scenario-group-title";
        title.textContent = cat;
        grp.appendChild(title);
        for (const s of items) {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "scenario-btn";
            btn.dataset.scenarioId = s.id;
            const labelEl = document.createElement("span");
            labelEl.className = "scenario-btn-label";
            labelEl.textContent = s.label || s.id;
            btn.appendChild(labelEl);
            btn.addEventListener("click", () => onScenarioClick(s));
            grp.appendChild(btn);
        }
        $scenarios.appendChild(grp);
    }
}

function markActiveScenario(id) {
    for (const btn of $scenarios.querySelectorAll(".scenario-btn")) {
        if (btn.dataset.scenarioId === id) btn.setAttribute("aria-current", "true");
        else btn.removeAttribute("aria-current");
    }
}

function onScenarioClick(s) {
    $queryEl.value = (s.query || "").trim();
    $modeEl.value = s.mode || "query";
    markActiveScenario(s.id);
    saveDraft();
    $form.requestSubmit($runBtn);
}


// --- query persistence ---
const DRAFT_KEY = "prime-radiant-poc.draft";
function saveDraft() {
    try {
        localStorage.setItem(DRAFT_KEY, JSON.stringify({
            query: $queryEl.value,
            mode: $modeEl.value,
        }));
    } catch {}
}
function loadDraft() {
    try {
        const raw = localStorage.getItem(DRAFT_KEY);
        if (!raw) return;
        const d = JSON.parse(raw);
        if (d.query) $queryEl.value = d.query;
        if (d.mode)  $modeEl.value  = d.mode;
    } catch {}
}
$queryEl.addEventListener("input", saveDraft);
$modeEl.addEventListener("change", saveDraft);


// --- /api proxy helpers ---
async function embedQuery(text, signal) {
    const r = await fetch("/api/embed", {
        method: "POST",
        signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
    });
    if (!r.ok) throw new Error(`/api/embed ${r.status}: ${await r.text()}`);
    const json = await r.json();
    return json.embedding;
}

async function streamChat(systemPrompt, userPrompt, onDelta, signal) {
    const r = await fetch("/api/llm", {
        method: "POST",
        signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            messages: [
                { role: "system", content: systemPrompt },
                { role: "user",   content: userPrompt   },
            ],
            temperature: 0.4,
        }),
    });
    if (!r.ok || !r.body) throw new Error(`/api/llm ${r.status}: ${await r.text()}`);
    const reader = r.body.getReader();
    const dec = new TextDecoder();
    let buf = "";
    while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let nl;
        while ((nl = buf.indexOf("\n")) !== -1) {
            const line = buf.slice(0, nl).trim();
            buf = buf.slice(nl + 1);
            if (!line.startsWith("data:")) continue;
            const payload = line.slice(5).trim();
            if (payload === "[DONE]") return;
            try {
                const j = JSON.parse(payload);
                const delta = j.choices?.[0]?.delta?.content ?? "";
                if (delta) onDelta(delta);
            } catch {}
        }
    }
}


// --- retrieval via local API ---
async function retrieve(qvec, qtext, k, signal) {
    const r = await fetch("/api/retrieve", {
        method: "POST",
        signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ qvec, qtext, k }),
    });
    if (!r.ok) throw new Error(`/api/retrieve ${r.status}: ${await r.text()}`);
    const j = await r.json();
    return j;  // { cards: [...], elapsed_ms }
}


// --- response rendering: markdown + primitive highlighting ---
function escapeHtml(s) {
    return s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}
function escapeAttr(s) {
    return escapeHtml(s).replaceAll('"', "&quot;").replaceAll("'", "&#39;");
}

// Per-kind glyph shown as a small leading marker. We hide the raw <|kind|>
// wrapper tags entirely and convey the type via color + glyph + tooltip.
const PRIM_GLYPHS = {
    machine:     "◆",
    coupling:    "⇄",
    signal:      "⌁",
    stress:      "⚠",
    transition:  "→",
    trace:       "⇝",
    new_machine: "✦",
};

let currentCardsById = new Map();

function renderPrimitiveChip(kind, body) {
    const trimmed = body.trim();
    const glyph = PRIM_GLYPHS[kind] || "•";
    const rawForm = `<|${kind}|>${trimmed}<|/${kind}|>`;  // for tooltip
    const tip = escapeAttr(rawForm);

    if (kind === "machine") {
        // Resolve to friendly name + link if we recognize the card id.
        const card = currentCardsById.get(trimmed);
        const label = card ? card.name : trimmed;
        const href = cardHref(trimmed);
        return (
            `<a class="prim prim-${kind}" href="${href}" target="_blank" rel="noopener" title="${tip}">` +
              `<span class="prim-glyph">${glyph}</span>${escapeHtml(label)}` +
            `</a>`
        );
    }

    if (kind === "new_machine") {
        // Body is JSON; render as a collapsible details block, but inline-friendly.
        return (
            `<span class="prim prim-${kind}" title="${tip}">` +
              `<span class="prim-glyph">${glyph}</span>proposed: ${escapeHtml(trimmed.slice(0, 60))}` +
              (trimmed.length > 60 ? "…" : "") +
            `</span>`
        );
    }

    return (
        `<span class="prim prim-${kind}" title="${tip}">` +
          `<span class="prim-glyph">${glyph}</span>${escapeHtml(trimmed)}` +
        `</span>`
    );
}

// Three-step render: substitute primitives → placeholders, run marked, re-inject.
// Placeholders use §§ delimiters which marked passes through as plain text.
function renderResponse(text) {
    const placeholders = [];
    PRIM_RE.lastIndex = 0;
    const placeholderized = text.replace(PRIM_RE, (_full, kind, body) => {
        const i = placeholders.length;
        placeholders.push(renderPrimitiveChip(kind, body));
        return `§§PRIM-${i}§§`;
    });
    let html;
    try {
        html = marked.parse(placeholderized, { breaks: false, gfm: true });
    } catch (e) {
        console.warn("marked failed; falling back to plain text", e);
        html = `<p>${escapeHtml(placeholderized)}</p>`;
    }
    html = html.replace(/§§PRIM-(\d+)§§/g, (_, i) => placeholders[Number(i)] || "");
    return html;
}
function setResponseText(text) {
    $response.innerHTML = renderResponse(text);
    wireMachineChipHovers();
}


// --- retrieval panel rendering ---
function cardSlug(id) {
    // "place:amsterdam-1650" → "amsterdam-1650"; "amazon-…" → "amazon-…"
    const colonIdx = id.indexOf(":");
    return colonIdx >= 0 ? id.slice(colonIdx + 1) : id;
}
function cardHref(id) {
    return `../phase-1/cards/${cardSlug(id)}.html`;
}
function makeAnchor(text, href, className) {
    const a = document.createElement("a");
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    a.className = className;
    a.textContent = text;
    return a;
}

function renderRetrieval(cards) {
    $retrieval.innerHTML = "";
    if (!cards.length) {
        const li = document.createElement("li");
        li.className = "poc-muted";
        li.textContent = "No cards retrieved.";
        $retrieval.appendChild(li);
        return;
    }
    for (const c of cards) {
        const li = document.createElement("li");
        li.className = "retrieval-item";

        const head = document.createElement("div");
        head.className = "retrieval-item__head";
        const idLink = makeAnchor(c.id, cardHref(c.id), "retrieval-item__id");
        const scoreEl = document.createElement("span");
        scoreEl.className = "retrieval-item__score";
        scoreEl.textContent = `score ${Number(c.final_score).toFixed(4)}`;
        head.appendChild(idLink);
        head.appendChild(scoreEl);
        li.appendChild(head);

        const name = makeAnchor(c.name, cardHref(c.id), "retrieval-item__name");
        li.appendChild(name);

        const sig = document.createElement("div");
        sig.className = "retrieval-item__signals";
        if (c.vss_rank !== null && c.vss_rank !== undefined) {
            const chip = document.createElement("span");
            chip.className = "signal-chip signal-chip--vss";
            chip.textContent = `vss #${Number(c.vss_rank)}`;
            sig.appendChild(chip);
        }
        if (c.fts_rank !== null && c.fts_rank !== undefined) {
            const chip = document.createElement("span");
            chip.className = "signal-chip signal-chip--fts";
            chip.textContent = `fts #${Number(c.fts_rank)}`;
            sig.appendChild(chip);
        }
        if (Number(c.pgq_score) > 0) {
            const chip = document.createElement("span");
            chip.className = "signal-chip signal-chip--pgq";
            chip.textContent = `graph ${Number(c.pgq_score)}`;
            sig.appendChild(chip);
        }
        if (c.era) {
            const era = document.createElement("span");
            era.className = "signal-chip";
            era.textContent = "era: " + c.era;
            sig.appendChild(era);
        }
        li.appendChild(sig);

        attachCardHover(li, c);
        $retrieval.appendChild(li);
    }
}

// After response render, wire hover-previews on all <a.prim-machine> chips
// whose card-id we know from the current retrieved set.
function wireMachineChipHovers() {
    if (!currentCardsById.size) return;
    for (const a of $response.querySelectorAll("a.prim-machine")) {
        const href = a.getAttribute("href") || "";
        // href is `../phase-1/cards/<slug>.html`; reverse-lookup the id.
        const slug = href.replace("../phase-1/cards/", "").replace(".html", "");
        let card = null;
        for (const c of currentCardsById.values()) {
            if (cardSlug(c.id) === slug) { card = c; break; }
        }
        if (card) attachCardHover(a, card);
    }
}


// --- form handling ---
async function runQuery(query, mode) {
    setStatus("Embedding query…");
    $response.classList.add("is-streaming");
    setResponseText("");
    $retrieval.innerHTML = '<li class="poc-muted">Retrieving…</li>';
    activeAbort = new AbortController();
    $runBtn.disabled = true;
    $cancelBtn.hidden = false;

    try {
        const qvec = await embedQuery(query, activeAbort.signal);

        setStatus("Running hybrid retrieval on local server…");
        const ret = await retrieve(qvec, query, 10, activeAbort.signal);
        setStatus(`Retrieval: ${ret.cards.length} cards in ${ret.elapsed_ms} ms. Generating response…`);
        renderRetrieval(ret.cards);

        // Populate friendly-name lookup so <|machine|> chips resolve to names.
        currentCardsById = new Map(ret.cards.map(c => [c.id, c]));

        const system = mode === "story" ? SYSTEM_PROMPT_STORY : SYSTEM_PROMPT_QUERY;
        const user = formatUserPrompt(query, ret.cards, mode);

        let full = "";
        const t1 = performance.now();
        let firstTokenAt = null;
        await streamChat(system, user, delta => {
            if (firstTokenAt === null) firstTokenAt = performance.now() - t1;
            full += delta;
            setResponseText(full);
        }, activeAbort.signal);
        const total = performance.now() - t1;
        setStatus(`Done — first token in ${Math.round(firstTokenAt)} ms; total ${(total/1000).toFixed(1)} s.`, "ready");
    } catch (err) {
        if (err.name === "AbortError") {
            setStatus("Cancelled.", "info");
        } else {
            console.error(err);
            setStatus(`Error: ${err.message}`, "error");
            const errEl = document.createElement("div");
            errEl.style.color = "#b03425";
            errEl.style.fontFamily = "var(--ff-mono)";
            errEl.style.fontSize = "0.85rem";
            errEl.textContent = err.message;
            $response.appendChild(errEl);
        }
    } finally {
        $response.classList.remove("is-streaming");
        $runBtn.disabled = false;
        $cancelBtn.hidden = true;
        activeAbort = null;
    }
}

$form.addEventListener("submit", ev => {
    ev.preventDefault();
    const q = $queryEl.value.trim();
    if (!q) return;
    runQuery(q, $modeEl.value);
});

$cancelBtn.addEventListener("click", () => {
    if (activeAbort) activeAbort.abort();
});


// --- boot ---
async function main() {
    loadDraft();
    try {
        await Promise.all([
            checkHealth(),
            loadScenarios(),
        ]);
    } catch (e) {
        console.error(e);
        setStatus("Boot failed: " + e.message, "error");
        $runBtn.disabled = true;
    }
}
main();
