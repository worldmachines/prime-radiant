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
import { initMinimap, loadAndRenderMinimap, lookupCardMeta, primeCardMeta } from "./minimap.js";
// Browser drives /api/agent (server-side agentic loop). The agent endpoint
// handles embedding, retrieval, OpenAI streaming, and follow-up retrievals
// in one SSE response with typed events. Local dev: scripts/_serve_app.py.
// Prod: site/functions/api/agent.js (Pages Function).

const $status        = document.getElementById("status");
const $queryEl       = document.getElementById("query");
const $modeEl        = document.getElementById("mode");
const $runBtn        = document.getElementById("run");
const $cancelBtn     = document.getElementById("cancel");
const $form          = document.getElementById("query-form");
const $retrieval     = document.getElementById("retrieval");
const $scenarios     = document.getElementById("scenarios");
const $conversation  = document.getElementById("conversation");
const $turnCounter   = document.getElementById("turn-counter");
const $resetBtn      = document.getElementById("reset-convo");
const $pastInquiries = document.getElementById("past-inquiries");
const $costMeter     = document.getElementById("cost-meter");
const $costSession   = document.getElementById("cost-session");
const $costDay       = document.getElementById("cost-day");
const $costGlobal    = document.getElementById("cost-global");

const MAX_TURNS = 5;
const DAILY_BUDGET_USD = 5.00;
const WARN_FRACTION = 0.80;

// Per-session cost (resets on page reload). Cumulative across all turns.
let sessionCostUsd = 0;

// Daily cost persists in localStorage under a date key.
const DAILY_COST_KEY = "prime-radiant-cost-by-date";
function todayKey() { return new Date().toISOString().slice(0, 10); }

function loadDailyCost() {
    try {
        const m = JSON.parse(localStorage.getItem(DAILY_COST_KEY) || "{}");
        return m[todayKey()] || 0;
    } catch { return 0; }
}
function addDailyCost(delta) {
    if (!delta) return;
    try {
        const m = JSON.parse(localStorage.getItem(DAILY_COST_KEY) || "{}");
        m[todayKey()] = (m[todayKey()] || 0) + delta;
        // Prune entries older than 14 days.
        const cutoff = new Date(Date.now() - 14*24*60*60*1000).toISOString().slice(0, 10);
        for (const k of Object.keys(m)) if (k < cutoff) delete m[k];
        localStorage.setItem(DAILY_COST_KEY, JSON.stringify(m));
    } catch {}
}

function formatUsd(n) {
    if (n < 0.001) return `$${n.toFixed(6)}`;
    return `$${n.toFixed(4)}`;
}

function refreshCostMeter() {
    if ($costMeter.hidden) $costMeter.hidden = false;
    $costSession.textContent = `session: ${formatUsd(sessionCostUsd)}`;
    const today = loadDailyCost();
    $costDay.textContent = `today: ${formatUsd(today)} / $${DAILY_BUDGET_USD.toFixed(2)}`;
    $costMeter.classList.toggle("cost-meter--warn", today >= DAILY_BUDGET_USD * WARN_FRACTION);
    $costMeter.classList.toggle("cost-meter--over", today >= DAILY_BUDGET_USD);
}

function recordCost(usage) {
    if (!usage || typeof usage.cost_usd !== "number") return;
    sessionCostUsd += usage.cost_usd;
    addDailyCost(usage.cost_usd);
    refreshCostMeter();
    // Refresh the global counter shortly after; the new write should be visible.
    setTimeout(refreshGlobalStats, 500);
}

async function refreshGlobalStats() {
    try {
        const r = await fetch("/api/stats", { cache: "no-store" });
        if (!r.ok) return;
        const j = await r.json();
        if (j.all_time_cost_usd == null) {
            $costGlobal.hidden = true;
            return;
        }
        $costGlobal.hidden = false;
        $costGlobal.textContent =
            `all users: ${formatUsd(j.all_time_cost_usd)} · ${j.all_time_queries} queries`;
    } catch {
        // ignore — global stats are best-effort
    }
}

// The model name is set server-side (Pages Function / local _serve_app.py).
// Browser only knows the abstract endpoint.

// Two forms we tolerate from the model:
//   canonical: <|machine|>CARD-ID<|/machine|>     ← proper open+close
//   shorthand: <|machine:CARD-ID|>                 ← single-tag form the
//                                                    model sometimes emits
const PRIM_RE = /<\|(machine|coupling|signal|stress|transition|trace|new_machine)\|>([\s\S]*?)<\|\/\1\|>/g;
const PRIM_SHORTHAND_RE = /<\|(machine|coupling|signal|stress|transition|trace|new_machine):([^|<>]+?)\|>/g;


