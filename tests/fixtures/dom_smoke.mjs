/**
 * Headless smoke test for site/inquiry/app.js.
 *
 * There is no browser in this environment, so this drives the page's real
 * module against a minimal DOM stub and the recorded live responses in
 * tests/fixtures/. It catches the class of bug that matters most here — a
 * getElementById that names an element the markup does not have, and a render
 * path that throws on a real HeadResult.
 *
 *   node tests/fixtures/dom_smoke.mjs
 *
 * app.js has no imports or exports and its only top-level effect is init(),
 * so a scenario is one `new Function(source)()` against a fresh stub. Three of
 * them run here: a trunk that offers WS6 lenses, one that does not, and one
 * where the selected head refuses panels. The last two exist because the page
 * must degrade to exactly its pre-WS6 self, not to a half-drawn control.
 *
 * Exits non-zero with a diagnosis on failure.
 */

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..", "..");

const html = readFileSync(join(root, "site/inquiry/index.html"), "utf8");
const source = readFileSync(join(root, "site/inquiry/app.js"), "utf8");
const load = (name) => JSON.parse(readFileSync(join(here, name), "utf8"));

const story = load("live_ask_story_wanderer_amsterdam_1650.json");
const query = load("live_ask_query_amsterdam_1650.json");
// Derived from the first live panel run; see the commit that added it.
const panelResult = load("live_ask_panel_platform_economy.json");
const PANEL = panelResult.sidecar.panel;

// --- the ids and classes the markup actually provides ----------------------
const idsInMarkup = new Set([...html.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]));

// --- scoring ---------------------------------------------------------------
let passed = 0;
const fail = (msg) => {
  console.error(`FAIL: ${msg}`);
  process.exitCode = 1;
};
const ok = (msg) => {
  passed += 1;
  console.log(`  ok  ${msg}`);
};
const check = (cond, good, bad) => (cond ? ok(good) : fail(bad));

// --- a DOM small enough to read, large enough to run the page --------------
// Rebuilt per scenario so listeners, ids and created elements never leak from
// one run of app.js into the next.
function newDom() {
  const listeners = new Map();
  const missing = new Set();
  const created = [];
  const byId = new Map();
  const loose = new Map();

  function makeEl(tag = "div", id = "") {
    const el = {
      tagName: tag.toUpperCase(),
      id,
      dataset: {},
      style: {},
      attrs: {},
      children: [],
      hidden: false,
      disabled: false,
      value: "",
      textContent: "",
      _html: "",
      get innerHTML() { return this._html; },
      set innerHTML(v) { this._html = String(v); },
      classList: {
        _s: new Set(),
        add(c) { this._s.add(c); },
        remove(c) { this._s.delete(c); },
        toggle(c, on) { on ? this._s.add(c) : this._s.delete(c); },
        contains(c) { return this._s.has(c); },
      },
      setAttribute(k, v) { this.attrs[k] = String(v); },
      getAttribute(k) { return this.attrs[k] ?? null; },
      appendChild(c) { this.children.push(c); return c; },
      addEventListener(ev, fn) {
        if (!listeners.has(this)) listeners.set(this, {});
        (listeners.get(this)[ev] ||= []).push(fn);
      },
      focus() {},
      scrollIntoView() {},
      querySelector() { return null; },
      querySelectorAll() { return []; },
    };
    return el;
  }

  function getEl(id) {
    if (!idsInMarkup.has(id)) missing.add(id);
    if (!byId.has(id)) byId.set(id, makeEl("div", id));
    return byId.get(id);
  }

  // Stable collections: querySelectorAll must return the SAME elements each
  // call, or listeners bound on the first call are lost.
  const heads = ["query", "story", "prophecy"].map((h) => {
    const el = makeEl("button");
    el.dataset.head = h;
    return el;
  });

  // Enough of a selector engine for the two forms app.js uses: a class, and
  // an attribute-presence test on a data- attribute.
  const matches = (sel) => {
    if (sel.startsWith("[data-")) {
      const key = sel
        .slice(6, -1)
        .replace(/-([a-z])/g, (_, c) => c.toUpperCase());
      return (el) => el.dataset[key] !== undefined;
    }
    if (sel.startsWith(".")) {
      const want = sel.slice(1);
      return (el) =>
        String(el.className || "").split(/\s+/).includes(want) ||
        el.classList.contains(want);
    }
    return () => false;
  };

  const document = {
    getElementById: getEl,
    createElement: (t) => {
      const el = makeEl(t);
      created.push(el);
      return el;
    },
    querySelector: (sel) => {
      if (!loose.has(sel)) loose.set(sel, makeEl("div"));
      return loose.get(sel);
    },
    querySelectorAll: (sel) => {
      if (sel === ".head") return heads;
      return created.filter(matches(sel));
    },
  };

  const fire = (el, ev) =>
    (listeners.get(el)?.[ev] || []).forEach((fn) => fn({ preventDefault() {} }));

  return { document, getEl, heads, created, listeners, missing, fire };
}

