// Prime Radiant — Inquiry.
//
// Plan §18.1(a): this page's backend is the trunk API, not OpenAI. One call:
//
//   POST {base}/api/ask  { question, head, register?, pivot_year? }
//     → HeadResult JSON: { text, cited_card_ids, sidecar, trace, … }
//
// The three heads it drives:
//   query    — explain from the KG, cited.
//   story    — WS-S Calvino layer; `register` names the narrator and
//              `pivot_year` the year. The narrator succession is a partition of
//              time, so the picker is drawn as a time axis rather than a
//              dropdown, and typing a year moves the narrator the way the
//              trunk's own narrator_for_year does.
//   prophecy — WS5; same machinery, different menu. `register` names one of six
//              voices and `pivot_year` the year reasoned from. The answer is
//              conditional (a trigger set), and the §15.2 vault rule decides
//              whether it is published or a watchlist — which the page shows
//              rather than hides.
//
// Every answer carries sidecar.atlas_view — the §18.2 deep link showing how it
// was arrived at. It is the page's one loud affordance.

const $ = (id) => document.getElementById(id);

// ── endpoint ────────────────────────────────────────────────────────────────
// Production serves the page and the API from the same origin. The local dev
// server (python -m http.server 8642 over site/) does not, so fall back to the
// trunk server's default port.
const API_BASE = (() => {
  const { hostname, port } = location;
  const isLocal = hostname === "localhost" || hostname === "127.0.0.1";
  if (isLocal && port !== "8787") return "http://127.0.0.1:8787";
  return "";
})();

// ── narrator succession (mirrors src/prime_radiant/trunk/story.py) ──────────
const NARRATORS = [
  { key: "wanderer",      title: "The Wanderer",      from: 1000, to: 1500, gloss: "Traveller-chronicle. Knows only what he passed through." },
  { key: "chronicler",    title: "The Chronicler",    from: 1500, to: 1800, gloss: "Encyclopedist. Catalogues an apparatus for a reader who will never see it." },
  { key: "historian",     title: "The Historian",     from: 1800, to: 2000, gloss: "Retrospective and causal. Knows the outcome and takes a position on it." },
  { key: "documentarian", title: "The Documentarian", from: 2000, to: 2100, gloss: "Embedded and partisan. Reports from inside while it is happening." },
  { key: "cartographer",  title: "The Cartographer",  from: 2100, to: 2276, gloss: "Non-human synthesist. Reads centuries as terrain." },
];
const AXIS_FROM = 1000;
const AXIS_TO = 2276;

const narratorForYear = (year) => {
  if (!Number.isFinite(year)) return NARRATORS[3];
  for (const n of NARRATORS) if (year < n.to) return year >= n.from ? n : NARRATORS[0];
  return NARRATORS[NARRATORS.length - 1];
};

// ── prophecy registers (mirrors src/prime_radiant/trunk/prophecy.py) ────────
// Five of the six own an era band and are the default there; mcluhan is never
// a default — a probe is chosen, not fallen into — so it sits at the end.
const REGISTERS = [
  { key: "quatrain",  title: "Quatrain",  from: 1000, to: 1500, gloss: "Nostradamus compression: four lines, imagery carrying structure." },
  { key: "delphic",   title: "Delphic",   from: 1500, to: 1800, gloss: "Second person, conditional. Reads differently depending on who you are." },
  { key: "toffler",   title: "Toffler",   from: 1800, to: 2000, gloss: "Wave analysis. Who surfs, who drowns." },
  { key: "seldon",    title: "Seldon",    from: 2000, to: 2100, gloss: "Actuarial calm. Probability flows, crisis points, dates as bands." },
  { key: "visionary", title: "Visionary", from: 2100, to: 2276, gloss: "Rao mode. Salience bets, negative prophecies, category succession." },
  { key: "mcluhan",   title: "McLuhan",   from: null, to: null, gloss: "Aphoristic probes: inversions of the brief's tensions." },
];

const registerForYear = (year) => {
  if (!Number.isFinite(year)) return REGISTERS[3];
  for (const r of REGISTERS) {
    if (r.from === null) continue;
    if (year < r.to) return year >= r.from ? r : REGISTERS[0];
  }
  return REGISTERS[4];
};

// ── state ───────────────────────────────────────────────────────────────────
const state = {
  head: "query",
  narrator: null,      // null = let the year decide
  register: null,      // null = let the pivot year decide
  year: 1650,
  pivot: 2026,
  health: null,        // /api/health, the registry every control is built from
  lenses: [],          // WS6: selected lens keys, in the order they were picked
  inFlight: null,
};

const RECENT_KEY = "pr.inquiry.recent.v2";

// ── boot ────────────────────────────────────────────────────────────────────
// The call is at the foot of the file, not here: init() reaches helpers that
// are `const` arrows further down, and a const is not hoisted. Booting from
// the top threw the moment a returning reader had a saved inquiry to render.

function init() {
  buildAxis();
  syncSuccession();
  buildRegisterAxis();
  wireHeads();
  wireForm();
  loadExamples();
  renderRecent();
  checkHealth();
}

// ── health ──────────────────────────────────────────────────────────────────
async function checkHealth() {
  const dot = document.querySelector(".inq-corpus__dot");
  const text = $("corpus-text");
  try {
    const r = await fetch(`${API_BASE}/api/health`);
    if (!r.ok) throw new Error(`/api/health ${r.status}`);
    const h = await r.json();
    state.health = h;
    buildLensRow();
    dot.dataset.state = "live";
    const stamp = h.corpus_manifest_hash ? h.corpus_manifest_hash.slice(0, 12) : "unstamped";
    text.innerHTML =
      `<strong>${fmt(h.cards)} cards</strong>, ${fmt(h.nodes)} nodes, ${fmt(h.edges)} edges` +
      ` · answering through <span class="mono">${esc(h.model || "the configured model")}</span>` +
      ` · corpus <span class="mono">${esc(stamp)}</span>`;
  } catch (err) {
    dot.dataset.state = "down";
    text.innerHTML = API_BASE
      ? `No trunk server at <span class="mono">${esc(API_BASE)}</span>. Start one with ` +
        `<span class="mono">uv run python -m prime_radiant.trunk.server --port 8787</span>.`
      : "The trunk server is not answering. Questions will fail until it is back.";
  }
}