// --- status helpers ---
function setStatus(msg, kind = "info") {
    $status.textContent = msg;
    $status.classList.remove("poc-status--ready", "poc-status--error");
    if (kind === "ready") $status.classList.add("poc-status--ready");
    if (kind === "error") $status.classList.add("poc-status--error");
}


let scenariosData = null;
let activeAbort = null;

// ----------------------------------------------------------------------------
// Conversation state. `conversation` is the full history of completed turns
// plus (during streaming) one in-progress assistant turn.
//
// Shape:
//   [{ role: "user",      content: string },
//    { role: "assistant", content: string,
//      retrievalSteps: [retrievalEvent], iters: number,
//      mode: "query"|"story", streaming?: true }]
// ----------------------------------------------------------------------------
let conversation = [];

function userTurnCount() {
    return conversation.filter(m => m.role === "user").length;
}
function nextTurnIndex() { return userTurnCount() + 1; }
function reachedLimit()  { return userTurnCount() >= MAX_TURNS; }

function updateTurnCounter() {
    const n = userTurnCount();
    const next = n + 1;
    if (reachedLimit()) {
        $turnCounter.textContent = `Conversation full (${n}/${MAX_TURNS}) — start a new one`;
        $turnCounter.classList.add("turn-counter--full");
    } else {
        $turnCounter.textContent = `Turn ${next} of ${MAX_TURNS}`;
        $turnCounter.classList.remove("turn-counter--full");
    }
    $queryEl.disabled = reachedLimit();
    if (!reachedLimit() && !activeAbort) $runBtn.disabled = false;
    else if (reachedLimit()) $runBtn.disabled = true;
}

function resetConversation() {
    if (activeAbort) activeAbort.abort();
    conversation = [];
    currentCardsById = new Map();
    delete window.__convoId;
    delete window.__convoStarted;
    $conversation.innerHTML = "";
    $retrieval.innerHTML = '<li class="poc-muted">No retrievals yet.</li>';
    $queryEl.value = "";
    saveDraft();
    updateTurnCounter();
    renderPastInquiries();
    setStatus("New inquiry — ready.", "ready");
}

// Serializable history to send to /api/agent: every completed turn (drop the
// streaming one if any), with retrievalSteps stripped (server doesn't need them).
function buildHistoryForRequest() {
    return conversation
        .filter(m => !m.streaming)
        .map(m => ({ role: m.role, content: m.content }));
}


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


