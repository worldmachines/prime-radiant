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
 * Exits non-zero with a diagnosis on failure.
 */

import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..", "..");

const html = readFileSync(join(root, "site/inquiry/index.html"), "utf8");
const source = readFileSync(join(root, "site/inquiry/app.js"), "utf8");
const story = JSON.parse(
  readFileSync(join(here, "live_ask_story_wanderer_amsterdam_1650.json"), "utf8"),
);
const query = JSON.parse(
  readFileSync(join(here, "live_ask_query_amsterdam_1650.json"), "utf8"),
);

// --- the ids and classes the markup actually provides ----------------------
const idsInMarkup = new Set([...html.matchAll(/\bid="([^"]+)"/g)].map((m) => m[1]));

// --- a DOM small enough to read, large enough to run the page --------------
const listeners = new Map(); // element -> {event: [fn]}
const missing = new Set();

function makeEl(tag = "div", id = "") {
  const el = {
    tagName: tag.toUpperCase(),
    id,
    dataset: {},
    style: {},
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
    setAttribute() {},
    getAttribute() { return null; },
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

const byId = new Map();
function getEl(id) {
  if (!idsInMarkup.has(id)) missing.add(id);
  if (!byId.has(id)) byId.set(id, makeEl("div", id));
  return byId.get(id);
}

// Stable collections: querySelectorAll must return the SAME elements each
// call, or listeners bound on the first call are lost.
const bands = [];
const heads = ["query", "story"].map((h) => {
  const el = makeEl("button");
  el.dataset.head = h;
  return el;
});
const loose = new Map();
const lookup = (sel) => {
  if (!loose.has(sel)) loose.set(sel, makeEl("div"));
  return loose.get(sel);
};

globalThis.document = {
  getElementById: getEl,
  createElement: (t) => {
    const el = makeEl(t);
    if (t === "button") bands.push(el);
    return el;
  },
  querySelector: lookup,
  querySelectorAll: (sel) => {
    if (sel === ".head") return heads;
    if (sel === ".band") return bands;
    return [];
  },
};

const click = (el) => (listeners.get(el)?.click || []).forEach((fn) => fn({ preventDefault() {} }));
globalThis.location = { hostname: "127.0.0.1", port: "8643", origin: "http://127.0.0.1:8643", search: "" };
globalThis.localStorage = {
  _m: new Map(),
  getItem(k) { return this._m.get(k) ?? null; },
  setItem(k, v) { this._m.set(k, v); },
};

let lastAsk = null;
globalThis.fetch = async (url, opts) => {
  const u = String(url);
  if (u.endsWith("/api/health")) {
    return { ok: true, json: async () => ({ cards: 338, nodes: 11781, edges: 28889, model: "@cf/google/gemma-4-26b-a4b-it", corpus_manifest_hash: "76ba876ce33534da" }) };
  }
  if (u.endsWith("/api/ask")) {
    lastAsk = JSON.parse(opts.body);
    return { ok: true, json: async () => (lastAsk.head === "story" ? story : query) };
  }
  if (u.endsWith("onboarding.json")) return { ok: false };
  throw new Error(`unexpected fetch: ${u}`);
};

// --- run the page ----------------------------------------------------------
const fail = (msg) => { console.error(`FAIL: ${msg}`); process.exitCode = 1; };
const ok = (msg) => console.log(`  ok  ${msg}`);

try {
  // app.js is a module with no imports/exports, so a function wrapper is a
  // faithful enough scope for it.
  new Function(source)();
} catch (err) {
  fail(`app.js threw on load: ${err.stack}`);
  process.exit(1);
}
ok("app.js loads and init() runs");

await new Promise((r) => setTimeout(r, 20)); // let checkHealth settle

if (missing.size) {
  fail(`app.js asks for ids the markup does not define: ${[...missing].join(", ")}`);
} else {
  ok("every getElementById target exists in index.html");
}

// endpoint selection: served from :8643, so the trunk's own port is the base
const base = source.match(/8787/) ? "http://127.0.0.1:8787" : null;
if (!base) fail("no dev fallback to the trunk port found");
else ok("dev fallback endpoint is the trunk server");

// --- drive a story submit --------------------------------------------------
const form = getEl("ask-form");
const submitFn = listeners.get(form)?.submit?.[0];
if (!submitFn) {
  fail("no submit handler bound to #ask-form");
} else {
  // Switch to the Story head the way a reader would, then send.
  click(heads[1]);
  if (getEl("send").textContent !== "Compose") fail("the Story head did not relabel the send button");
  else ok("Story head selected; send button reads 'Compose'");
  if (getEl("succession").hidden !== false) fail("the narrator axis stayed hidden under the Story head");
  else ok("narrator axis revealed under the Story head");

  getEl("question").value = "Tell the story of a rope-maker's daughter.";
  // No narrator pinned, so the year (1650) chooses one.
  await submitFn({ preventDefault() {} });
  await new Promise((r) => setTimeout(r, 20));

  if (!lastAsk) fail("no /api/ask request was made");
  else ok(`request sent: ${JSON.stringify(lastAsk)}`);

  const body = getEl("answer-body").innerHTML;
  if (!body.includes("<p>")) fail("answer body was not rendered as paragraphs");
  else ok("prose rendered into paragraphs");

  if (!/class="mark"/.test(body)) fail("citation markers were not turned into reference marks");
  else ok(`reference marks rendered (${(body.match(/class="mark"/g) || []).length})`);

  if (/\[cite_machine:/.test(body)) fail("a raw [cite_machine:…] marker leaked into the prose");
  else ok("no raw markers left in the prose");

  const cited = getEl("cited-list").innerHTML;
  const n = (cited.match(/class="cite"/g) || []).length;
  if (n < 3) fail(`expected 3+ citation entries, got ${n}`);
  else ok(`${n} citations listed`);

  const bar = getEl("atlas-bar");
  if (bar.href !== story.sidecar.atlas_view) fail(`atlas link is ${bar.href}, expected ${story.sidecar.atlas_view}`);
  else ok(`atlas link points at ${bar.href}`);

  if (!getEl("atlas-detail").textContent.includes("1650")) fail("atlas affordance does not name the year");
  else ok(`atlas affordance reads "${getEl("atlas-detail").textContent}"`);

  if (getEl("answer").hidden !== false) fail("answer stayed hidden");
  else ok("answer revealed");

  if (getEl("pending").hidden !== true) fail("pending indicator stayed visible");
  else ok("pending indicator cleared");
}

if (!process.exitCode) console.log("\nDOM smoke: all checks passed");