// ── head selector ───────────────────────────────────────────────────────────
const HEAD_ORDER = ["query", "story", "prophecy"];

const SEND_LABEL = { query: "Ask", story: "Compose", prophecy: "Prophesy" };
const PLACEHOLDER = {
  query: "What made Amsterdam the hinge of the seventeenth-century world economy?",
  story: "Tell the story of a rope-maker's daughter carrying a ledger across Amsterdam.",
  prophecy:
    "The Divergence era's compounding potentials are loading against institutions built for Modernity — what follows?",
};

function wireHeads() {
  document.querySelectorAll(".head").forEach((btn) => {
    btn.addEventListener("click", () => setHead(btn.dataset.head));
    btn.addEventListener("keydown", (e) => {
      if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
      e.preventDefault();
      const step = e.key === "ArrowRight" ? 1 : -1;
      const i = HEAD_ORDER.indexOf(state.head);
      setHead(HEAD_ORDER[(i + step + HEAD_ORDER.length) % HEAD_ORDER.length], true);
    });
  });
}

function setHead(head, focus = false) {
  state.head = head;
  document.querySelectorAll(".head").forEach((b) => {
    const on = b.dataset.head === head;
    b.classList.toggle("is-on", on);
    b.setAttribute("aria-checked", String(on));
    if (on && focus) b.focus();
  });
  $("succession").hidden = head !== "story";
  $("registers").hidden = head !== "prophecy";
  $("send").textContent = SEND_LABEL[head] || "Ask";
  $("question").placeholder = PLACEHOLDER[head] || PLACEHOLDER.query;
  syncLenses();
}

// ── the lens row (WS6 panels of priors) ─────────────────────────────────────
// Everything here is read from /api/health: the roster, the cap, the floor,
// and which heads take a panel at all. Nothing about lenses is written down
// twice — a lens added to the trunk's registry appears here on the next load.

const lensCatalogue = () => state.health?.lenses || [];
const maxLenses = () => Number(state.health?.panel?.max_lenses) || 4;
const minLenses = () => Number(state.health?.panel?.min_lenses) || 2;

// A head takes a panel when its `accepts` says so. Reading the registry rather
// than assuming means a head added later needs no change here.
const headTakesPanel = () => {
  const accepts = state.health?.heads?.[state.head]?.accepts;
  return Array.isArray(accepts) && accepts.includes("panel");
};

// Below the floor there is nothing to diverge from, so the selection is not
// sent — the question goes out unlensed and the note says so.
const panelToSend = () =>
  headTakesPanel() && state.lenses.length >= minLenses() ? [...state.lenses] : null;

function buildLensRow() {
  const row = $("lens-row");
  const catalogue = lensCatalogue();
  row.innerHTML = "";
  catalogue.forEach((lens) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "lens";
    b.dataset.lens = lens.key;
    b.setAttribute("aria-pressed", "false");
    b.title = `${lens.title} — ${lens.prior} (${lens.lineage})`;
    b.innerHTML =
      `<span class="lens__title">${esc(lens.title)}</span>` +
      `<span class="lens__prior">${esc(lens.prior)}</span>`;
    b.addEventListener("click", () => toggleLens(lens.key));
    row.appendChild(b);
  });
  syncLenses();
}

function toggleLens(key) {
  if (state.lenses.includes(key)) {
    state.lenses = state.lenses.filter((k) => k !== key);
  } else if (state.lenses.length < maxLenses()) {
    state.lenses = [...state.lenses, key];
  }
  syncLenses();
}

function lensTitle(key) {
  const found = lensCatalogue().find((l) => l.key === key);
  return found ? found.title : key;
}

// Titles go where a reader is choosing or reading a lens; keys go in the
// data-face provenance lines, which are the trunk's own vocabulary and read
// badly with a title's leading article ("conceded by The material lens, …").
const lensKeys = (keys) => (keys || []).map((k) => esc(k)).join(", ") || "no lens";

function syncLenses() {
  const drawer = $("lenses");
  // No roster on /api/health means a trunk without WS6: hide the control
  // rather than offer one the server would refuse.
  const show = lensCatalogue().length > 0 && headTakesPanel();
  drawer.hidden = !show;
  if (!show) return;

  const cap = maxLenses();
  const floor = minLenses();
  const chosen = state.lenses;

  document.querySelectorAll("[data-lens]").forEach((b) => {
    const on = chosen.includes(b.dataset.lens);
    const full = !on && chosen.length >= cap;
    b.classList.toggle("is-on", on);
    b.setAttribute("aria-pressed", String(on));
    b.setAttribute("aria-disabled", String(full));
  });

  const count = $("lens-count");
  count.textContent = `${chosen.length} / ${cap}`;
  count.classList.toggle("is-cap", chosen.length >= cap);

  const note = $("lens-note");
  if (!chosen.length) {
    note.classList.remove("is-borrowed");
    note.innerHTML =
      `No lens picked — the head answers in its own voice. Pick ${floor} or more ` +
      `and each one answers separately, then a final pass reports where they split.`;
  } else if (chosen.length < floor) {
    // One prior is a reading, not a panel. Say it here rather than let the
    // trunk refuse the request after the reader has waited for it.
    note.classList.add("is-borrowed");
    note.innerHTML =
      `<strong>${esc(lensTitle(chosen[0]))}</strong> on its own is a reading, not a ` +
      `panel — there is nothing for it to diverge from, so this question would go ` +
      `out unlensed. Pick ${floor - chosen.length} more to run it as a panel. ` +
      `<button type="button" class="linkish" data-clear-lenses>Clear</button>`;
  } else {
    note.classList.remove("is-borrowed");
    const n = chosen.length;
    note.innerHTML =
      `<strong>${n} lenses</strong> · <span class="mono">${n + 1} model calls</span> — ` +
      `one run per lens, then one pass over their answers. ` +
      (n >= cap
        ? `That is the cap (<span class="mono">panel.max_lenses = ${cap}</span>); deselect one to swap. `
        : "") +
      `<button type="button" class="linkish" data-clear-lenses>Clear</button>`;
  }
  const clear = note.querySelector("[data-clear-lenses]");
  if (clear) {
    clear.addEventListener("click", () => {
      state.lenses = [];
      syncLenses();
    });
  }
}