globalThis.location = {
  hostname: "127.0.0.1",
  port: "8643",
  origin: "http://127.0.0.1:8643",
  search: "",
};
globalThis.localStorage = {
  _m: new Map(),
  getItem(k) { return this._m.get(k) ?? null; },
  setItem(k, v) { this._m.set(k, v); },
};

// --- what a WS6-capable /api/health says -----------------------------------
// Shape and values are the trunk's: panel_lens_catalogue() for the roster,
// HEADS[*].accepts for the capability flag, panel.max_lenses from parameters.
const LENS_ROSTER = [
  { key: "material", title: "The material lens", prior: "Energy and matter decide.", lineage: "Smil; DeLanda" },
  { key: "institutional", title: "The institutional lens", prior: "Rules and succession decide.", lineage: "North; Ostrom; Scott" },
  { key: "insurgent", title: "The insurgent lens", prior: "The heretic machines decide.", lineage: "Rao" },
  { key: "cyclical", title: "The cyclical lens", prior: "Secular cycles decide.", lineage: "Turchin; Tainter" },
  { key: "positional", title: "The positional lens", prior: "Position in the world-system decides.", lineage: "Wallerstein; Braudel" },
  { key: "mediational", title: "The mediational lens", prior: "Obligatory passage points decide.", lineage: "Latour" },
];

const healthBase = () => ({
  ok: true,
  cards: 338,
  nodes: 11781,
  edges: 28889,
  model: "@cf/google/gemma-4-26b-a4b-it",
  corpus_manifest_hash: "76ba876ce33534da",
  heads: {
    query: { accepts: ["pivot_year", "panel"], registers: [] },
    story: { accepts: ["register", "pivot_year", "hearer", "panel"], registers: [] },
    prophecy: { accepts: ["register", "pivot_year", "hearer", "panel"], registers: [] },
  },
  lenses: LENS_ROSTER,
  panel: { max_lenses: 4, min_lenses: 2, aliases: { braudelian: "positional" } },
});

// --- failure replies -------------------------------------------------------
// A `replyFor` that returns one of these answers with an HTTP failure instead
// of a HeadResult, which is how the retry and the correlation-id display get
// exercised. `throws` models the case with no Response at all — a dropped
// connection, or a 524 the browser never turns into a readable status.
const httpReply = (status, payload, headers = {}) => ({
  __http: true, status, payload, headers,
});
const networkFailure = (message) => ({ __http: true, throws: message });

