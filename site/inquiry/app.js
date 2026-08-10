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
  inFlight: null,
};

const RECENT_KEY = "pr.inquiry.recent.v2";

// ── boot ────────────────────────────────────────────────────────────────────
init();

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
      `<button type="button" class="linkish" id="unpin-register">Let the year choose</button>`
    : `<strong>${esc(active.title)}</strong> — the register ${state.pivot} would use. ${esc(active.gloss)}`;
  const unpin = $("unpin-register");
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

  showPending(true);
  $("error").hidden = true;
  $("answer").hidden = true;
  $("send").disabled = true;

  const started = Date.now();
  const ticker = setInterval(() => {
    $("pending-elapsed").textContent = `${Math.round((Date.now() - started) / 1000)}s`;
  }, 1000);

  try {
    state.inFlight = fetch(`${API_BASE}/api/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const r = await state.inFlight;
    const payload = await r.json().catch(() => null);
    if (!r.ok) {
      const msg = payload?.error?.message || `${r.status} ${r.statusText}`;
      throw new Error(msg);
    }
    renderAnswer(payload, question, Math.round((Date.now() - started) / 1000));
    remember(question, payload);
  } catch (err) {
    showFailure(err);
  } finally {
    clearInterval(ticker);
    state.inFlight = null;
    showPending(false);
    $("send").disabled = false;
  }
}

function showPending(on) {
  $("pending").hidden = !on;
  $("pending-text").textContent =
    {
      story: "Gathering the constraint pack, then composing…",
      prophecy: "Walking the path, reading the brief, then composing…",
    }[state.head] || "Reading the corpus…";
  if (on) $("pending-elapsed").textContent = "0s";
}

function showFailure(err) {
  const box = $("error");
  box.hidden = false;
  box.innerHTML =
    `<p class="failure__what">The trunk did not answer.</p>` +
    `<p class="failure__why mono">${esc(String(err.message || err))}</p>` +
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
        <button type="button" class="recent__q" data-q="${esc(e.question)}" data-head="${esc(e.head)}">${esc(trim(e.question, 78))}</button>
        <span class="recent__meta mono">${esc(e.narrator || e.head)} · ${e.cited} cited</span>
        ${e.atlas_view ? `<a class="recent__atlas" href="${esc(e.atlas_view)}">Atlas</a>` : ""}
      </li>`
    )
    .join("");
  list.querySelectorAll(".recent__q").forEach((b) =>
    b.addEventListener("click", () => {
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
const fmt = (n) => Number(n || 0).toLocaleString("en-US");
const slug = (id) => String(id).split(":").slice(1).join("-");
const prettyId = (id) =>
  slug(id).replace(/-/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