// ── the register axis (the prophecy menu, drawn like the narrator menu) ──────
function buildRegisterAxis() {
  const axis = $("register-axis");
  if (!axis) return;
  axis.innerHTML = "";
  REGISTERS.forEach((r) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "band";
    b.dataset.register = r.key;
    b.setAttribute("role", "radio");
    b.title = r.from === null ? `${r.title} — never a default. ${r.gloss}` : `${r.title} · ${r.from}–${r.to}. ${r.gloss}`;
    b.innerHTML =
      `<span class="band__name">${esc(r.title)}</span>` +
      `<span class="band__years mono">${r.from === null ? "on request" : `${r.from}–${r.to}`}</span>`;
    b.addEventListener("click", () => {
      state.register = state.register === r.key ? null : r.key;
      syncRegisters();
    });
    axis.appendChild(b);
  });

  const pivot = $("pivot");
  if (pivot) {
    pivot.addEventListener("input", () => {
      const year = parseInt(pivot.value, 10);
      if (Number.isFinite(year)) state.pivot = year;
      syncRegisters();
    });
  }
  syncRegisters();
}

function syncRegisters() {
  const byYear = registerForYear(state.pivot);
  const active = state.register
    ? REGISTERS.find((r) => r.key === state.register) || byYear
    : byYear;
  document.querySelectorAll("[data-register]").forEach((b) => {
    const on = b.dataset.register === active.key;
    b.classList.toggle("is-on", on);
    b.classList.toggle("is-pinned", on && !!state.register);
    b.setAttribute("aria-checked", String(on));
  });
  const note = $("register-note");
  if (!note) return;
  note.classList.toggle("is-borrowed", !!state.register && active !== byYear);
  note.innerHTML = state.register
    ? `Pinned: <strong>${esc(active.title)}</strong>. ${esc(active.gloss)} ` +
      `<button type="button" class="linkish" data-unpin-register>Let the year choose</button>`
    : `<strong>${esc(active.title)}</strong> — the register ${state.pivot} would use. ${esc(active.gloss)}`;
  // Scoped to the note, like the narrator's unpin: the button exists only in
  // the pinned branch, so a document-wide lookup for it is a lookup for an id
  // the markup does not carry.
  const unpin = note.querySelector("[data-unpin-register]");
  if (unpin) unpin.addEventListener("click", () => { state.register = null; syncRegisters(); });
}

// ── the narrator axis ───────────────────────────────────────────────────────
function buildAxis() {
  const axis = $("axis");
  const span = AXIS_TO - AXIS_FROM;
  axis.innerHTML = "";
  NARRATORS.forEach((n) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "band";
    b.dataset.narrator = n.key;
    b.setAttribute("role", "radio");
    b.style.flexGrow = String((n.to - n.from) / span);
    b.title = `${n.title} · ${n.from}–${n.to}. ${n.gloss}`;
    b.innerHTML =
      `<span class="band__name">${esc(n.title.replace("The ", ""))}</span>` +
      `<span class="band__years mono">${n.from}</span>`;
    b.addEventListener("click", () => {
      // Clicking a band pins that narrator. Clicking the pinned one unpins it,
      // handing the choice back to the year. Pinning a voice from outside the
      // year's band is allowed — the note below says the voice is on loan.
      state.narrator = state.narrator === n.key ? null : n.key;
      syncSuccession();
    });
    axis.appendChild(b);
  });

  $("year").addEventListener("input", (e) => {
    const v = parseInt(e.target.value, 10);
    if (Number.isFinite(v)) state.year = v;
    syncSuccession();
  });
}

const inBand = (year, n) => year >= n.from && year < n.to;

function syncSuccession() {
  const byYear = narratorForYear(state.year);
  const active = state.narrator
    ? NARRATORS.find((n) => n.key === state.narrator)
    : byYear;

  document.querySelectorAll(".band").forEach((b) => {
    const on = b.dataset.narrator === active.key;
    b.classList.toggle("is-on", on);
    b.classList.toggle("is-pinned", on && !!state.narrator);
    b.setAttribute("aria-checked", String(on));
  });

  const note = $("succession-note");
  if (!state.narrator) {
    note.innerHTML = `The year chooses the voice: <strong>${esc(active.title)}</strong>, ${active.from}–${active.to}. ${esc(active.gloss)}`;
    note.classList.remove("is-borrowed");
  } else if (inBand(state.year, active)) {
    note.innerHTML = `<strong>${esc(active.title)}</strong> pinned. ${esc(active.gloss)} <button type="button" class="linkish" data-unpin>Let the year choose</button>`;
    note.classList.remove("is-borrowed");
  } else {
    note.innerHTML = `<strong>${esc(active.title)}</strong> is the voice of ${active.from}–${active.to}, telling ${state.year}. The voice is on loan, and the sidecar will say so. <button type="button" class="linkish" data-unpin>Let the year choose</button>`;
    note.classList.add("is-borrowed");
  }
  const unpin = note.querySelector("[data-unpin]");
  if (unpin) unpin.addEventListener("click", () => { state.narrator = null; syncSuccession(); });
}