// --- one scenario ----------------------------------------------------------
// `replyFor(body, attempt)` may claim an /api/ask request and answer it with
// its own fixture or an httpReply; anything it declines falls through to the
// recorded ones. `attempt` counts /api/ask calls within the scenario, so a
// reply can differ between the first try and the retry.
function scenario(health, replyFor = () => undefined) {
  const dom = newDom();
  globalThis.document = dom.document;
  const sent = [];
  const headersSent = [];
  let attempts = 0;
  globalThis.fetch = async (url) => {
    const u = String(url);
    if (u.endsWith("/api/health")) {
      if (!health) throw new Error("health down");
      return { ok: true, json: async () => health };
    }
    if (u.endsWith("onboarding.json")) return { ok: false };
    throw new Error(`unexpected fetch: ${u}`);
  };
  // /api/ask needs the request in hand to choose a fixture, so it is layered
  // on after the health call is wired.
  const fetchHealth = globalThis.fetch;
  globalThis.fetch = async (url, opts) => {
    const u = String(url);
    if (!u.endsWith("/api/ask")) return fetchHealth(url, opts);
    const body = JSON.parse(opts.body);
    sent.push(body);
    headersSent.push(opts.headers || {});
    attempts += 1;
    const chosen = replyFor(body, attempts);
    if (chosen && chosen.__http) {
      if (chosen.throws) throw new Error(chosen.throws);
      const lower = Object.fromEntries(
        Object.entries(chosen.headers).map(([k, v]) => [k.toLowerCase(), v])
      );
      return {
        ok: chosen.status >= 200 && chosen.status < 300,
        status: chosen.status,
        statusText: "",
        headers: { get: (k) => lower[String(k).toLowerCase()] ?? null },
        json: async () => chosen.payload,
      };
    }
    const reply =
      chosen || (body.panel ? panelResult : body.head === "story" ? story : query);
    return { ok: true, status: 200, headers: { get: () => null }, json: async () => reply };
  };

  try {
    new Function(source)();
  } catch (err) {
    fail(`app.js threw on load: ${err.stack}`);
    process.exit(1);
  }
  return {
    ...dom,
    sent,
    headersSent,
    attempts: () => attempts,
    last: () => sent[sent.length - 1],
    lastHeaders: () => headersSent[headersSent.length - 1],
  };
}

const settle = () => new Promise((r) => setTimeout(r, 20));

// ===========================================================================
// Scenario 1 — a trunk that offers lenses
// ===========================================================================
console.log("\n── scenario: a trunk with the WS6 lens roster ──");
const s1 = scenario(healthBase());
ok("app.js loads and init() runs");
await settle();

check(
  s1.missing.size === 0,
  "every getElementById target exists in index.html",
  `app.js asks for ids the markup does not define: ${[...s1.missing].join(", ")}`
);
check(
  /8787/.test(source),
  "dev fallback endpoint is the trunk server",
  "no dev fallback to the trunk port found"
);

const $1 = s1.getEl;
const chips = () => s1.document.querySelectorAll("[data-lens]");
const chipOn = (el) => el.classList.contains("is-on");
const chipsOn = () => chips().filter(chipOn);
const clickChip = (i) => s1.fire(chips()[i], "click");

// --- the chip row is built from the registry, not from a copy of it --------
check(
  $1("lenses").hidden === false,
  "lens row appears once /api/health reports a roster",
  "lens row stayed hidden under a head that accepts a panel"
);
check(
  chips().length === LENS_ROSTER.length,
  `${chips().length} chips built, one per registered lens`,
  `expected ${LENS_ROSTER.length} chips, got ${chips().length}`
);
check(
  chips()[0].innerHTML.includes("The material lens") &&
    chips()[0].innerHTML.includes("Energy and matter decide."),
  "a chip carries its lens title and its prior",
  "a chip is missing the registry's title or prior"
);
check(
  chips()[0].getAttribute("aria-pressed") === "false",
  "chips start unpressed",
  `chip aria-pressed is ${chips()[0].getAttribute("aria-pressed")}`
);
check(
  $1("lens-count").textContent === "0 / 4",
  "the count reads 0 / 4 from panel.max_lenses",
  `count reads "${$1("lens-count").textContent}"`
);