// streamAgent — POSTs to /api/agent with {query, mode, k} and dispatches
// typed events to handler callbacks. Event types from the server:
//   { type: "retrieval", iter, query, is_initial, cards, elapsed_ms }
//   { type: "delta",     content }
//   { type: "done",      iters }
//   { type: "error",     message }
async function streamAgent(query, mode, k, history, handlers, signal, extraBody = {}) {
    const r = await fetch("/api/agent", {
        method: "POST",
        signal,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, mode, k, history, ...extraBody }),
    });
    if (!r.ok || !r.body) throw new Error(`/api/agent ${r.status}: ${await r.text()}`);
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
            if (!payload) continue;
            let event;
            try { event = JSON.parse(payload); }
            catch { continue; }
            const fn = handlers[event.type];
            if (fn) fn(event);
        }
    }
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
    // Pass 1: canonical <|kind|>BODY<|/kind|>
    PRIM_RE.lastIndex = 0;
    let placeholderized = text.replace(PRIM_RE, (_full, kind, body) => {
        const i = placeholders.length;
        placeholders.push(renderPrimitiveChip(kind, body));
        return `§§PRIM-${i}§§`;
    });
    // Pass 2: shorthand <|kind:BODY|>
    PRIM_SHORTHAND_RE.lastIndex = 0;
    placeholderized = placeholderized.replace(PRIM_SHORTHAND_RE, (_full, kind, body) => {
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
// Per-turn renderers — append/update DOM in $conversation.
function renderUserTurn(text) {
    const li = document.createElement("li");
    li.className = "convo-turn convo-turn--user";
    li.innerHTML = `<div class="convo-turn__role">you</div><div class="convo-turn__body"></div>`;
    li.querySelector(".convo-turn__body").textContent = text;
    $conversation.appendChild(li);
    li.scrollIntoView({ behavior: "smooth", block: "end" });
    return li;
}

function renderAssistantTurn() {
    const li = document.createElement("li");
    li.className = "convo-turn convo-turn--assistant is-streaming";
    li.innerHTML = `
        <div class="convo-turn__role">prime radiant</div>
        <div class="convo-turn__body response-panel"></div>
    `;
    $conversation.appendChild(li);
    li.scrollIntoView({ behavior: "smooth", block: "end" });
    return li;
}

function updateAssistantBody(li, text) {
    const body = li.querySelector(".convo-turn__body");
    body.innerHTML = renderResponse(text);
    wireMachineChipHovers(body);
}

function finishAssistantTurn(li) {
    li.classList.remove("is-streaming");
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

// Render the full agent retrieval history. `steps` is an array of events
// each with {iter, query, cards, elapsed_ms, is_initial}. The initial step
// is open by default; follow-ups open by default too (so user notices that
// the system did more work). Cards are deduped per-step.
function renderRetrievalSteps(steps) {
    $retrieval.innerHTML = "";
    if (!steps.length) {
        const li = document.createElement("li");
        li.className = "poc-muted";
        li.textContent = "No retrievals yet.";
        $retrieval.appendChild(li);
        return;
    }
    for (const step of steps) {
        const wrap = document.createElement("li");
        wrap.className = "retrieval-step";
        const det = document.createElement("details");
        det.open = true;
        const sum = document.createElement("summary");
        sum.className = "retrieval-step__summary";
        const label = step.is_initial
            ? `Initial retrieval (${step.cards.length} cards · ${step.elapsed_ms} ms)`
            : `Follow-up #${step.iter} (${step.cards.length} cards · ${step.elapsed_ms} ms)`;
        const labelEl = document.createElement("span");
        labelEl.className = "retrieval-step__label";
        labelEl.textContent = label;
        sum.appendChild(labelEl);
        if (!step.is_initial) {
            const queryEl = document.createElement("span");
            queryEl.className = "retrieval-step__query";
            queryEl.textContent = `"${step.query}"`;
            sum.appendChild(queryEl);
        }
        det.appendChild(sum);
        const list = document.createElement("ol");
        list.className = "retrieval-step__list";
        for (const c of step.cards) list.appendChild(renderRetrievalItem(c));
        det.appendChild(list);
        wrap.appendChild(det);
        $retrieval.appendChild(wrap);
    }
}

function renderRetrievalItem(c) {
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
        return li;
}

// After response render, wire hover-previews on <a.prim-machine> chips in a
// given DOM scope whose card-id we know.
function wireMachineChipHovers(scope) {
    if (!currentCardsById.size || !scope) return;
    for (const a of scope.querySelectorAll("a.prim-machine")) {
        const href = a.getAttribute("href") || "";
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
    if (reachedLimit()) {
        setStatus("Conversation is full — click \"New conversation\" to start over.", "error");
        return;
    }
    setStatus("Starting agent…");

    // Push the user turn into state + UI; render an empty assistant turn next.
    conversation.push({ role: "user", content: query });
    renderUserTurn(query);
    const asstLi = renderAssistantTurn();
    const asstTurn = {
        role: "assistant", content: "", mode,
        retrievalSteps: [], iters: 0, streaming: true,
    };
    conversation.push(asstTurn);

    // Build the history to send (everything except this in-progress turn).
    const historyForRequest = buildHistoryForRequest()
        // drop the user turn we just pushed; server adds it via `query`
        .slice(0, -1);

    activeAbort = new AbortController();
    $runBtn.disabled = true;
    $cancelBtn.hidden = false;
    $queryEl.value = "";
    saveDraft();

    const t0 = performance.now();
    let firstTokenAt = null;

    // If this is the first turn of a branched inquiry, pass the seed card
    // (and drop the marker so subsequent turns don't re-pin it).
    const extraBody = {};
    if (window.__branchedFrom && userTurnCount() === 1) {
        extraBody.seed_cards = [window.__branchedFrom.seed_card_id];
        asstTurn.branchedFrom = window.__branchedFrom;
        // Keep __branchedFrom on the window so persist captures it via metadata
        // accessors, but we don't want to re-send on later turns.
    }

    try {
        await streamAgent(query, mode, 8, historyForRequest, {
            retrieval: ev => {
                asstTurn.retrievalSteps.push(ev);
                for (const c of ev.cards) {
                    currentCardsById.set(c.id, c);
                    primeCardMeta(c);  // feed full meta into minimap's hover cache
                }
                renderRetrievalSteps(combineSteps());
                // Update the minimap with the union of all retrieved card-ids so far.
                loadAndRenderMinimap([...currentCardsById.keys()]);
                if (ev.is_initial) {
                    setStatus(`Initial retrieval: ${ev.cards.length} cards in ${ev.elapsed_ms} ms…`);
                } else {
                    setStatus(`Follow-up #${ev.iter}: "${ev.query}" — ${ev.cards.length} cards in ${ev.elapsed_ms} ms…`);
                }
            },
            delta: ev => {
                if (firstTokenAt === null) firstTokenAt = performance.now() - t0;
                asstTurn.content += ev.content;
                updateAssistantBody(asstLi, asstTurn.content);
            },
            done: ev => {
                asstTurn.iters = ev.iters;
                if (ev.usage) recordCost(ev.usage);
                const total = performance.now() - t0;
                const iterText = ev.iters > 0
                    ? ` · ${ev.iters} agentic retrieval${ev.iters === 1 ? "" : "s"}` : "";
                const costText = ev.usage
                    ? ` · ${formatUsd(ev.usage.cost_usd)}` : "";
                setStatus(
                    `Done — first token ${Math.round(firstTokenAt ?? 0)} ms · total ${(total/1000).toFixed(1)} s${iterText}${costText}.`,
                    "ready",
                );
            },
            error: ev => { setStatus(`Error: ${ev.message}`, "error"); },
        }, activeAbort.signal, extraBody);
    } catch (err) {
        if (err.name === "AbortError") {
            setStatus("Cancelled.", "info");
        } else {
            console.error(err);
            setStatus(`Error: ${err.message}`, "error");
            const errEl = document.createElement("div");
            errEl.className = "convo-turn__error";
            errEl.textContent = err.message;
            asstLi.appendChild(errEl);
        }
    } finally {
        delete asstTurn.streaming;
        finishAssistantTurn(asstLi);
        $cancelBtn.hidden = true;
        activeAbort = null;
        updateTurnCounter();
        persistConversation();
        // The branch seed only applies to the first turn; clear it so
        // subsequent turns of this same inquiry don't re-pin.
        if (extraBody.seed_cards) delete window.__branchedFrom;
    }
}

// All retrieval steps from all assistant turns so far, in order.
function combineSteps() {
    return conversation
        .filter(m => m.role === "assistant")
        .flatMap(m => m.retrievalSteps);
}

// --- localStorage persistence (foundation for the logbook page) ---
const STORAGE_KEY = "prime-radiant-logbook";

function loadAllInquiries() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
    catch { return []; }
}

function formatInquiryTime(iso) {
    try {
        const d = new Date(iso);
        const now = new Date();
        if (d.toDateString() === now.toDateString()) {
            return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
        }
        return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
    } catch { return ""; }
}

function renderPastInquiries() {
    const all = loadAllInquiries();
    if (!all.length) {
        $pastInquiries.innerHTML = '<li class="poc-muted">None yet.</li>';
        return;
    }
    // Sort most-recent first; show up to 12 in the side panel.
    const sorted = [...all].sort((a, b) =>
        String(b.updated_at).localeCompare(String(a.updated_at)));
    $pastInquiries.innerHTML = "";
    for (const inq of sorted.slice(0, 12)) {
        const firstUser = inq.messages.find(m => m.role === "user");
        if (!firstUser) continue;
        const turns = inq.messages.filter(m => m.role === "user").length;
        const li = document.createElement("li");
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "past-inquiry-btn";
        if (inq.id === window.__convoId) btn.setAttribute("aria-current", "true");
        btn.innerHTML = `
            <span class="past-inquiry-head">
                <span class="past-inquiry-time">${escapeHtml(formatInquiryTime(inq.updated_at))}</span>
                <span class="past-inquiry-turns">${turns}T</span>
            </span>
            <span class="past-inquiry-preview"></span>
        `;
        btn.querySelector(".past-inquiry-preview").textContent =
            firstUser.content.replace(/\s+/g, " ").slice(0, 95);
        btn.addEventListener("click", () => loadInquiry(inq.id));
        li.appendChild(btn);
        $pastInquiries.appendChild(li);
    }
}

function loadInquiry(id) {
    const inq = loadAllInquiries().find(c => c.id === id);
    if (!inq) return;
    if (activeAbort) activeAbort.abort();
    window.__convoId = inq.id;
    window.__convoStarted = inq.started_at;
    conversation = inq.messages.map(m => ({
        role: m.role,
        content: m.content,
        mode: m.mode || "query",
        iters: m.iters || 0,
        retrievalSteps: [],   // card details aren't persisted; show empty
    }));
    $conversation.innerHTML = "";
    for (const m of conversation) {
        if (m.role === "user") {
            renderUserTurn(m.content);
        } else {
            const li = renderAssistantTurn();
            li.classList.remove("is-streaming");
            updateAssistantBody(li, m.content);
        }
    }
    $retrieval.innerHTML =
        '<li class="poc-muted">Past inquiry loaded. Card details from prior turns aren\'t cached; continue the inquiry to fetch fresh ones.</li>';
    updateTurnCounter();
    renderPastInquiries();   // update active highlight
    setStatus(`Loaded inquiry from ${formatInquiryTime(inq.updated_at)} — continue or start new.`, "ready");
}

function persistConversation() {
    if (conversation.length === 0) return;
    try {
        const all = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
        // Update or insert the current conversation by session id.
        if (!window.__convoId) window.__convoId = String(Date.now());
        const entry = {
            id: window.__convoId,
            started_at: window.__convoStarted || (window.__convoStarted = new Date().toISOString()),
            updated_at: new Date().toISOString(),
            messages: conversation.map(m => ({
                role: m.role,
                content: m.content,
                mode: m.mode,
                iters: m.iters,
                retrievalSteps: (m.retrievalSteps || []).map(s => ({
                    iter: s.iter, query: s.query, is_initial: s.is_initial,
                    elapsed_ms: s.elapsed_ms,
                    card_ids: s.cards.map(c => c.id),
                })),
            })),
        };
        const idx = all.findIndex(c => c.id === entry.id);
        if (idx >= 0) all[idx] = entry; else all.push(entry);
        // Cap stored conversations to last 50 so localStorage doesn't bloat.
        while (all.length > 50) all.shift();
        localStorage.setItem(STORAGE_KEY, JSON.stringify(all));
        renderPastInquiries();
    } catch (e) {
        console.warn("persistConversation failed:", e);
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

$resetBtn.addEventListener("click", () => {
    resetConversation();
});


// --- branch-from-node ---
const $branchForm = document.getElementById("branch-form");
const $branchCardName = document.getElementById("branch-card-name");
const $branchQuery = document.getElementById("branch-query");
const $branchSubmit = document.getElementById("branch-submit");
const $branchCancel = document.getElementById("branch-cancel");
let _branchCardId = null;

function openBranchForm(card) {
    _branchCardId = card.id;
    $branchCardName.textContent = card.name || card.id;
    $branchQuery.value = "";
    $branchForm.hidden = false;
    setTimeout(() => $branchQuery.focus(), 50);
}
function closeBranchForm() {
    $branchForm.hidden = true;
    _branchCardId = null;
}
$branchCancel.addEventListener("click", closeBranchForm);
$branchForm.addEventListener("click", (e) => { if (e.target === $branchForm) closeBranchForm(); });
$branchSubmit.addEventListener("click", () => {
    const text = $branchQuery.value.trim();
    if (!text || !_branchCardId) return;
    const seed = _branchCardId;
    const parentId = window.__convoId || null;
    closeBranchForm();
    // close the modal if it's open, the new inquiry starts in the main panel
    document.getElementById("minimap-modal").hidden = true;
    // Persist current convo, then reset and start fresh with the branch metadata.
    persistConversation();
    resetConversation();
    window.__branchedFrom = { parent_inquiry_id: parentId, seed_card_id: seed };
    $queryEl.value = text;
    $modeEl.value = "query";
    saveDraft();
    $form.requestSubmit($runBtn);
});

// Hook called by minimap on hover.
function onMinimapNodeHover(payload) {
    if (!payload) {
        document.getElementById("card-tooltip").hidden = true;
        return;
    }
    const { event, card } = payload;
    // Look up best-known card meta: retrieved-cards map first, then minimap
    // cache (which hydrates bridge-node descriptions in the background).
    const tipCard = currentCardsById.get(card.id) || lookupCardMeta(card.id, card);
    document.getElementById("card-tooltip").innerHTML = tooltipHtmlForCard(tipCard);
    // Use the actual hovered element so the tooltip lands next to the node.
    const target = event.target.closest("g") || event.target;
    placeTooltipNear(target);
}

// --- boot ---
async function main() {
    loadDraft();
    renderPastInquiries();
    updateTurnCounter();
    refreshCostMeter();
    refreshGlobalStats();
    initMinimap({
        onNodeClick: ({ card }) => openBranchForm(card),
        onNodeHover: onMinimapNodeHover,
    });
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