// ── asking ──────────────────────────────────────────────────────────────────
function wireForm() {
  $("ask-form").addEventListener("submit", (e) => {
    e.preventDefault();
    submit();
  });
  $("question").addEventListener("keydown", (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
      e.preventDefault();
      submit();
    }
  });
}

async function submit() {
  const question = $("question").value.trim();
  if (!question || state.inFlight) return;

  const body = { question, head: state.head };
  if (state.head === "story") {
    body.pivot_year = state.year;
    body.register = state.narrator || narratorForYear(state.year).key;
  } else if (state.head === "prophecy") {
    body.pivot_year = state.pivot;
    // Left unpinned, the register is omitted and the trunk's own era default
    // decides — the sidecar then records that it was the era's choice.
    if (state.register) body.register = state.register;
  }
  const panel = panelToSend();
  if (panel) body.panel = panel;

  showPending(true);
  $("error").hidden = true;
  $("answer").hidden = true;
  $("send").disabled = true;

  const started = Date.now();
  const ticker = setInterval(() => {
    $("pending-elapsed").textContent = `${Math.round((Date.now() - started) / 1000)}s`;
  }, 1000);

  // One id per question, minted here and sent on every hop below. The retry
  // sends `<id>-r2`, so a plain substring grep for the id the reader quotes
  // finds both attempts and their timestamps tell them apart.
  const requestId = newRequestId();

  try {
    let attempt = await ask(body, requestId);
    // One retry, and only one. A 5xx here is the container cold-starting or a
    // hop giving up on a long run; both clear on a second try. A 4xx is the
    // question itself, and asking it again would only waste the reader's time.
    if (attempt.retryable) {
      $("pending-text").textContent = "The trunk did not answer — retrying once…";
      attempt = await ask(body, `${requestId}-r2`);
      if (attempt.error) attempt.error.retried = true;
    }
    if (attempt.error) {
      attempt.error.requestId = requestId;   // the base id: greppable across both
      throw attempt.error;
    }
    renderAnswer(attempt.payload, question, Math.round((Date.now() - started) / 1000));
    remember(question, attempt.payload);
  } catch (err) {
    if (!err.requestId) err.requestId = requestId;
    showFailure(err);
  } finally {
    clearInterval(ticker);
    state.inFlight = null;
    showPending(false);
    $("send").disabled = false;
  }
}