// --- floor: one lens is not a panel ----------------------------------------
clickChip(0);
check(
  chipsOn().length === 1 && chips()[0].getAttribute("aria-pressed") === "true",
  "clicking a chip selects it",
  "clicking a chip did not select it"
);
check(
  /not a\s*\n?\s*panel|reading, not a/.test($1("lens-note").innerHTML),
  "one lens is named as a reading rather than a panel",
  `the note does not say a single lens is not a panel: ${$1("lens-note").innerHTML}`
);

$1("question").value = "What ends the platform economy?";
const submitFn = s1.listeners.get($1("ask-form"))?.submit?.[0];
if (!submitFn) fail("no submit handler bound to #ask-form");
await submitFn({ preventDefault() {} });
await settle();

check(
  s1.last() && !("panel" in s1.last()),
  "a single selected lens is not sent as a panel",
  `request carried panel=${JSON.stringify(s1.last()?.panel)} with one lens selected`
);
check(
  $1("panel").hidden === true,
  "a response with no sidecar.panel leaves the branch map hidden",
  "the branch map rendered for a response that has no panel"
);

// --- cap: the fifth selection is refused, not silently truncated -----------
[1, 2, 3, 4].forEach(clickChip);
check(
  chipsOn().length === 4,
  "the cap holds at 4 selected lenses",
  `${chipsOn().length} lenses selected past a cap of 4`
);
check(
  $1("lens-count").textContent === "4 / 4" &&
    $1("lens-count").classList.contains("is-cap"),
  "the count marks itself at the cap",
  `count reads "${$1("lens-count").textContent}" at the cap`
);
check(
  chips()[5].getAttribute("aria-disabled") === "true",
  "an unselected chip is disabled once the cap is reached",
  "chips past the cap are still offered as selectable"
);
check(
  /4 lenses/.test($1("lens-note").innerHTML) && /5 model calls/.test($1("lens-note").innerHTML),
  "the note prices the panel at N lenses + 1 synthesis",
  `the note does not price the panel: ${$1("lens-note").innerHTML}`
);

// --- a panel of three ------------------------------------------------------
clickChip(3); // deselect: material, institutional, insurgent remain
check(
  chipsOn().length === 3,
  "clicking a selected chip deselects it",
  "a selected chip did not toggle off"
);

await submitFn({ preventDefault() {} });
await settle();

const askedWith = s1.last();
check(
  Array.isArray(askedWith.panel) && askedWith.panel.length === 3,
  `request body carries panel: ${JSON.stringify(askedWith.panel)}`,
  `request body panel is ${JSON.stringify(askedWith?.panel)}`
);
check(
  askedWith.panel.join(",") === "material,institutional,insurgent",
  "the panel is sent in selection order, as lens keys",
  `panel keys are ${JSON.stringify(askedWith.panel)}`
);
check(
  askedWith.head === "query" && askedWith.question,
  "the rest of the request is unchanged by the panel",
  "the panel disturbed the head or the question"
);

// --- the branch map --------------------------------------------------------
check($1("panel").hidden === false, "the branch map renders", "the branch map stayed hidden");

const spine = $1("panel-spine").innerHTML;
check(
  (spine.match(/class="spine__point"/g) || []).length === PANEL.consensus.length,
  `consensus spine lists all ${PANEL.consensus.length} points`,
  "the spine dropped a consensus point"
);
check(
  /data-attribution="synthesis_only"/.test(spine) &&
    /synthesist speaking/.test(spine),
  "a synthesis_only point is marked as the synthesist speaking, not the lenses",
  "a synthesis_only consensus point is not visibly attributed to the synthesist"
);
check(
  /data-attribution="supported"/.test(spine) && /conceded by/.test(spine),
  "a supported point names the lenses that conceded it",
  "a supported consensus point does not name its lenses"
);

const branches = $1("panel-branches").innerHTML;
check(
  (branches.match(/class="branch"/g) || []).length === PANEL.branches.length,
  `${PANEL.branches.length} branch cards rendered`,
  "a branch was dropped"
);
check(
  branches.includes(PANEL.branches[0].question_point.slice(0, 40)),
  "each branch leads with its question_point",
  "a branch is missing its question_point"
);
for (const verdict of ["quoted", "paraphrase", "misattributed", "unattributable"]) {
  check(
    branches.includes(`class="attribution" data-attribution="${verdict}"`),
    `the ${verdict} attribution badge is shown`,
    `the ${verdict} attribution badge was hidden`
  );
}
check(
  /class="position__lens">The institutional lens/.test(branches),
  "a position names its lens by the registry's title",
  "a position does not name its lens"
);
check(
  /Dropped: machine:visa-mastercard-payment-rails/.test(branches),
  "a citation the lens run never made is shown as dropped",
  "a rejected citation was silently hidden"
);
check(
  /class="discriminator"[\s\S]*What would settle it/.test(branches) &&
    branches.includes(PANEL.branches[0].discriminator.slice(0, 40)),
  "the discriminator is set apart under its branch",
  "the discriminator is missing or not set apart"
);
check(
  /class="discriminator is-missing"/.test(branches) &&
    /Nothing to settle it/.test(branches),
  "a branch with no discriminator says so rather than looking complete",
  "a discriminator-less branch renders as though it had one"
);