// One attempt at /api/ask under the given correlation id. Returns the payload,
// or an Error plus whether the failure is worth one more go — it never throws,
// so the caller decides about the retry without a try/catch around each go.
async function ask(body, requestId) {
  try {
    state.inFlight = fetch(`${API_BASE}/api/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json", "x-pr-request-id": requestId },
      body: JSON.stringify(body),
    });
    const r = await state.inFlight;
    const payload = await r.json().catch(() => null);
    // The id we sent is echoed by every hop; prefer whatever came back, since
    // that is the one that reached furthest.
    const id =
      r.headers?.get?.("x-pr-request-id") || payload?.error?.request_id || requestId;
    if (r.ok === false) {
      const status = Number(r.status) || 0;
      const err = new Error(payload?.error?.message || `${r.status} ${r.statusText || ""}`.trim());
      err.requestId = id;
      err.status = status;
      // 0 covers a response with no status at all — treat it as transport.
      return { error: err, retryable: status === 0 || status >= 500 };
    }
    return { payload, requestId: id };
  } catch (err) {
    // A network failure, an aborted fetch, a 524 that never became a Response.
    err.requestId = requestId;
    return { error: err, retryable: true };
  }
}

// A v4 UUID if the browser offers one (all current ones do, over HTTPS), and
// something unique-enough if it does not — an id that never arrives is worse
// than an id that is merely not a UUID.
function newRequestId() {
  try {
    if (crypto?.randomUUID) return crypto.randomUUID();
  } catch { /* insecure context */ }
  return `ui-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 10)}`;
}

function showPending(on) {
  $("pending").hidden = !on;
  const panel = panelToSend();
  $("pending-text").textContent = panel
    ? `${panel.length} lenses answering separately, then one pass over them — ` +
      `${panel.length + 1} calls, so this takes longer than one…`
    : {
        story: "Gathering the constraint pack, then composing…",
        prophecy: "Walking the path, reading the brief, then composing…",
      }[state.head] || "Reading the corpus…";
  if (on) $("pending-elapsed").textContent = "0s";
}

function showFailure(err) {
  const box = $("error");
  box.hidden = false;
  const id = err?.requestId;
  box.innerHTML =
    `<p class="failure__what">The trunk did not answer${err?.retried ? ", twice" : ""}.</p>` +
    `<p class="failure__why mono">${esc(String(err.message || err))}</p>` +
    // The one thing that makes this debuggable after the fact: the id is
    // stamped on every log line from here down to the container, so quoting it
    // turns "it broke" into one grep.
    (id
      ? `<p class="failure__do">Quote this id: <span class="mono">${esc(String(id))}</span> — ` +
        `it is on every log line for this question.</p>`
      : "") +
    `<p class="failure__do">${
      API_BASE
        ? `Check that the server is running: <span class="mono">uv run python -m prime_radiant.trunk.server --port 8787</span>`
        : `Try again in a moment. If it keeps failing, the corpus container may be starting up.`
    }</p>`;
}

// ── rendering the answer ────────────────────────────────────────────────────
function renderAnswer(result, question, seconds) {
  const sidecar = result.sidecar || {};
  const verified = (sidecar.inline_citations?.verified) || [];
  const unverified = (sidecar.inline_citations?.unverified) || [];

  // Marker order in the prose is the numbering the reader sees.
  const order = [];
  const numberOf = new Map();
  for (const c of verified) {
    for (const id of c.ids || []) {
      if (!numberOf.has(id)) {
        numberOf.set(id, order.length + 1);
        order.push(id);
      }
    }
  }
  for (const id of result.cited_card_ids || []) {
    if (!numberOf.has(id)) {
      numberOf.set(id, order.length + 1);
      order.push(id);
    }
  }

  $("answer-stamp").innerHTML = stampFor(result, seconds);
  $("answer-title").textContent = question;
  $("answer-body").innerHTML = renderProse(result.text || "", numberOf);

  // The Atlas affordance — the one loud thing on the page.
  const view = sidecar.atlas_view || "/atlas/";
  const bar = $("atlas-bar");
  bar.href = view;
  const year = new URL(view, location.origin).searchParams.get("y");
  const n = order.length;
  $("atlas-detail").textContent =
    n > 0
      ? `${n} ${n === 1 ? "card" : "cards"} lit at ${year || "the reference year"}`
      : `the map at ${year || "the reference year"}`;

  renderPanel(sidecar.panel, numberOf);
  renderCited(order, result, sidecar);
  renderVault(sidecar);
  renderClaimed(unverified);
  renderWorkings(result, sidecar);

  $("answer").hidden = false;
  $("answer").scrollIntoView({ behavior: "smooth", block: "start" });
}

function stampFor(result, seconds) {
  const s = result.sidecar || {};
  const bits = [];
  if (s.panel) {
    const keys = (s.panel.lenses || []).map((l) => l.key);
    bits.push(`<strong>Panel of ${keys.length}</strong>`);
    bits.push(`<span class="mono">${esc(keys.join(" · "))}</span>`);
  }
  if (result.head === "story" && s.narrator) {
    bits.push(`<strong>${esc(s.narrator.title)}</strong>`);
    bits.push(`<span class="mono">${esc(s.narrator.era_band)}</span>`);
    if (s.pivot_year) bits.push(`telling <span class="mono">${s.pivot_year}</span>`);
  } else if (result.head === "prophecy") {
    const reg = s.register_profile?.title || s.register || "Prophecy";
    bits.push(`<strong>${esc(reg)}</strong>`);
    bits.push(s.register_source === "explicit" ? "pinned" : "chosen by the era");
    if (s.pivot_year) bits.push(`as of <span class="mono">${s.pivot_year}</span>`);
    const pub = s.publication || {};
    bits.push(
      `<span class="mono">${Math.round((pub.armed_fraction ?? 0) * 100)}% armed</span> · ` +
        (pub.published ? "published" : "watchlist")
    );
  } else {
    bits.push("<strong>Query head</strong>");
    if (s.pivot_year) bits.push(`as of <span class="mono">${s.pivot_year}</span>`);
  }
  bits.push(`${result.turn_count} turns`);
  bits.push(`${seconds}s`);
  return bits.join(" · ");
}

// Turn the head's [cite_machine:id] markers into numbered reference marks and
// its blank lines into paragraphs. Everything is escaped first — the model's
// output is never trusted as markup.
function renderProse(text, numberOf) {
  const marker = /\[(cite_[a-z_]+)((?::|\()[^\]]*)?\]/g;
  const idRe = /\b((?:machine|place|path|instance|snapshot|coupling|cross_era):[A-Za-z0-9][A-Za-z0-9_.\/-]*)/g;

  const withMarks = esc(text).replace(marker, (whole, _tool, payload) => {
    const ids = [...String(payload || "").matchAll(idRe)].map((m) => m[1]);
    const nums = ids.map((id) => numberOf.get(id)).filter(Boolean);
    if (!nums.length) return "";
    const label = [...new Set(nums)].sort((a, b) => a - b).join(",");
    const target = ids.find((id) => numberOf.has(id));
    return `<a class="mark" href="#cite-${esc(target)}" title="${esc(ids.join(", "))}">${label}</a>`;
  });

  return withMarks
    .split(/\n{2,}/)
    .map((para) => para.trim())
    .filter(Boolean)
    .map((para) => `<p>${para.replace(/\n/g, "<br>")}</p>`)
    .join("");
}

function renderCited(order, result, sidecar) {
  const box = $("cited");
  const list = $("cited-list");
  if (!order.length) {
    box.hidden = true;
    return;
  }
  const constraints = new Map(
    (sidecar.constraints || []).map((c) => [c.id, c])
  );

  $("cited-sub").textContent =
    result.head === "story"
      ? `${order.length} of ${sidecar.constraints?.length ?? order.length} gathered constraints made it into the prose. Each one resolved in the graph.`
      : `Each id below resolved against the graph before it counted as a citation.`;

  list.innerHTML = order
    .map((id, i) => {
      const meta = constraints.get(id);
      const name = meta?.name || prettyId(id);
      const active = meta?.active ? `${meta.active[0] ?? "?"}–${meta.active[1] ?? "now"}` : "";
      const desc = meta?.description ? `<p class="cite__desc">${esc(trim(meta.description, 180))}</p>` : "";
      return `
        <li class="cite" id="cite-${esc(id)}">
          <span class="cite__n mono">${i + 1}</span>
          <div class="cite__body">
            <p class="cite__name">${esc(name)}</p>
            <p class="cite__id mono">${esc(id)}${active ? ` <span class="cite__active">${esc(active)}</span>` : ""}</p>
            ${desc}
            <p class="cite__links">
              <a href="/phase-1/cards/${esc(slug(id))}.html">Card</a>
              <a href="/atlas/?sel=${encodeURIComponent(id)}">Locate on the Atlas</a>
            </p>
          </div>
        </li>`;
    })
    .join("");
  box.hidden = false;
}

// ── the branch map (WS6) ────────────────────────────────────────────────────
// Stepped disclosure, §17: the synthesis prose above is level 0. This is
// level 1 (the spine and the forks) with level 2 — each lens's own run —
// folded behind per-lens disclosure. Nothing the faithfulness pass flagged is
// hidden: a claim no lens made is shown as the synthesist's own, and a lens
// that never answered is shown as a failure rather than as an absence.

const ATTRIBUTION = {
  quoted: {
    badge: "quoted",
    why: () => "copied word for word from this run",
  },
  paraphrase: {
    badge: "paraphrase",
    why: (p) =>
      `not a quotation — ${Math.round((p.support_score || 0) * 100)}% of the ` +
      `claim's vocabulary appears in this run`,
  },
  misattributed: {
    badge: "misattributed",
    why: (p) => `this run does not say it; ${lensKeys(p.supported_by)} does`,
  },
  unattributable: {
    badge: "unattributable",
    why: () => "no lens run says this — the synthesist's own reading",
  },
  unknown_lens: {
    badge: "lens did not run",
    why: (p) => `attributed to ${esc(p.lens || "nothing")}, which is not on this panel`,
  },
};

// Titles resolve against the panel's own roster first, then the health
// catalogue — a failed lens is absent from the former but present in the
// latter, and a lens the trunk has since renamed is still readable as its key.
let panelRoster = [];
function lensTitleIn(key) {
  const inPanel = panelRoster.find((l) => l.key === key);
  return inPanel ? inPanel.title : lensTitle(key);
}

// Citations keep the page's numbered-reference treatment: the same marks as
// the prose, pointing at the same entries in "Constraints cited".
function citeMarks(ids, numberOf) {
  return (ids || [])
    .map((id) =>
      numberOf.has(id)
        ? `<a class="mark" href="#cite-${esc(id)}" title="${esc(id)}">${numberOf.get(id)}</a>`
        : `<span class="mono">${esc(id)}</span>`
    )
    .join("");
}

function renderPanel(panel, numberOf) {
  const box = $("panel");
  if (!panel) {
    box.hidden = true;
    return;
  }
  panelRoster = panel.lenses || [];
  const consensus = panel.consensus || [];
  const branches = panel.branches || [];
  const failed = panel.failed_lenses || [];

  $("panel-sub").innerHTML =
    `<strong>${panelRoster.length} lenses</strong> answered this question over the ` +
    `same corpus, separately, without seeing each other. Where they agree the ` +
    `corpus is doing the constraining; where they split is the finding.`;

  $("panel-spine").innerHTML = consensus.length
    ? consensus.map(spinePointHTML).join("")
    : `<li class="spine__point" data-attribution="synthesis_only">
         <p class="spine__text">The synthesist recorded no shared ground.</p>
         <p class="spine__who">Nothing here was conceded by every lens.</p>
       </li>`;

  $("panel-faith").textContent = faithfulnessLine(panel.faithfulness || {}, branches.length);

  $("panel-branches").innerHTML = branches.length
    ? branches.map((b, i) => branchHTML(b, i, numberOf)).join("")
    : `<p class="panel__note">The lenses did not diverge — the synthesist named no branch point.</p>`;

  $("panel-runs").innerHTML = Object.entries(panel.per_lens || {})
    .map(([key, entry]) => lensRunHTML(key, entry, numberOf))
    .join("");

  $("panel-failed").hidden = !failed.length;
  if (failed.length) {
    $("panel-failed-list").innerHTML = failed
      .map(
        (f) =>
          `<li><span class="lens-failed__lens">${esc(lensTitleIn(f.lens))}</span>` +
          `${esc(f.error || "no reason recorded")}` +
          (f.trace_id
            ? `<span class="lens-failed__trace"> · trace ${esc(f.trace_id)}</span>`
            : "") +
          `</li>`
      )
      .join("");
  }

  const cost = panel.cost || {};
  $("panel-cost").textContent =
    `${plural(cost.lens_runs ?? panelRoster.length, "lens run")} over ` +
    `${plural(cost.lens_turns ?? 0, "turn")}, plus ` +
    `${plural(cost.synthesis_calls ?? 1, "synthesis pass", "synthesis passes")} — ` +
    `${plural(cost.model_calls ?? 0, "model call")} in total. ` +
    `Cap: panel.max_lenses = ${cost.max_lenses ?? maxLenses()}.`;

  box.hidden = false;
}

function spinePointHTML(point) {
  const who = {
    supported: `conceded by ${lensKeys(point.support)}`,
    single_lens: `only ${lensKeys(point.support)} said this — a position, not a concession`,
    synthesis_only:
      "the synthesist speaking: no lens run says this" +
      (point.claimed_lenses?.length
        ? `, though it was attributed to ${lensKeys(point.claimed_lenses)}`
        : ""),
  }[point.attribution] || esc(point.attribution || "unlabelled");

  return `<li class="spine__point" data-attribution="${esc(point.attribution || "")}">
      <p class="spine__text">${esc(point.point)}</p>
      <p class="spine__who">${who}</p>
    </li>`;
}

function branchHTML(branch, index, numberOf) {
  const positions = branch.positions || [];
  return `<article class="branch">
      <p class="branch__q">
        <span class="branch__n mono">${index + 1}</span>
        <span class="branch__text">${esc(branch.question_point || "(unstated)")}</span>
      </p>
      ${
        branch.is_divergence
          ? ""
          : `<p class="branch__aside">Only one lens spoke here, so this is a position rather than a fork.</p>`
      }
      <div class="positions">${positions.map((p) => positionHTML(p, numberOf)).join("")}</div>
      ${discriminatorHTML(branch)}
    </article>`;
}