const runs = $1("panel-runs").innerHTML;
check(
  (runs.match(/<details class="lens-run">/g) || []).length === 3,
  "each surviving lens gets its own disclosure",
  `expected 3 per-lens disclosures, got ${(runs.match(/<details class="lens-run">/g) || []).length}`
);
check(
  /class="lens-run__prose voice"><p>/.test(runs),
  "a lens's own answer renders as prose inside its disclosure",
  "a lens's answer did not render as paragraphs"
);
check(
  !/\[cite_machine:/.test(runs),
  "no raw [cite_machine:…] marker leaks out of a lens run",
  "a raw citation marker leaked into a lens run"
);
check(
  (runs.match(/class="mark"/g) || []).length > 0,
  `lens citations use the page's numbered reference marks (${(runs.match(/class="mark"/g) || []).length})`,
  "lens citations did not use the numbered reference treatment"
);
check(
  /class="lens-run__atlas" href="\/atlas\/\?/.test(runs),
  "each lens run links to its own Atlas view",
  "a lens run is missing its atlas_view link"
);
check(
  /1 turn</.test(runs) && !/1 turns/.test(runs),
  "counts in a run's summary agree with their nouns",
  "a run's summary reads '1 turns'"
);

check(
  $1("panel-failed").hidden === false &&
    /The material lens/.test($1("panel-failed-list").innerHTML) &&
    /produced no answer/.test($1("panel-failed-list").innerHTML),
  "a lens that produced no answer is shown as a failure, with its reason",
  "a failed lens rendered as a silent absence"
);
check(
  /4 model calls/.test($1("panel-cost").textContent) &&
    /max_lenses = 4/.test($1("panel-cost").textContent),
  `the cost line reads "${$1("panel-cost").textContent}"`,
  `the cost line does not state the model calls: ${$1("panel-cost").textContent}`
);
check(
  /5 positions checked/.test($1("panel-faith").textContent) &&
    /discriminators on 1 of 2 forks/.test($1("panel-faith").textContent),
  "the faithfulness line counts positions and discriminators",
  `faithfulness line reads "${$1("panel-faith").textContent}"`
);
check(
  /Panel of 3/.test($1("answer-stamp").innerHTML),
  "the answer stamp says a panel produced this",
  "the stamp does not mark the answer as a panel's"
);
check(
  $1("atlas-bar").href === panelResult.sidecar.atlas_view,
  "the panel's union atlas_view drives the View in Atlas bar",
  `atlas bar points at ${$1("atlas-bar").href}`
);
check(
  (($1("cited-list").innerHTML.match(/class="cite"/g) || []).length) ===
    panelResult.cited_card_ids.length,
  `all ${panelResult.cited_card_ids.length} union citations are listed`,
  "the union citation list is short"
);

// There is no browser here, so `PR_DUMP=1 node tests/fixtures/dom_smoke.mjs`
// prints the branch map's markup — the closest thing to looking at it.
if (process.env.PR_DUMP) {
  console.log("\n--- #panel markup ---");
  for (const id of ["panel-sub", "panel-spine", "panel-faith", "panel-branches", "panel-runs", "panel-failed-list", "panel-cost"]) {
    console.log(`\n[${id}]\n${$1(id).innerHTML || $1(id).textContent}`);
  }
  console.log("--- end ---\n");
}

// --- back to a single head: the page must be exactly its old self ----------
[0, 1, 2].forEach(clickChip);
check(
  chipsOn().length === 0 && $1("lens-count").textContent === "0 / 4",
  "the panel clears back to none",
  "clearing the panel left lenses selected"
);

s1.fire(s1.heads[1], "click"); // Story
check(
  $1("send").textContent === "Compose",
  "Story head selected; send button reads 'Compose'",
  "the Story head did not relabel the send button"
);
check(
  $1("succession").hidden === false,
  "narrator axis revealed under the Story head",
  "the narrator axis stayed hidden under the Story head"
);
check(
  $1("lenses").hidden === false,
  "the lens row stays available under Story, which also accepts a panel",
  "the lens row vanished under a head that accepts a panel"
);

$1("question").value = "Tell the story of a rope-maker's daughter.";
await submitFn({ preventDefault() {} });
await settle();

check(
  !("panel" in s1.last()),
  `request sent without a panel: ${JSON.stringify(s1.last())}`,
  "an empty selection was still sent as a panel"
);
check(
  $1("panel").hidden === true,
  "the branch map hides again for a non-panel answer",
  "the branch map survived into a non-panel answer"
);

const body = $1("answer-body").innerHTML;
check(body.includes("<p>"), "prose rendered into paragraphs", "answer body was not rendered as paragraphs");
check(
  /class="mark"/.test(body),
  `reference marks rendered (${(body.match(/class="mark"/g) || []).length})`,
  "citation markers were not turned into reference marks"
);
check(
  !/\[cite_machine:/.test(body),
  "no raw markers left in the prose",
  "a raw [cite_machine:…] marker leaked into the prose"
);
const citedCount = ($1("cited-list").innerHTML.match(/class="cite"/g) || []).length;
check(citedCount >= 3, `${citedCount} citations listed`, `expected 3+ citation entries, got ${citedCount}`);
check(
  $1("atlas-bar").href === story.sidecar.atlas_view,
  `atlas link points at ${$1("atlas-bar").href}`,
  `atlas link is ${$1("atlas-bar").href}, expected ${story.sidecar.atlas_view}`
);
check(
  $1("atlas-detail").textContent.includes("1650"),
  `atlas affordance reads "${$1("atlas-detail").textContent}"`,
  "atlas affordance does not name the year"
);
check($1("answer").hidden === false, "answer revealed", "answer stayed hidden");
check($1("pending").hidden === true, "pending indicator cleared", "pending indicator stayed visible");

// ===========================================================================
// Scenario 2 — a trunk with no lens roster (pre-WS6, or WS6 disabled)
// ===========================================================================
console.log("\n── scenario: /api/health without a lens roster ──");
const noLenses = healthBase();
delete noLenses.lenses;
delete noLenses.panel;
const s2 = scenario(noLenses);
await settle();

check(
  s2.getEl("lenses").hidden === true,
  "no roster on /api/health hides the lens row entirely",
  "the lens row was offered by a trunk that reports no lenses"
);
check(
  s2.document.querySelectorAll("[data-lens]").length === 0,
  "no chips are built without a roster",
  "chips were built from an absent roster"
);
s2.getEl("question").value = "What made Amsterdam the hinge?";
await s2.listeners.get(s2.getEl("ask-form")).submit[0]({ preventDefault() {} });
await settle();
check(
  s2.last() && !("panel" in s2.last()) && s2.getEl("panel").hidden === true,
  "the page asks and renders exactly as it did before WS6",
  "the pre-WS6 path was disturbed"
);

// ===========================================================================
// Scenario 3 — a head that does not accept a panel
// ===========================================================================
console.log("\n── scenario: a head whose `accepts` omits panel ──");
const pickyHead = healthBase();
pickyHead.heads.query.accepts = ["pivot_year"];
const s3 = scenario(pickyHead);
await settle();

check(
  s3.getEl("lenses").hidden === true,
  "the lens row hides under a head that does not accept a panel",
  "the lens row was offered for a head that refuses panels"
);
s3.fire(s3.heads[1], "click"); // Story, which still accepts one
check(
  s3.getEl("lenses").hidden === false,
  "switching to a head that accepts a panel brings the lens row back",
  "the lens row did not follow the head registry"
);

// ===========================================================================
// Scenario 4 — a panel whose lenses agreed on nothing and diverged nowhere
// ===========================================================================
console.log("\n── scenario: a panel that produced no spine and no forks ──");
const flat = structuredClone(panelResult);
flat.sidecar.panel.consensus = [];
flat.sidecar.panel.branches = [];
flat.sidecar.panel.failed_lenses = [];
flat.sidecar.panel.faithfulness = { positions: 0, branches_with_discriminator: 0 };

const s4 = scenario(healthBase(), (body) => (body.panel ? flat : undefined));
await settle();
const chips4 = s4.document.querySelectorAll("[data-lens]");
s4.fire(chips4[0], "click");
s4.fire(chips4[1], "click");
s4.getEl("question").value = "What ends the platform economy?";
await s4.listeners.get(s4.getEl("ask-form")).submit[0]({ preventDefault() {} });
await settle();

check(
  s4.getEl("panel").hidden === false &&
    /recorded no shared ground/.test(s4.getEl("panel-spine").innerHTML),
  "an empty consensus says the synthesist found no shared ground",
  "an empty consensus rendered as a blank spine"
);
check(
  /did not diverge/.test(s4.getEl("panel-branches").innerHTML),
  "no branches reads as 'the lenses did not diverge', not as a missing section",
  "an empty branch list rendered as nothing at all"
);
check(
  s4.getEl("panel-failed").hidden === true,
  "with no failed lens the failure section stays out of the way",
  "the failure section showed with nothing in it"
);

// ===========================================================================
// Scenario 5 — a correlation id on every ask
// ===========================================================================
// The 2026-08-10 incident was a 524 with nothing written down anywhere. The id
// minted here is what stitches the three hops together; if the page stops
// sending it, `docs/SERVING_LOGS.md` becomes fiction.
console.log("\n── scenario: the correlation id ──");
const s5 = scenario(healthBase());
await settle();
s5.getEl("question").value = "What made Amsterdam the hinge?";
const submit5 = s5.listeners.get(s5.getEl("ask-form")).submit[0];
await submit5({ preventDefault() {} });
await settle();

const hdr5 = s5.lastHeaders();
const idKey = Object.keys(hdr5).find((k) => k.toLowerCase() === "x-pr-request-id");
check(
  Boolean(idKey) && typeof hdr5[idKey] === "string" && hdr5[idKey].length > 8,
  `every ask carries x-pr-request-id (${hdr5[idKey]})`,
  `the request did not carry a correlation id: ${JSON.stringify(hdr5)}`
);
check(
  hdr5["Content-Type"] === "application/json",
  "the correlation header did not displace Content-Type",
  `Content-Type is ${hdr5["Content-Type"]}`
);
check(
  s5.getEl("error").hidden === true && s5.getEl("answer").hidden === false,
  "a successful ask still renders its answer and shows no failure",
  "the id plumbing disturbed the success path"
);

// ===========================================================================
// Scenario 6 — one retry on a 5xx, then the answer
// ===========================================================================
console.log("\n── scenario: a 5xx that clears on the retry ──");
let pendingDuringRetry = null;
let s6;
s6 = scenario(healthBase(), (body, attempt) => {
  if (attempt === 1) {
    return httpReply(
      502,
      { error: { code: "container_unreachable", message: "boot timed out", request_id: "rid-1" } },
      { "x-pr-request-id": "rid-1" }
    );
  }
  // Read the page mid-retry: this is the only moment the retry state exists.
  pendingDuringRetry = s6.getEl("pending-text").textContent;
  return undefined; // fall through to the recorded query fixture
});
await settle();
s6.getEl("question").value = "What made Amsterdam the hinge?";
await s6.listeners.get(s6.getEl("ask-form")).submit[0]({ preventDefault() {} });
await settle();

check(s6.attempts() === 2, "a 502 is retried exactly once", `${s6.attempts()} attempts made`);
check(
  /retrying once/i.test(String(pendingDuringRetry)),
  `the retry is visible while it happens: "${pendingDuringRetry}"`,
  `the retry was silent; pending read "${pendingDuringRetry}"`
);
check(
  s6.getEl("error").hidden === true && s6.getEl("answer").hidden === false,
  "the retry's answer renders and no failure is shown",
  "a recovered ask still showed a failure"
);
const ids6 = s6.headersSent.map((h) => h["x-pr-request-id"]);
check(
  ids6[1] === `${ids6[0]}-r2`,
  `the retry reuses the id with an -r2 suffix (${ids6[1]}), so one grep finds both`,
  `retry id ${ids6[1]} is unrelated to ${ids6[0]}`
);

// ===========================================================================
// Scenario 7 — a 4xx is the question's fault: no retry
// ===========================================================================
console.log("\n── scenario: a 4xx is not retried ──");
const s7 = scenario(healthBase(), () =>
  httpReply(400, { error: { code: "bad_request", message: "unknown register 'seldon'", request_id: "rid-7" } })
);
await settle();
s7.getEl("question").value = "q";
await s7.listeners.get(s7.getEl("ask-form")).submit[0]({ preventDefault() {} });
await settle();

check(s7.attempts() === 1, "a 400 is asked once, not twice", `${s7.attempts()} attempts on a 400`);
check(
  /unknown register/.test(s7.getEl("error").innerHTML),
  "the trunk's own message is what the reader sees",
  "the 400's message was swallowed"
);
check(
  !/twice/.test(s7.getEl("error").innerHTML),
  "a failure that was not retried does not claim it was",
  "the failure claimed a retry that never happened"
);

// ===========================================================================
// Scenario 8 — both attempts fail: the id is on screen to quote
// ===========================================================================
console.log("\n── scenario: two failures, and the id to quote ──");
const s8 = scenario(healthBase(), () => networkFailure("Failed to fetch"));
await settle();
s8.getEl("question").value = "Tell me a long story.";
await s8.listeners.get(s8.getEl("ask-form")).submit[0]({ preventDefault() {} });
await settle();

const box8 = s8.getEl("error").innerHTML;
const sentId8 = s8.headersSent[0]["x-pr-request-id"];
check(s8.attempts() === 2, "a dropped connection is retried once", `${s8.attempts()} attempts`);
check(s8.getEl("error").hidden === false, "the failure box is shown", "the failure was silent");
check(/twice/.test(box8), "a failure after the retry says so", `the message reads: ${box8}`);
check(
  /Quote this id/i.test(box8) && box8.includes(sentId8),
  `the failure names the id that was sent (${sentId8})`,
  `the failure box does not carry the correlation id: ${box8}`
);
check(
  s8.getEl("send").disabled === false && s8.getEl("pending").hidden === true,
  "the page is usable again after a double failure",
  "a double failure left the form locked or the spinner up"
);

// ===========================================================================
console.log(
  process.exitCode
    ? `\nDOM smoke: ${passed} checks passed, and at least one failed`
    : `\nDOM smoke: all ${passed} checks passed`
);