function positionHTML(position, numberOf) {
  const verdict = position.attribution || "unattributable";
  const shape = ATTRIBUTION[verdict] || ATTRIBUTION.unattributable;
  const marks = citeMarks(position.cited, numberOf);
  const rejected = position.cited_rejected || [];
  return `<div class="position" data-attribution="${esc(verdict)}">
      <p class="position__head">
        <span class="position__lens">${esc(lensTitleIn(position.lens))}</span>
        <span class="attribution" data-attribution="${esc(verdict)}">${esc(shape.badge)}</span>
      </p>
      <p class="position__claim">${esc(position.claim || "(no claim recorded)")}</p>
      ${position.quote ? `<p class="position__quote">${esc(position.quote)}</p>` : ""}
      <p class="position__why">${shape.why(position)}</p>
      ${marks ? `<p class="position__cites">${marks}</p>` : ""}
      ${
        rejected.length
          ? `<p class="position__rejected">Dropped: ${esc(rejected.join(", "))} — not in that run's own citations.</p>`
          : ""
      }
    </div>`;
}

// The discriminator is the falsifiable heart of a branch. When the synthesist
// named none, that absence is the finding about the branch and is drawn as
// loudly as a present one.
function discriminatorHTML(branch) {
  if (branch.has_discriminator && branch.discriminator) {
    return `<div class="discriminator">
        <span class="discriminator__label">What would settle it</span>
        <p class="discriminator__text">${esc(branch.discriminator)}</p>
      </div>`;
  }
  return `<div class="discriminator is-missing">
      <span class="discriminator__label">Nothing to settle it</span>
      <p class="discriminator__text">${
        branch.discriminator
          ? `The synthesist offered “${esc(branch.discriminator)}”, which names no observable — no quantity, no threshold, no date.`
          : "The synthesist named no observable that would decide this fork, so it cannot be checked against the world."
      }</p>
    </div>`;
}

function lensRunHTML(key, entry, numberOf) {
  const cited = entry.cited_card_ids || [];
  const marks = citeMarks(cited, numberOf);
  return `<details class="lens-run">
      <summary>
        <span class="lens-run__name">${esc(entry.title || key)}</span>
        <span class="lens-run__meta mono">${plural(cited.length, "card")} · ${plural(entry.tool_calls ?? 0, "tool call")} · ${plural(entry.turn_count ?? 0, "turn")}</span>
      </summary>
      <div class="lens-run__body">
        <p class="lens-run__prior">${esc(entry.prior || "")} <span class="mono">${esc(entry.lineage || "")}</span></p>
        <div class="lens-run__prose voice">${renderProse(entry.text || "", numberOf)}</div>
        <p class="lens-run__foot">
          ${marks ? `<span class="mono">Cited</span>${marks}` : `<span class="mono">Cited nothing</span>`}
          ${entry.atlas_view ? `<a class="lens-run__atlas" href="${esc(entry.atlas_view)}">This run on the Atlas</a>` : ""}
        </p>
      </div>
    </details>`;
}

function faithfulnessLine(f, branchCount) {
  const parts = [
    [f.quoted, "quoted"],
    [f.paraphrase, "paraphrased"],
    [f.misattributed, "misattributed"],
    [f.unattributable, "unattributable"],
    [f.unknown_lens, "naming a lens that did not run"],
  ]
    .filter(([n]) => n)
    .map(([n, label]) => `${n} ${label}`);
  const positions = f.positions ?? 0;
  const withDisc = f.branches_with_discriminator ?? 0;
  return (
    `${positions} positions checked against the runs` +
    (parts.length ? `: ${parts.join(", ")}` : "") +
    ` · discriminators on ${withDisc} of ${branchCount} forks`
  );
}

// The §15.2 trigger set, shown as what it is: the conditions the pronouncement
// hangs on, marked for which the corpus can vouch (○) and which it records as
// already holding (●). An unvouched signal (?) is shown, never dropped.
function renderVault(sidecar) {
  const box = $("vault");
  if (!box) return;
  const triggers = sidecar.trigger_conditions || [];
  if (!triggers.length) {
    box.hidden = true;
    return;
  }
  const pub = sidecar.publication || {};
  const armed = triggers.filter((t) => t.currently_armed).length;
  $("vault-sub").textContent = pub.published
    ? `${armed} of ${triggers.length} conditions already hold — at or above the ` +
      `${pub.publish_threshold} threshold, so this is published rather than vaulted.`
    : `${armed} of ${triggers.length} conditions already hold, below the ` +
      `${pub.publish_threshold} threshold. This is a watchlist, not a prediction: ` +
      `what to watch for, and what to expect once enough of it holds.`;
  $("vault-list").innerHTML = triggers
    .map((t) => {
      const mark = t.currently_armed ? "●" : t.vouched ? "○" : "?";
      const why = t.currently_armed
        ? `armed — ${t.armed_by || "corpus-backed"}`
        : t.vouched
          ? `vouched by ${t.vouched_by}`
          : "names nothing the corpus knows";
      return (
        `<li><span class="mono">${mark} ${esc(t.signal)}</span>` +
        `<span class="claimed__why">${esc(why)}</span></li>`
      );
    })
    .join("");
  box.hidden = false;
}

function renderClaimed(unverified) {
  const box = $("claimed");
  if (!unverified.length) {
    box.hidden = true;
    return;
  }
  $("claimed-list").innerHTML = unverified
    .map(
      (c) =>
        `<li><span class="mono">${esc(c.raw || c.tool)}</span><span class="claimed__why">${esc(c.reason || "unverifiable")}</span></li>`
    )
    .join("");
  box.hidden = false;
}

function renderWorkings(result, sidecar) {
  const calls = result.trace || [];
  const rows = calls.length
    ? calls
        .map((c) => {
          const args = Object.entries(c.arguments || {})
            .map(([k, v]) => `${k}=${trim(String(v), 40)}`)
            .join(" ");
          const bad = c.response && c.response.error ? " is-bad" : "";
          return `<li class="step${bad}"><span class="step__turn mono">${c.turn}</span><span class="step__tool mono">${esc(c.name)}</span><span class="step__args mono">${esc(args)}</span></li>`;
        })
        .join("")
    : `<li class="step"><span class="step__tool">No tool calls — the head answered from the context it was given.</span></li>`;

  const provenance = Object.entries(result.context_provenance || {})
    .map(([k, v]) => `<li><span class="mono">${esc(k)}</span> ← <span class="mono">${esc(v)}</span></li>`)
    .join("");

  const pack = (sidecar.constraints || []).length;
  const packLine = pack
    ? `<p class="workings__label">Constraint pack</p><p class="mono workings__ids">${pack} cards gathered before composing; ${(result.cited_card_ids || []).length} reached the prose.</p>`
    : "";

  $("workings-body").innerHTML =
    `<ol class="steps">${rows}</ol>` +
    packLine +
    (provenance ? `<p class="workings__label">Context came from</p><ul class="prov">${provenance}</ul>` : "") +
    `<p class="workings__label">Run</p><p class="mono workings__ids">${esc(result.trace_id || "")} · ${esc(result.model || "")} · corpus ${esc((result.corpus_manifest_hash || "").slice(0, 12))}</p>`;
}

// ── examples ────────────────────────────────────────────────────────────────
async function loadExamples() {
  const box = $("examples");
  const fallback = [
    { head: "query", label: "What made Amsterdam the hinge of the seventeenth-century world economy?" },
    { head: "story", year: 1650, label: "A rope-maker's daughter carries a ledger across Amsterdam." },
    { head: "query", label: "Which machines are we inside without noticing?" },
    {
      head: "prophecy",
      pivot: 2026,
      label: "What does the loading contradiction under today's platforms hold?",
    },
  ];
  let items = fallback;
  try {
    const r = await fetch("./onboarding.json");
    if (r.ok) {
      const data = await r.json();
      const qs = (data.questions || []).slice(0, 6).map((q) => ({
        head: "query",
        label: q.label || q.query,
        query: q.query || q.label,
        category: q.category,
      }));
      if (qs.length) items = [...qs, fallback[1], fallback[3]];
    }
  } catch { /* the fallback list is the point */ }

  box.innerHTML = items
    .map(
      (q, i) =>
        `<button type="button" class="example" data-i="${i}">
           ${q.category ? `<span class="example__cat">${esc(q.category)}</span>` : `<span class="example__cat">${{ story: "Story", prophecy: "Prophecy" }[q.head] || "Ask"}</span>`}
           <span class="example__q">${esc(q.label)}</span>
         </button>`
    )
    .join("");

  box.querySelectorAll(".example").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = items[Number(btn.dataset.i)];
      setHead(q.head || "query");
      if (q.year) { state.year = q.year; $("year").value = q.year; syncSuccession(); }
      if (q.pivot) { state.pivot = q.pivot; $("pivot").value = q.pivot; syncRegisters(); }
      $("question").value = q.query || q.label;
      $("question").focus();
    });
  });
}

// ── recent (local only) ─────────────────────────────────────────────────────
function remember(question, result) {
  const entry = {
    at: Date.now(),
    question,
    head: result.head,
    narrator: result.sidecar?.narrator?.key || null,
    lenses: (result.sidecar?.panel?.lenses || []).map((l) => l.key),
    atlas_view: result.sidecar?.atlas_view || null,
    cited: (result.cited_card_ids || []).length,
  };
  const all = [entry, ...readRecent().filter((e) => e.question !== question)].slice(0, 8);
  try { localStorage.setItem(RECENT_KEY, JSON.stringify(all)); } catch { /* private mode */ }
  renderRecent();
}

function readRecent() {
  try { return JSON.parse(localStorage.getItem(RECENT_KEY) || "[]"); } catch { return []; }
}

function renderRecent() {
  const list = $("recent");
  const all = readRecent();
  if (!all.length) {
    list.innerHTML = `<li class="inq-muted">None yet.</li>`;
    return;
  }
  list.innerHTML = all
    .map(
      (e) => `<li class="recent__item">
        <button type="button" class="recent__q" data-q="${esc(e.question)}" data-head="${esc(e.head)}" data-lenses="${esc((e.lenses || []).join(","))}">${esc(trim(e.question, 78))}</button>
        <span class="recent__meta mono">${esc(e.lenses?.length ? `panel of ${e.lenses.length}` : e.narrator || e.head)} · ${e.cited} cited</span>
        ${e.atlas_view ? `<a class="recent__atlas" href="${esc(e.atlas_view)}">Atlas</a>` : ""}
      </li>`
    )
    .join("");
  list.querySelectorAll(".recent__q").forEach((b) =>
    b.addEventListener("click", () => {
      // Re-asking a panelled question puts the same panel back, so "again"
      // means the same instrument rather than a cheaper one.
      state.lenses = (b.dataset.lenses || "").split(",").filter(Boolean);
      setHead(b.dataset.head || "query");
      $("question").value = b.dataset.q;
      $("question").focus();
    })
  );
}

// ── helpers ─────────────────────────────────────────────────────────────────
function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
  );
}
const trim = (s, n) => (s.length > n ? `${s.slice(0, n - 1)}…` : s);
const plural = (n, noun, many) => `${n} ${n === 1 ? noun : many || `${noun}s`}`;
const fmt = (n) => Number(n || 0).toLocaleString("en-US");
const slug = (id) => String(id).split(":").slice(1).join("-");
const prettyId = (id) =>
  slug(id).replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

// Everything above is defined; now the page may start.
init();
