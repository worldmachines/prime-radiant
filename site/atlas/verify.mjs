#!/usr/bin/env node
/* ==========================================================================
   Headless verification harness for the Atlas.

   Three agents have now built this page without being able to open a browser,
   and each hand-rolled a DOM shim and threw it away. This one is committed.
   It runs `app.js` inside a real DOM (jsdom) against the committed fixture
   files, drives it the way a reader would — clicks, keystrokes, page loads
   from query strings — and asserts on what the DOM actually holds afterwards.

   It verifies *behaviour*, never appearance. Everything about how the page
   looks is still listed as "needs eyes" in SMOKE.md, and no run of this file
   can retire an item from that list.

   Run:
     mkdir -p /tmp/atlas-verify && cd /tmp/atlas-verify && npm i jsdom
     node site/atlas/verify.mjs

   jsdom is a dev-only dependency of this harness and deliberately not added
   to the project: nothing the Atlas ships needs it. Point JSDOM_HOME at any
   directory containing a node_modules/jsdom if /tmp/atlas-verify is not it.
   ========================================================================== */

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const HERE = path.dirname(fileURLToPath(import.meta.url));

let JSDOM = null;
for (const base of [process.env.JSDOM_HOME, '/tmp/atlas-verify', HERE, process.cwd()]) {
  if (!base) continue;
  try {
    JSDOM = createRequire(path.join(base, 'harness.cjs'))('jsdom').JSDOM;
    break;
  } catch { /* try the next candidate */ }
}
if (!JSDOM) {
  console.error('jsdom not found. Run:  mkdir -p /tmp/atlas-verify && cd /tmp/atlas-verify && npm i jsdom');
  process.exit(2);
}

// ------------------------------------------------------------------ checks

let pass = 0;
const failures = [];
let section = '';

function sec(name) { section = name; console.log('\n— ' + name); }

function ok(label, cond, detail) {
  if (cond) {
    pass++;
    console.log('  ok   ' + label);
  } else {
    failures.push(section + ' / ' + label + (detail === undefined ? '' : '  [got: ' + detail + ']'));
    console.log('  FAIL ' + label + (detail === undefined ? '' : '  [got: ' + detail + ']'));
  }
}

function eq(label, got, want) {
  ok(label, Object.is(got, want) || String(got) === String(want), JSON.stringify(got));
}

// -------------------------------------------------------------- page loads

/* One "page load": a fresh jsdom over index.html at the given query string,
   with fetch wired to the committed files on disk. `api` decides what
   /api/ask does — the point of the whole degradation story. */
async function load(query, opts = {}) {
  const html = fs.readFileSync(path.join(HERE, 'index.html'), 'utf8');
  const port = opts.port || '8788';
  const dom = new JSDOM(html, {
    url: 'http://localhost:' + port + '/atlas/' + query,
    runScripts: 'outside-only'
  });
  const w = dom.window;
  const calls = [];

  w.fetch = async (url, init) => {
    calls.push({ url: String(url), method: (init && init.method) || 'GET' });

    if (String(url).indexOf('/api/ask') >= 0) {
      const mode = opts.api || 'reject';
      if (mode === 'reject') throw new w.TypeError('Failed to fetch');
      if (mode === '500') return { ok: false, status: 500, json: async () => ({}) };
      if (mode === 'notext') return { ok: true, status: 200, json: async () => ({ sidecar: {} }) };
      if (typeof mode === 'object') return { ok: true, status: 200, json: async () => mode };
      throw new w.TypeError('Failed to fetch');
    }

    const rel = String(url).replace(/^\.\//, '').replace(/^https?:\/\/[^/]+\/atlas\//, '');
    const file = path.join(HERE, rel);
    if (!fs.existsSync(file)) return { ok: false, status: 404, json: async () => ({}) };
    const txt = fs.readFileSync(file, 'utf8');
    return { ok: true, status: 200, json: async () => JSON.parse(txt) };
  };

  // jsdom implements neither of these; the app has fallbacks for both and we
  // want the fallback path exercised, not an unhandled "not implemented".
  w.prompt = () => null;
  w.document.execCommand = () => true;

  // Each jsdom gets its own localStorage, so "remembered across visits" is
  // tested by seeding the store a returning reader would already have.
  if (opts.storage) {
    for (const [k, v] of Object.entries(opts.storage)) w.localStorage.setItem(k, v);
  }

  // last chance to shape the window before boot — used to declare a viewport
  // width, which jsdom has no layout engine to produce on its own
  if (opts.before) opts.before(w);

  w.eval(fs.readFileSync(path.join(HERE, 'app.js'), 'utf8'));

  await waitFor(() => w.document.getElementById('corpus-line').textContent !== 'loading…', 3000,
    'boot never completed');

  return { dom, w, d: w.document, calls, $: (id) => w.document.getElementById(id) };
}

function waitFor(fn, ms, msg) {
  const t0 = Date.now();
  return new Promise((res, rej) => {
    (function poll() {
      let v = false;
      try { v = fn(); } catch { v = false; }
      if (v) return res(v);
      if (Date.now() - t0 > ms) return rej(new Error(msg || 'timed out waiting'));
      setTimeout(poll, 10);
    })();
  });
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function click(w, el) {
  el.dispatchEvent(new w.MouseEvent('click', { bubbles: true, cancelable: true }));
}
function key(w, target, k) {
  target.dispatchEvent(new w.KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }));
}
function type(w, el, text) {
  el.value = text;
  el.dispatchEvent(new w.Event('input', { bubbles: true }));
}
function classesOf(d, id) {
  const g = d.querySelector('.m[data-id="' + id + '"]');
  return g ? g.getAttribute('class') : '(no such bar)';
}
function nBars(d) { return d.querySelectorAll('#map .m').length; }

function candClasses(d, id) {
  const g = d.querySelector('.cand[data-id="' + id + '"]');
  return g ? g.getAttribute('class') : '(no such candidate)';
}
function nHere(d) { return d.querySelectorAll('#map .cand--here').length; }

function setYear(w, $, y) {
  type(w, $('year-input'), String(y));
  $('year-input').dispatchEvent(new w.Event('change', { bubbles: true }));
}

// ------------------------------------------- deep-future helpers (§16–§19)

const nArcs = (d) => d.querySelectorAll('#map .farc').length;
const domLabels = (d) =>
  Array.from(d.querySelectorAll('#map .dom-lab')).map((t) => t.textContent);
const axLabels = (d) =>
  Array.from(d.querySelectorAll('#axis .ax-lab')).map((t) => t.textContent);

/* One packed row per distinct pin baseline: the y in the diamond's own path is
   the only place the row lands in the DOM, since jsdom has no layout. */
function candRows(d) {
  const seen = new Set();
  for (const g of d.querySelectorAll('#map .cand')) {
    const pin = g.querySelector('.cand-pin');
    if (pin) seen.add(pin.getAttribute('d').match(/^M([\d.]+) ([\d.]+)/)[2]);
  }
  return seen.size;
}

function candLabelsOf(d) {
  return Array.from(d.querySelectorAll('#map .cand-lab'));
}

/* The three x-coordinates a predicted end puts on one bar: where the open tail
   stops, where the claimed window opens, and where the mode glyph sits. */
function termGeom(d, id) {
  const g = d.querySelector('.m[data-id="' + id + '"]');
  if (!g) return null;
  const open = g.querySelector('.m-open');
  const tick = g.querySelector('.m-term-open');
  const band = g.querySelector('.m-term');
  const mark = g.querySelector('.tmark');
  return {
    tailEnd: open ? parseFloat(open.getAttribute('x2')) : null,
    winOpen: tick ? parseFloat(tick.getAttribute('x1')) : null,
    bandEnd: band ? parseFloat(band.getAttribute('x2')) : null,
    markClass: mark ? mark.getAttribute('class') : null,
    markX: mark ? parseFloat((mark.getAttribute('d') || '').match(/M([\d.]+)/)?.[1]
      ?? mark.getAttribute('x')) : null
  };
}

/* jsdom has no layout engine, so a frame narrower than its content has to be
   declared rather than measured. These shadow the zero-valued getters with the
   numbers a 390px phone would produce against MIN_MAP_W = 760. */
function fakeViewport(el, { clientWidth, scrollWidth, clientHeight = 400 }) {
  Object.defineProperty(el, 'clientWidth', { value: clientWidth, configurable: true });
  Object.defineProperty(el, 'clientHeight', { value: clientHeight, configurable: true });
  if (scrollWidth !== undefined) {
    Object.defineProperty(el, 'scrollWidth', { value: scrollWidth, configurable: true });
  }
}

// ============================================================== the run

const t0 = Date.now();

/* ------------------------------------------------------------------------
   1. The Atlas without the ask panel — it must be exactly as it was.
   ------------------------------------------------------------------------ */
{
  sec('1. Closed by default, and the phase-A map is untouched');
  const { w, d, $ } = await load('?fixture=1');

  eq('#ask starts hidden', $('ask').hidden, true);
  ok('#stage has no has-ask class', !$('stage').classList.contains('has-ask'));
  eq('Ask toggle reads not-pressed', $('tgl-ask').getAttribute('aria-pressed'), 'false');
  eq('regression: 14 life-bars drawn', nBars(d), 14);
  eq('regression: alive at 1650 is 4', $('n-alive').textContent, '4');
  eq('regression: no ask param in a plain URL', /[?&]ask=/.test(w.location.search), false);

  // the year-driven regression SMOKE.md already documents
  type(w, $('year-input'), '1786');
  $('year-input').dispatchEvent(new w.Event('change', { bubbles: true }));
  eq('regression: emerging at 1786 is 1', $('n-gest').textContent, '1');
}

/* ------------------------------------------------------------------------
   2. Opening it: chrome, narrator menu, context line.
   ------------------------------------------------------------------------ */
{
  sec('2. The cartouche opens, from the toggle and from ?ask=1');
  const { w, d, $ } = await load('?fixture=1');

  click(w, $('tgl-ask'));
  eq('toggle opens the panel', $('ask').hidden, false);
  ok('#stage gains has-ask (map re-lays out narrower)', $('stage').classList.contains('has-ask'));
  eq('toggle reads pressed', $('tgl-ask').getAttribute('aria-pressed'), 'true');
  eq('map redrew all 14 bars at the new width', nBars(d), 14);
  await sleep(400);
  ok('ask=1 lands in the URL', /[?&]ask=1/.test(w.location.search), w.location.search);

  click(w, $('ask-close'));
  eq('close button closes it', $('ask').hidden, true);
  await sleep(400);
  eq('ask param drops out again', /[?&]ask=1/.test(w.location.search), false);

  const b = await load('?fixture=1&ask=1');
  eq('?ask=1 opens it on load', b.$('ask').hidden, false);
  ok('has-ask applied before first fit', b.$('stage').classList.contains('has-ask'));

  const opts = b.$('ask-narrator').querySelectorAll('option');
  eq('narrator menu has auto + five voices', opts.length, 6);
  eq('first option is the by-year default', opts[0].value, '');
  eq('the five are the PRD succession',
    Array.from(opts).slice(1).map((o) => o.value).join(','),
    'wanderer,chronicler,historian,documentarian,cartographer');
  eq('narrator wrap hidden in Ask mode', b.$('ask-narrator-wrap').hidden, true);
  ok('1650 resolves to The Chronicler',
    /1650 → .*The Chronicler/.test(b.$('ask-narrator-note').textContent),
    b.$('ask-narrator-note').textContent);
  eq('context line names head, pivot and endpoint',
    b.$('ask-ctx').textContent, 'query head · pivot 1650 · /api/ask');
  eq('send is disabled with an empty question', b.$('ask-send').disabled, true);
  eq('send says what it does', b.$('ask-send').textContent, 'Ask the map');
}

/* ------------------------------------------------------------------------
   3. Story mode and the narrator menu.
   ------------------------------------------------------------------------ */
{
  sec('3. Story mode');
  const { w, $ } = await load('?fixture=1&ask=1&y=2087');

  click(w, $('ask-mode-story'));
  eq('narrator row appears', $('ask-narrator-wrap').hidden, false);
  eq('story segment is on', $('ask-mode-story').getAttribute('aria-pressed'), 'true');
  eq('ask segment is off', $('ask-mode-query').getAttribute('aria-pressed'), 'false');
  eq('send re-labels', $('ask-send').textContent, 'Tell the story');
  eq('context line switches head', $('ask-ctx').textContent, 'story head · pivot 2087 · /api/ask');
  ok('2087 resolves to The Documentarian',
    /2087 → .*The Documentarian/.test($('ask-narrator-note').textContent),
    $('ask-narrator-note').textContent);

  $('ask-narrator').value = 'wanderer';
  $('ask-narrator').dispatchEvent(new w.Event('change', { bubbles: true }));
  ok('picking a voice shows its own window',
    /The Wanderer.*1000–1500/.test($('ask-narrator-note').textContent),
    $('ask-narrator-note').textContent);

  click(w, $('ask-mode-query'));
  eq('switching back hides the narrator row', $('ask-narrator-wrap').hidden, true);
}

/* ------------------------------------------------------------------------
   4. Selection-driven prefill.
   ------------------------------------------------------------------------ */
{
  sec('4. Prefill from the selected machine');
  const { w, d, $ } = await load('?fixture=1&ask=1&y=1650');

  eq('no selection, no prefill', $('ask-prefill').hidden, true);

  click(w, d.querySelector('.m[data-id="place:amsterdam-1650"] .m-hit'));
  eq('selecting a place shows prefill', $('ask-prefill').hidden, false);
  const chips = $('ask-prefill').querySelectorAll('.pfill');
  eq('two prefills offered', chips.length, 2);
  ok('place wording on the explain chip', /explain this place/.test(chips[0].textContent), chips[0].textContent);
  ok("place wording on the story chip", /tell this place's story/.test(chips[1].textContent), chips[1].textContent);
  ok('chip names the machine and the year',
    /Amsterdam \(1650\) · 1650/.test(chips[0].textContent), chips[0].textContent);

  click(w, chips[1]);
  eq('story chip switches to Story mode', $('ask-mode-story').getAttribute('aria-pressed'), 'true');
  ok('textarea prefilled with the story ask',
    $('ask-q').value.startsWith('Tell the story of Amsterdam (1650) in 1650'), $('ask-q').value);
  eq('prefill enables send', $('ask-send').disabled, false);

  click(w, d.querySelector('.m[data-id="machine:aws-cloud-infrastructure-2006"] .m-hit'));
  const chips2 = $('ask-prefill').querySelectorAll('.pfill');
  ok('machine wording for a non-place', /explain this machine/.test(chips2[0].textContent), chips2[0].textContent);
  click(w, chips2[0]);
  eq('explain chip switches back to Ask mode', $('ask-mode-query').getAttribute('aria-pressed'), 'true');
  ok('explain prefill mentions couplings and strain',
    /what it is coupled to, and what strains it/.test($('ask-q').value), $('ask-q').value);
}

/* ------------------------------------------------------------------------
   5. A query ask end to end, and the map answering.
   ------------------------------------------------------------------------ */
let queryPage = null;
{
  sec('5. Query head under ?mockask=1 — the answer lights the map');
  const page = await load('?fixture=1&mockask=1&ask=1');
  queryPage = page;
  const { w, d, $ } = page;

  eq('context line admits it is mocked', $('ask-ctx').textContent, 'query head · pivot 1650 · mock');

  type(w, $('ask-q'), 'What holds up the machines that print leading-edge logic?');
  eq('send enables once there is a question', $('ask-send').disabled, false);
  click(w, $('ask-send'));
  eq('a working status shows immediately', $('ask-status').textContent, 'Reading the corpus…');
  ok('status carries the working class', $('ask-status').classList.contains('is-work'));

  await waitFor(() => d.getElementById('ans'), 3000, 'answer never rendered');
  eq('the live region announces the arrival',
    $('ask-status').textContent, 'Answered — the map is showing the path, 3 stations.');
  ok('and stops pulsing', !$('ask-status').classList.contains('is-work'));

  // ---- level 0
  eq('head badge', d.querySelector('.ans__head').textContent, 'query');
  ok('canned flag is shown, not hidden',
    Array.from(d.querySelectorAll('.ans__flag')).some((e) => e.textContent === 'canned'));
  eq('trace id rendered', d.querySelector('.ans__trace').textContent, 'trc_0f3a91c4');
  eq('three paragraphs of prose', d.querySelectorAll('.ans__text p').length, 3);
  ok('not styled as a story', !d.querySelector('.ans').classList.contains('ans--story'));

  // ---- the map answered
  eq('scrub year jumped to the view year', $('year-input').value, '2040');
  ok('the view selection is applied',
    /Capture-Resistant AI Infrastructure/.test(d.querySelector('.d-name').textContent),
    d.querySelector('.d-name') && d.querySelector('.d-name').textContent);
  ok('constellation banner names the grammar',
    /causal_chain — 3 bound machines/.test($('constellation-banner-text').textContent),
    $('constellation-banner-text').textContent);

  ok('ASML glows', /m--consel/.test(classesOf(d, 'machine:asml-euv-lithography-monopoly-2019')));
  ok('AWS glows', /m--consel/.test(classesOf(d, 'machine:aws-cloud-infrastructure-2006')));
  ok('Capture-Resistant glows',
    /m--consel/.test(classesOf(d, 'machine:capture-resistant-ai-infrastructure-class')));
  ok('an unrelated machine dims instead',
    /m--constdim/.test(classesOf(d, 'machine:amsterdam-bourse-1602')) &&
    !/m--consel/.test(classesOf(d, 'machine:amsterdam-bourse-1602')),
    classesOf(d, 'machine:amsterdam-bourse-1602'));
  eq('two hops drawn as glow+core = 4 paths',
    d.querySelectorAll('#g-constellation path').length, 4);

  await sleep(450);
  const s = w.location.search;
  ok('URL carries the answered view: y', /[?&]y=2040/.test(s), s);
  ok('URL carries the answered view: grammar', /grammar=causal_chain/.test(s), s);
  ok('URL keeps the panel open', /[?&]ask=1/.test(s), s);
  ok('URL keeps mock mode reachable', /[?&]mockask=1/.test(s), s);
  ok('URL keeps the fixture flag', /[?&]fixture=1/.test(s), s);

  // ---- level 1: the traverse
  const tvs = d.querySelectorAll('.tv');
  eq('three stations on the rail', tvs.length, 3);
  eq('no station is missing from the corpus', d.querySelectorAll('.tv--absent').length, 0);
  eq('stations are numbered in path order',
    Array.from(tvs).map((e) => e.querySelector('.tv__n').textContent).join(''), '123');
  ok('station 1 is ASML',
    /ASML EUV Lithography Monopoly/.test(tvs[0].querySelector('.tv__name').textContent));
  ok('station 1 shows era and window',
    /DM/.test(tvs[0].querySelector('.tv__meta').textContent) &&
    /2019–open/.test(tvs[0].querySelector('.tv__meta').textContent),
    tvs[0].querySelector('.tv__meta').textContent);
  ok('the path is labelled by grammar, and says where it came from',
    /walked as/.test(d.querySelector('.ans__grammar').textContent) &&
    /causal_chain/.test(d.querySelector('.ans__grammar').textContent) &&
    /from the view, not a declared path/.test(d.querySelector('.ans__grammar').textContent),
    d.querySelector('.ans__grammar').textContent);
  ok('the question is echoed in the path level',
    /leading-edge logic/.test(d.querySelector('.ans__q').textContent));
  eq('answer lands on the full path', $('ask-replay-count').textContent, 'station 3 / 3');
  eq('play offers a re-run, since we are at the end',
    $('ask-replay-play').textContent, '↻ Replay the path');

  // ---- level 2: the material
  const groups = Array.from(d.querySelectorAll('.cit__group')).map((e) => e.textContent);
  eq('both citation groups present', groups.join(' | '), 'verified against the corpus | claimed, not grounded');
  eq('four verified citations', d.querySelectorAll('.cit:not(.cit--un)').length, 4);
  eq('one ungrounded claim', d.querySelectorAll('.cit--un').length, 1);
  ok('the ungrounded one says why',
    /no card claim supports the transfer/.test(d.querySelector('.cit--un .cit__why').textContent));
  eq('verified citations are buttons that can select',
    d.querySelectorAll('.cit:not(.cit--un) .cit__id[data-goto]').length, 4);
  eq('summary counts them honestly',
    d.querySelectorAll('.step summary')[1].textContent.replace(/\s+/g, ' ').trim(),
    'The material 4 verified, 1 notlevel 2');

  click(w, d.querySelector('.cit__id[data-goto="machine:aws-cloud-infrastructure-2006"]'));
  ok('clicking a citation selects that machine',
    /AWS Cloud Infrastructure/.test(d.querySelector('.d-name').textContent),
    d.querySelector('.d-name').textContent);

  // ---- level 3
  ok('raw response is available', !!d.querySelector('.ans .raw'));
  ok('raw response is the real payload',
    d.querySelector('.ans .raw').textContent.indexOf('trc_0f3a91c4') > 0);

  // ---- copy prophecy link
  click(w, $('ask-copy-view'));
  await sleep(20);
  eq('copy prophecy link confirms', $('ask-copy-view-lab').textContent, 'Copied!');
}

/* ------------------------------------------------------------------------
   6. Replay: stepping, playing, finishing.
   ------------------------------------------------------------------------ */
{
  sec('6. Replay v0 — walking the path the agent took');
  const { w, d, $ } = queryPage;

  click(w, $('ask-replay-prev'));
  eq('prev steps back one station', $('ask-replay-count').textContent, 'station 2 / 3');
  eq('the map now shows only the walked prefix',
    d.querySelectorAll('#g-constellation path').length, 2);
  ok('ASML still lit', /m--consel/.test(classesOf(d, 'machine:asml-euv-lithography-monopoly-2019')));
  ok('AWS lit', /m--consel/.test(classesOf(d, 'machine:aws-cloud-infrastructure-2006')));
  ok('the station not yet reached is dimmed, not lit',
    /m--constdim/.test(classesOf(d, 'machine:capture-resistant-ai-infrastructure-class')) &&
    !/m--consel/.test(classesOf(d, 'machine:capture-resistant-ai-infrastructure-class')),
    classesOf(d, 'machine:capture-resistant-ai-infrastructure-class'));

  const cap = $('ask-replay-cap');
  ok('caption names the station', /AWS Cloud Infrastructure \(2006\)/.test(cap.textContent), cap.textContent);
  eq('caption carries the era badge', cap.querySelector('.d-era').textContent, 'DM');
  eq('caption carries the window', cap.querySelector('.rc-win').textContent, '2006–open');

  const tvs = d.querySelectorAll('.tv');
  ok('current station marked', tvs[1].classList.contains('is-now'));
  ok('walked station marked', tvs[0].classList.contains('is-past'));
  ok('unreached station unmarked',
    !tvs[2].classList.contains('is-now') && !tvs[2].classList.contains('is-past'));
  ok('the banner steps aside while the caption narrates', $('constellation-banner').hidden);

  click(w, d.querySelector('.tv[data-i="0"]'));
  eq('clicking a station jumps the traverse there', $('ask-replay-count').textContent, 'station 1 / 3');
  eq('one station lit means no arcs yet', d.querySelectorAll('#g-constellation path').length, 0);
  eq('prev is disabled at the first station', $('ask-replay-prev').disabled, true);

  click(w, $('ask-replay-next'));
  eq('next advances', $('ask-replay-count').textContent, 'station 2 / 3');

  const st3 = d.querySelector('.tv[data-i="2"]');
  eq('stations are focusable', st3.getAttribute('tabindex'), '0');
  ok('and announce themselves',
    /Go to station 3, Capture-Resistant AI Infrastructure/.test(st3.getAttribute('aria-label')),
    st3.getAttribute('aria-label'));
  key(w, st3, 'Enter');
  eq('Enter on a station jumps there', $('ask-replay-count').textContent, 'station 3 / 3');
  click(w, d.querySelector('.tv[data-i="1"]'));

  // play through to the end
  click(w, $('ask-replay-play'));
  eq('play flips the control to pause', $('ask-replay-play').textContent, '⏸ Pause');
  await waitFor(() => $('ask-replay-cap').classList.contains('replay__cap--done'), 8000,
    'replay never finished');
  ok('it finishes on the whole constellation',
    d.querySelectorAll('#g-constellation path').length === 4, d.querySelectorAll('#g-constellation path').length);
  ok('and says so',
    /traverse complete — the pronouncement stands on 3 stations/.test($('ask-replay-cap').textContent),
    $('ask-replay-cap').textContent);
  ok('the pronouncement is marked as landed', d.getElementById('ans').classList.contains('ans--landed'));
  eq('control offers a re-run', $('ask-replay-play').textContent, '↻ Replay the path');
  eq('next is disabled at the last station', $('ask-replay-next').disabled, true);
  ok('the banner comes back when the caption stops narrating', !$('constellation-banner').hidden);
  eq('no backend call was made during replay',
    queryPage.calls.filter((c) => c.url.indexOf('/api/ask') >= 0).length, 0);

  key(w, d.body, 'Escape');
  eq('Escape clears the constellation', d.querySelectorAll('#g-constellation path').length, 0);
  ok('Escape leaves no machine dimmed',
    !/m--constdim/.test(classesOf(d, 'machine:amsterdam-bourse-1602')),
    classesOf(d, 'machine:amsterdam-bourse-1602'));
}

/* ------------------------------------------------------------------------
   7. The story head, and the path taken from sidecar.ontological_path.
   ------------------------------------------------------------------------ */
{
  sec('7. Story head — narrator, marginal rule, four-station inheritance walk');
  const { w, d, $ } = await load('?fixture=1&mockask=1&ask=1&y=2087');

  click(w, $('ask-mode-story'));
  $('ask-narrator').value = 'wanderer';          // deliberately not what the fixture returns
  $('ask-narrator').dispatchEvent(new w.Event('change', { bubbles: true }));
  type(w, $('ask-q'), 'Tell the story of a place that learned standing is portable.');
  click(w, $('ask-send'));
  eq('story mode shows a composing status', $('ask-status').textContent, 'Composing…');

  await waitFor(() => d.getElementById('ans'), 3000, 'story never rendered');

  ok('rendered as a story, not a reading', d.querySelector('.ans').classList.contains('ans--story'));
  eq('narrator badge', d.querySelector('.ans__narrname').textContent, 'The Documentarian');
  ok('narrator register shown',
    Array.from(d.querySelectorAll('.ans__narrwin')).some((e) => e.textContent === 'embedded, political'));
  ok('narrator window shown',
    Array.from(d.querySelectorAll('.ans__narrwin')).some((e) => e.textContent === '2000–2100'));
  ok('the mock is honest that it ignored the chosen voice',
    Array.from(d.querySelectorAll('.ans__flag'))
      .some((e) => e.textContent === 'narrator fixed at documentarian'),
    Array.from(d.querySelectorAll('.ans__flag')).map((e) => e.textContent).join('|'));
  eq('four paragraphs', d.querySelectorAll('.ans__text p').length, 4);

  eq('four stations from the declared ontological path', d.querySelectorAll('.tv').length, 4);
  ok('grammar is the declared one, with no "from the view" caveat',
    /walked as/.test(d.querySelector('.ans__grammar').textContent) &&
    /inheritance_walk/.test(d.querySelector('.ans__grammar').textContent) &&
    !/from the view/.test(d.querySelector('.ans__grammar').textContent),
    d.querySelector('.ans__grammar').textContent);

  eq('the map moved to the story year', $('year-input').value, '2087');
  ok('the story selection applied',
    /Civic Credential Protocol/.test(d.querySelector('.d-name').textContent),
    d.querySelector('.d-name').textContent);
  eq('three hops drawn as glow+core = 6 paths',
    d.querySelectorAll('#g-constellation path').length, 6);
  ok('a spent machine in the path still lights',
    /m--consel/.test(classesOf(d, 'machine:bills-of-exchange-1300s')) &&
    /m--dead/.test(classesOf(d, 'machine:bills-of-exchange-1300s')),
    classesOf(d, 'machine:bills-of-exchange-1300s'));

  eq('six verified citations', d.querySelectorAll('.cit:not(.cit--un)').length, 6);
  eq('two ungrounded claims', d.querySelectorAll('.cit--un').length, 2);
  ok('a claim with no card at all still renders its reason',
    /kept as narrative colour/.test(d.querySelectorAll('.cit--un')[1].textContent),
    d.querySelectorAll('.cit--un')[1].textContent);

  click(w, $('ask-replay-prev'));
  const cap = $('ask-replay-cap');
  ok('story replay captions the third station',
    /ByteDance \/ TikTok Algorithm \(2012\)/.test(cap.textContent), cap.textContent);
  eq('story station count', $('ask-replay-count').textContent, 'station 3 / 4');
}

/* ------------------------------------------------------------------------
   8. Degradation: no service, bad payload, and the dev fallback.
   ------------------------------------------------------------------------ */
{
  sec('8. Honest degradation when nothing is listening');
  const page = await load('?fixture=1&ask=1&y=1650', { api: 'reject' });
  const { w, d, $ } = page;

  click(w, d.querySelector('.m[data-id="machine:aws-cloud-infrastructure-2006"] .m-hit'));
  const yearBefore = $('year-input').value;

  type(w, $('ask-q'), 'anything at all');
  click(w, $('ask-send'));
  await waitFor(() => d.querySelector('.ask__out .absent'), 3000, 'no failure notice');

  const notice = d.querySelector('.ask__out .absent').textContent;
  ok('it says no answer came back', /No answer\./.test(notice), notice);
  ok('it names the endpoint it tried', /\/api\/ask/.test(notice), notice);
  ok('it quotes the real error', /Failed to fetch/.test(notice), notice);
  ok('it offers the mock as the way forward', /\?mockask=1/.test(notice), notice);
  ok('it states the map is unaffected', /The map is untouched/.test(notice), notice);

  eq('and the map really is untouched: year', $('year-input').value, yearBefore);
  eq('and the map really is untouched: no constellation',
    d.querySelectorAll('#g-constellation path').length, 0);
  ok('and the selection survived',
    /AWS Cloud Infrastructure/.test(d.querySelector('.d-name').textContent));
  eq('send is usable again', $('ask-send').disabled, false);

  eq('exactly one endpoint tried on a normal host',
    page.calls.filter((c) => c.url.indexOf('/api/ask') >= 0).length, 1);

  sec('8b. A reply without text is a failure, not a blank answer');
  const p2 = await load('?fixture=1&ask=1', { api: 'notext' });
  type(p2.w, p2.$('ask-q'), 'q');
  click(p2.w, p2.$('ask-send'));
  await waitFor(() => p2.d.querySelector('.ask__out .absent'), 3000, 'no notice for a textless reply');
  ok('it names the missing field',
    /without a text field/.test(p2.d.querySelector('.ask__out .absent').textContent),
    p2.d.querySelector('.ask__out .absent').textContent);

  sec('8c. The :8642 dev pairing falls back to the Worker on :8787');
  const p3 = await load('?fixture=1&ask=1', { api: 'reject', port: '8642' });
  eq('context line advertises the fallback',
    p3.$('ask-ctx').textContent, 'query head · pivot 1650 · /api/ask → :8787');
  type(p3.w, p3.$('ask-q'), 'q');
  click(p3.w, p3.$('ask-send'));
  await waitFor(() => p3.d.querySelector('.ask__out .absent'), 3000, 'no notice on the dev host');
  const tried = p3.calls.filter((c) => c.url.indexOf('/api/ask') >= 0).map((c) => c.url);
  eq('both endpoints tried, in order',
    tried.join(' → '), '/api/ask → http://127.0.0.1:8787/api/ask');
  eq('and both were POSTs',
    p3.calls.filter((c) => c.url.indexOf('/api/ask') >= 0).every((c) => c.method === 'POST'), true);

  sec('8d. A live endpoint is used when there is one');
  const live = {
    text: 'A one-paragraph answer from a real endpoint.',
    trace_id: 'trc_live',
    cited_card_ids: ['machine:bell-system-att-1876'],
    sidecar: {}
  };
  const p4 = await load('?fixture=1&ask=1', { api: live });
  type(p4.w, p4.$('ask-q'), 'q');
  click(p4.w, p4.$('ask-send'));
  await waitFor(() => p4.d.getElementById('ans'), 3000, 'live answer never rendered');
  eq('the live answer renders', p4.d.querySelector('.ans__trace').textContent, 'trc_live');
  ok('no canned flag on a real answer',
    !Array.from(p4.d.querySelectorAll('.ans__flag')).some((e) => e.textContent === 'canned'));
  eq('with no atlas_view, the path falls back to citation order',
    p4.d.querySelectorAll('.tv').length, 1);
  ok('and says so rather than inventing a grammar',
    /no ontological path recorded/.test(p4.d.querySelector('.ans__grammar').textContent),
    p4.d.querySelector('.ans__grammar').textContent);
  ok('no citations means the level-2 pane says so plainly',
    /Treat every claim in it as ungrounded/.test(
      p4.d.querySelectorAll('.step')[1].textContent.replace(/\s+/g, ' ')));
}

/* ------------------------------------------------------------------------
   9. Regression: the phase-A deep link still behaves.
   ------------------------------------------------------------------------ */
{
  sec('9. Regression — the §10b deep link, with the panel closed');
  const { w, d, $ } = await load(
    '?fixture=1&y=2040&sel=machine:capture-resistant-ai-infrastructure-class' +
    '&grammar=causal_chain&nodes=machine:asml-euv-lithography-monopoly-2019,' +
    'machine:aws-cloud-infrastructure-2006,machine:capture-resistant-ai-infrastructure-class');

  eq('panel stays shut', $('ask').hidden, true);
  ok('banner still reads as before',
    /causal_chain — 3 bound machines/.test($('constellation-banner-text').textContent));
  eq('arcs still drawn', d.querySelectorAll('#g-constellation path').length, 4);
  ok('glow still assigned', /m--consel/.test(classesOf(d, 'machine:aws-cloud-infrastructure-2006')));
  ok('dimming still assigned', /m--constdim/.test(classesOf(d, 'machine:amsterdam-bourse-1602')));

  click(w, $('btn-copy-link'));
  await sleep(20);
  eq('masthead copy view link still works', $('btn-copy-link-lab').textContent, 'Copied!');

  const { $: $b, d: db } = await load('?fixture=1&layers=tensions&ask=1');
  eq('layers param still honoured', $b('tgl-horizons').getAttribute('aria-pressed'), 'false');
  ok('panel hidden by layers, ask still open',
    db.getElementById('stage').classList.contains('no-panel') && !$b('ask').hidden);
}

/* ------------------------------------------------------------------------
   10. The claims SMOKE.md makes about how the panel yields to the map.
   ------------------------------------------------------------------------ */
{
  sec('10. The panel yields — keyboard, Walk, closing, re-asking');
  const { w, d, $ } = await load('?fixture=1&mockask=1&ask=1');

  // Esc in the question box must not reach the map's global handler
  click(w, d.querySelector('.m[data-id="machine:aws-cloud-infrastructure-2006"] .m-hit'));
  key(w, $('ask-q'), 'Escape');
  ok('Esc inside the question box leaves the selection alone',
    /AWS Cloud Infrastructure/.test(d.querySelector('.d-name').textContent),
    d.querySelector('.d-name').textContent);

  // arrow keys in the box must not scrub the year
  const y0 = $('year-input').value;
  key(w, $('ask-q'), 'ArrowRight');
  eq('arrow keys in the box do not scrub the year', $('year-input').value, y0);

  // Enter makes a paragraph; ⌘/Ctrl+Enter sends
  type(w, $('ask-q'), 'a question');
  $('ask-q').dispatchEvent(new w.KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
  await sleep(60);
  eq('plain Enter does not send', $('ask-status').textContent, '');
  $('ask-q').dispatchEvent(new w.KeyboardEvent('keydown',
    { key: 'Enter', metaKey: true, bubbles: true, cancelable: true }));
  eq('⌘/Ctrl+Enter sends', $('ask-status').textContent, 'Reading the corpus…');
  await waitFor(() => d.getElementById('ans'), 3000, 'no answer from the keyboard send');

  // replay stops Walk
  click(w, $('tgl-walk'));
  eq('Walk is running', $('tgl-walk').textContent, 'Stop');
  click(w, $('ask-replay-play'));
  eq('starting a replay stops Walk', $('tgl-walk').textContent, 'Walk');
  ok('and the replay is the thing running now', $('ask-replay-play').textContent === '⏸ Pause');

  // closing the panel stops the replay
  click(w, $('tgl-ask'));
  eq('closing the panel stops the replay', $('ask-replay-play').textContent, '▶ Replay the path');
  eq('and the map is back to full width with all 14 bars', nBars(d), 14);

  // re-asking arms a fresh traverse
  click(w, $('tgl-ask'));
  click(w, $('ask-mode-story'));
  type(w, $('ask-q'), 'another one');
  click(w, $('ask-send'));
  await waitFor(() => d.querySelectorAll('.tv').length === 4, 3000, 'story traverse never armed');
  eq('asking again arms the new path', $('ask-replay-count').textContent, 'station 4 / 4');

  // the narrator note tracks the scrub year live
  sec('10b. The narrator note follows the scrub year');
  const p = await load('?fixture=1&ask=1&y=1300');
  click(p.w, p.$('ask-mode-story'));
  ok('1300 → The Wanderer', /1300 → .*The Wanderer/.test(p.$('ask-narrator-note').textContent),
    p.$('ask-narrator-note').textContent);
  type(p.w, p.$('year-input'), '1900');
  p.$('year-input').dispatchEvent(new p.w.Event('change', { bubbles: true }));
  ok('1900 → The Historian', /1900 → .*The Historian/.test(p.$('ask-narrator-note').textContent),
    p.$('ask-narrator-note').textContent);
  ok('2200 → The Cartographer', (() => {
    type(p.w, p.$('year-input'), '2200');
    p.$('year-input').dispatchEvent(new p.w.Event('change', { bubbles: true }));
    return /2200 → .*The Cartographer/.test(p.$('ask-narrator-note').textContent);
  })(), p.$('ask-narrator-note').textContent);
  eq('and the pivot in the context line follows too',
    p.$('ask-ctx').textContent, 'story head · pivot 2200 · /api/ask');
}

/* ------------------------------------------------------------------------
   11. The walk reaches the end of the map.

   It did not. The walk read its position back out of `year`, which setYear
   rounds to a whole year, so wherever one step advanced under half a year the
   rounding cancelled it and the next tick started from the same integer. The
   2000–2050 band is the widest allocation on the warped scale (0.48 years per
   step), so every walk stopped dead on the doorstep of the prophecy zone.
   ------------------------------------------------------------------------ */
{
  sec('11. The walk crosses the present and reaches year_max');
  const { w, $ } = await load('?fixture=1&y=2026');

  const yearNow = () => parseInt($('year-input').value, 10);
  eq('starts on the year asked for', yearNow(), 2026);

  click(w, $('tgl-walk'));
  eq('Walk is running', $('tgl-walk').textContent, 'Stop');
  await waitFor(() => yearNow() > 2026, 2000, 'the walk never left 2026 — it is stalling again');
  ok('the walk leaves 2026', yearNow() > 2026, yearNow());
  await waitFor(() => yearNow() >= 2040, 6000, 'the walk never crossed the dense 2000–2050 band');
  ok('and crosses the dense band into the future zone', yearNow() >= 2040, yearNow());
  click(w, $('tgl-walk'));
  eq('pressing it again stops it', $('tgl-walk').textContent, 'Walk');

  const b = await load('?fixture=1&y=2350');
  click(b.w, b.$('tgl-walk'));
  await waitFor(() => b.$('tgl-walk').textContent === 'Walk', 6000, 'the walk never finished');
  eq('it ends on meta.year_max, not on the present', b.$('year-input').value, '2400');

  const c = await load('?fixture=1&y=2400');
  click(c.w, c.$('tgl-walk'));
  await waitFor(() => parseInt(c.$('year-input').value, 10) < 2000, 2000,
    'Walk at the far end did nothing');
  ok('Walk pressed at the far end starts the map over',
    parseInt(c.$('year-input').value, 10) < 2000, c.$('year-input').value);
  click(c.w, c.$('tgl-walk'));
}

/* ------------------------------------------------------------------------
   12. Emergence candidates — the prophecy zone gets inhabitants.
   ------------------------------------------------------------------------ */
{
  sec('12. Emergence candidates appear as the walk reaches them');
  const { w, d, $ } = await load('?fixture=1&y=1650');

  eq('ten layers load, emergence and terminations among them',
    $('layer-status').textContent, '10 layers loaded');
  eq('three candidates drawn', d.querySelectorAll('#map .cand').length, 3);
  eq('they get a lane of their own, marked ??',
    d.querySelector('.lane-lab--PZ') ? d.querySelector('.lane-lab--PZ').textContent : '(none)', '??');
  ok('the lane counts candidates, not cards',
    Array.from(d.querySelectorAll('.lane-count')).some((t) => t.textContent === '3 candidates'),
    Array.from(d.querySelectorAll('.lane-count')).map((t) => t.textContent).join(' | '));
  eq('none has a machine life-bar in it', d.querySelectorAll('#map .cand .m-bar').length, 0);
  eq('at 1650 none has been reached', nHere(d), 0);
  eq('the fourteen life-bars are untouched', nBars(d), 14);

  setYear(w, $, 2050);
  eq('at 2050 the 2040 candidate has arrived', nHere(d), 1);
  ok('and it is marked as freshly reached',
    /cand--here/.test(candClasses(d, 'emg:ldg-2026-001')) &&
    /cand--fresh/.test(candClasses(d, 'emg:ldg-2026-001')),
    candClasses(d, 'emg:ldg-2026-001'));
  ok('sealed provenance is on the class, not the colour alone',
    /cand--sealed/.test(candClasses(d, 'emg:ldg-2026-001')), candClasses(d, 'emg:ldg-2026-001'));
  ok('the future label reports the count',
    /1 of 3 candidates reached/.test($('future-lab-text').textContent),
    $('future-lab-text').textContent);
  eq('and so does the readout, where the reader is looking', $('n-pred').textContent, '1 / 3');
  eq('the readout counter is shown because there are candidates', $('pred-wrap').hidden, false);
  // the name is written on the surveyed side; writing rightward from a
  // right-edge pin truncated every label to a stub
  ok('candidate labels read leftward from the pin, whole',
    Array.from(d.querySelectorAll('#map .cand-lab')).every((t) =>
      t.getAttribute('text-anchor') === 'end' && parseFloat(t.getAttribute('x')) > 0 &&
      !/…/.test(t.textContent)),
    Array.from(d.querySelectorAll('#map .cand-lab'))
      .map((t) => t.getAttribute('text-anchor') + ':' + t.textContent).join(' | '));

  setYear(w, $, 2100);
  eq('at 2100 two have arrived', nHere(d), 2);
  setYear(w, $, 2200);
  eq('at 2200 all three have', nHere(d), 3);
  ok('the brief-derived one carries its own provenance class',
    /cand--brief/.test(candClasses(d, 'emg:brief:LM:liveness_coupling:compounding')),
    candClasses(d, 'emg:brief:LM:liveness_coupling:compounding'));

  // selecting one opens a panel that is not a machine panel
  click(w, d.querySelector('.cand[data-id="emg:ldg-2026-001"]'));
  const det = $('detail').textContent;
  ok('the panel says predicted', /predicted/.test($('detail').innerHTML), det.slice(0, 80));
  ok('names the claim', /strategic reserve/.test(det));
  ok('warns it is not a surveyed machine', /Not a surveyed machine/.test(det));
  eq('lists the trigger set', $('detail').querySelectorAll('.cand-trigs li').length, 3);
  ok('shows the armed fraction', /0\.62/.test(det), det.slice(0, 200));
  ok('and points at the machine it names',
    /machine:capture-resistant-ai-infrastructure-class/.test($('detail').innerHTML));
  eq('no raw card is offered — there is no card',
    $('detail').querySelectorAll('.raw').length, 0);

  click(w, $('cand-ask'));
  eq('“ask the trunk” opens the cartouche', $('ask').hidden, false);
  ok('with a question about this candidate, at this year',
    /Lithography as strategic reserve/.test($('ask-q').value) && /2040/.test($('ask-q').value),
    $('ask-q').value);

  const dl = await load('?fixture=1&y=2050&sel=emg:ldg-2026-001');
  ok('a candidate deep-links like any other selection',
    /Lithography as strategic reserve/.test(dl.$('detail').textContent),
    dl.$('detail').textContent.slice(0, 80));
  await sleep(400);
  ok('and round-trips through the URL',
    /[?&]sel=emg(:|%3A)ldg-2026-001(&|$)/.test(dl.w.location.search), dl.w.location.search);
}

/* ------------------------------------------------------------------------
   13. The legend folds, and stays folded.
   ------------------------------------------------------------------------ */
{
  sec('13. The legend folds away and is remembered');
  const { w, $ } = await load('?fixture=1');
  eq('first visit on a narrow window: folded', $('legend').open, false);

  $('legend').open = true;
  $('legend').dispatchEvent(new w.Event('toggle'));
  eq('opening it is written down', w.localStorage.getItem('atlas.legend.open'), '1');
  $('legend').open = false;
  $('legend').dispatchEvent(new w.Event('toggle'));
  eq('folding it again is written down too', w.localStorage.getItem('atlas.legend.open'), '0');

  const back = await load('?fixture=1', { storage: { 'atlas.legend.open': '1' } });
  eq('a returning reader gets their own choice, not the width default',
    back.$('legend').open, true);
  const folded = await load('?fixture=1', { storage: { 'atlas.legend.open': '0' } });
  eq('and a folded legend stays folded', folded.$('legend').open, false);
}

/* ------------------------------------------------------------------------
   14. A narrow frame: the map keeps its width and the frame follows the walk.
   ------------------------------------------------------------------------ */
{
  sec('14. Narrow frame — minimum map width, auto-follow, and yielding to the hand');
  const { w, d, $ } = await load('?fixture=1&y=1650');

  fakeViewport($('mapscroll'), { clientWidth: 390, scrollWidth: 760 });
  fakeViewport($('axiswrap'), { clientWidth: 390, scrollWidth: 760, clientHeight: 64 });
  w.dispatchEvent(new w.Event('resize'));
  await sleep(300);

  eq('the map holds MIN_MAP_W rather than shrinking', d.getElementById('map').getAttribute('width'), '760');
  ok('and its viewBox agrees', /^0 0 760 /.test(d.getElementById('map').getAttribute('viewBox')),
    d.getElementById('map').getAttribute('viewBox'));
  eq('the axis is drawn to the same width', d.getElementById('axis').getAttribute('width'), '760');

  setYear(w, $, 2380);
  ok('the frame follows the year to the right', $('mapscroll').scrollLeft > 0, $('mapscroll').scrollLeft);
  eq('and the axis rides the same offset', $('axiswrap').scrollLeft, $('mapscroll').scrollLeft);

  // a pan by hand parks the follow — it must not fight the reader
  $('mapscroll').scrollLeft = 0;
  $('mapscroll').dispatchEvent(new w.Event('scroll'));
  setYear(w, $, 2300);
  eq('a hand-pan suspends auto-follow', $('mapscroll').scrollLeft, 0);

  click(w, $('tgl-walk'));
  ok('pressing Walk hands the reins back', $('mapscroll').scrollLeft > 0, $('mapscroll').scrollLeft);
  click(w, $('tgl-walk'));
  eq('and the walk is stopped again', $('tgl-walk').textContent, 'Walk');
}

/* ------------------------------------------------------------------------
   16. The map reaches generated + 500, and the walk gets there.
   ------------------------------------------------------------------------ */
{
  sec('16. Five centuries of range, walkable end to end');
  const { w, d, $ } = await load('?fixture=deep&y=2026');

  ok('the deep fixture announces itself',
    /FIXTURE · deep/.test($('corpus-line').textContent), $('corpus-line').textContent);
  ok('the declared range runs to generated + 500',
    $('corpus-line').textContent.indexOf('1200–2526') >= 0, $('corpus-line').textContent);
  eq('the year box will accept the far end', $('year-input').max, '2526');

  key(w, d.body, 'End');
  eq('End lands on year_max, not on the old 2400', parseInt($('year-input').value, 10), 2526);
  key(w, d.body, 'Home');
  eq('Home lands on year_min', parseInt($('year-input').value, 10), 1200);

  // the warp is only honest if every place it changes is labelled, and the new
  // future bands are three of those places
  const labs = axLabels(d);
  ok('the axis labels the new future boundaries',
    ['2050', '2080', '2200', '2400', '2526'].every((y) => labs.indexOf(y) >= 0),
    labs.join(' '));
  ok('and still labels every band of the record',
    ['1200', '1500', '1700', '1850', '1950', '2000'].every((y) => labs.indexOf(y) >= 0),
    labs.join(' '));
  ok('labelling reaches the 2400s', labs.some((t) => /^24\d\d$/.test(t)), labs.join(' '));

  /* The 2026-08-10 stall was a rounding cancellation in the densest band. The
     range is now five times longer and the same walk has to cross all of it. */
  const walk = await load('?fixture=deep&y=2026');
  const at = () => parseInt(walk.$('year-input').value, 10);
  click(walk.w, walk.$('tgl-walk'));
  await waitFor(() => at() > 2026, 2000, 'the walk never left 2026');
  ok('the walk leaves the present', at() > 2026, at());
  await waitFor(() => at() >= 2200, 12000, 'the walk never reached the deep future');
  ok('and crosses into the deep future', at() >= 2200, at());
  await waitFor(() => walk.$('tgl-walk').textContent === 'Walk', 20000,
    'the walk never finished the five centuries');
  eq('it finishes on 2526', walk.$('year-input').value, '2526');
}

/* ------------------------------------------------------------------------
   17. Density — forty-five candidates in one lane, and it still reads.
   ------------------------------------------------------------------------ */
{
  sec('17. The prophecy zone holds dozens without collapsing');
  const { w, d, $ } = await load('?fixture=deep&y=2026');

  eq('all forty-five candidates are drawn', d.querySelectorAll('#map .cand').length, 45);
  eq('none of them is a life-bar', d.querySelectorAll('#map .cand .m-bar').length, 0);
  eq('the lane still counts candidates, and now domains too',
    Array.from(d.querySelectorAll('.lane-count'))
      .some((t) => t.textContent === '45 candidates · 5 domains'), true,
    Array.from(d.querySelectorAll('.lane-count')).map((t) => t.textContent).join(' | '));

  eq('one sub-lane per declared domain, in the contract\'s order',
    domLabels(d).join(','), 'tech,politics,economy,ecology,culture');
  ok('and a rule separates each from the one above it',
    d.querySelectorAll('#map .sub-rule').length === 4,
    d.querySelectorAll('#map .sub-rule').length);

  // packing is the whole point: forty-five one-per-row is a list, not a map
  const narrowRows = candRows(d);
  ok('rows are packed, not one per candidate', narrowRows < 45, narrowRows);
  ok('every candidate name is written whole',
    candLabelsOf(d).every((t) => !/…/.test(t.textContent)),
    candLabelsOf(d).filter((t) => /…/.test(t.textContent)).map((t) => t.textContent).join('|'));

  // …and it packs harder as the map gets room, which is what makes it a design
  // rather than a cap
  const wide = await load('?fixture=deep&y=2026', {
    before: (win) => fakeViewport(win.document.getElementById('mapscroll'),
      { clientWidth: 1400, clientHeight: 700 })
  });
  const wideRows = candRows(wide.d);
  ok('a wider frame packs the same claims into fewer rows',
    wideRows < narrowRows, wideRows + ' vs ' + narrowRows);
  eq('with nothing dropped', wide.d.querySelectorAll('#map .cand').length, 45);

  // the counter is the only place a reader walking the future sees arrivals
  eq('the readout counts none reached at 2026', $('n-pred').textContent, '0 / 45');
  setYear(w, $, 2100);
  eq('twenty-five by 2100', $('n-pred').textContent, '25 / 45');
  setYear(w, $, 2526);
  eq('all forty-five by the far end', $('n-pred').textContent, '45 / 45');
  ok('and the future label agrees with it',
    /45 of 45 candidates reached/.test($('future-lab-text').textContent),
    $('future-lab-text').textContent);

  // a window that has run out recedes; it does not turn into something else
  ok('claims whose window has closed are marked as such',
    d.querySelectorAll('#map .cand--shut').length > 0,
    d.querySelectorAll('#map .cand--shut').length);
  setYear(w, $, 2026);
  eq('and nothing is marked shut before the walk gets there',
    d.querySelectorAll('#map .cand--shut').length, 0);

  // the legacy shape must be untouched: no domains, no sub-lanes, one per row
  const legacy = await load('?fixture=1&y=2200');
  eq('a corpus with no domains gets no sub-lanes', domLabels(legacy.d).length, 0);
  eq('and its three candidates still draw', legacy.d.querySelectorAll('#map .cand').length, 3);
  ok('each on its own row, tails open to the edge',
    candRows(legacy.d) === 3 && legacy.d.querySelectorAll('#map .cand-tail').length === 3,
    candRows(legacy.d) + ' rows / ' +
    legacy.d.querySelectorAll('#map .cand-tail').length + ' tails');
  ok('with their names still written leftward, whole',
    candLabelsOf(legacy.d).every((t) =>
      t.getAttribute('text-anchor') === 'end' && !/…/.test(t.textContent)),
    candLabelsOf(legacy.d).map((t) => t.getAttribute('text-anchor')).join(','));
}

/* ------------------------------------------------------------------------
   18. Chains — formed_on, drawn as the walk reaches each claim.
   ------------------------------------------------------------------------ */
{
  sec('18. Formation chains grow root to leaf, and a selection lights one');
  const { w, d, $ } = await load('?fixture=deep&y=2026');

  eq('nothing has formed yet at the present', nArcs(d), 0);
  setYear(w, $, 2040);
  const a2040 = nArcs(d);
  ok('arcs appear as claims are reached', a2040 > 0, a2040);
  setYear(w, $, 2100);
  const a2100 = nArcs(d);
  ok('and keep appearing', a2100 > a2040, a2100 + ' vs ' + a2040);
  setYear(w, $, 2526);
  const aEnd = nArcs(d);
  ok('until the whole graph is drawn', aEnd > a2100, aEnd + ' vs ' + a2100);
  ok('every arc carries the formation arrowhead',
    Array.from(d.querySelectorAll('#map .farc'))
      .every((p) => p.getAttribute('marker-end') === 'url(#ahf)'), 'marker missing');

  /* A three-deep chain, rooted in two real machines:
       ASML + TSMC → c03 lithography reserve → c13 foundry commons → c19 utility */
  click(w, d.querySelector('.cand[data-id="emg:c19-compute-as-utility"]'));
  const lit = d.querySelectorAll('#map .farc--lit').length;
  ok('selecting a claim lights its own chain', lit > 0, lit);
  ok('…and dims the arcs that are not in it',
    d.querySelectorAll('#map .farc--dim').length > 0,
    d.querySelectorAll('#map .farc--dim').length);
  ok('the ancestry reaches back through two candidates to the machines',
    /m--consel/.test(candClasses(d, 'emg:c13-fab-commons')) &&
    /m--consel/.test(candClasses(d, 'emg:c03-lithography-reserve')) &&
    /m--consel/.test(classesOf(d, 'machine:asml-euv-lithography-monopoly-2019')) &&
    /m--consel/.test(classesOf(d, 'machine:tsmc-foundry-model-1987')),
    [candClasses(d, 'emg:c13-fab-commons'),
      classesOf(d, 'machine:asml-euv-lithography-monopoly-2019')].join(' || '));
  ok('and the rest of the map recedes',
    /m--constdim/.test(classesOf(d, 'machine:hanseatic-league-1356')),
    classesOf(d, 'machine:hanseatic-league-1356'));

  const det = $('detail').textContent.replace(/\s+/g, ' ');
  ok('the panel names what it stands on', /formed on/i.test(det), det.slice(0, 160));
  ok('and what stands on it', /carries/i.test(det), det.slice(0, 260));
  eq('formation links are live',
    $('detail').querySelectorAll('.fl').length > 0, true);

  // a formation link navigates the map, same as a citation or a coupling does
  click(w, $('detail').querySelector('.fl'));
  ok('clicking one selects that node',
    /Foundry Commons|Compute Appeals|Fusion/.test($('detail').textContent),
    $('detail').textContent.slice(0, 90));

  // descendants light too — select a root machine and check downstream
  click(w, d.querySelector('.m[data-id="machine:gpu-compute-cartel-2016"]'));
  ok('selecting a real machine lights what is claimed to form on it',
    /m--consel/.test(candClasses(d, 'emg:c01-compute-allocation-board')),
    candClasses(d, 'emg:c01-compute-allocation-board'));

  // the layer is the reader's, not the map's
  click(w, $('tgl-chains'));
  eq('the Chains toggle turns the layer off', nArcs(d), 0);
  await sleep(420);
  ok('and the URL says so',
    /[?&]layers=([^&]*)/.test(w.location.search) &&
    !/chains/.test(w.location.search.match(/[?&]layers=([^&]*)/)[1]),
    w.location.search);

  const off = await load('?fixture=deep&y=2526&layers=tensions,horizons,panel');
  eq('a link with chains omitted opens with the layer off', nArcs(off.d), 0);
  eq('and the toggle shows it', off.$('tgl-chains').getAttribute('aria-pressed'), 'false');
  const on = await load('?fixture=deep&y=2526');
  ok('while the default carries chains on', nArcs(on.d) > 0, nArcs(on.d));
}

/* ------------------------------------------------------------------------
   19. Terminations — a living machine's predicted end, drawn as a claim.
   ------------------------------------------------------------------------ */
{
  sec('19. Predicted ends stop the bar without pretending to be the record');
  const { w, d, $ } = await load('?fixture=deep&y=2026');

  eq('every sealed end is drawn', d.querySelectorAll('#map .m-term').length, 20);
  eq('each one ends in a mode glyph', d.querySelectorAll('#map .tmark').length, 20);
  ok('all four modes are on the map',
    ['sublimation', 'zombie', 'succession', 'rupture']
      .every((m) => d.querySelectorAll('#map .tmark--' + m).length > 0),
    ['sublimation', 'zombie', 'succession', 'rupture']
      .map((m) => m + '=' + d.querySelectorAll('#map .tmark--' + m).length).join(' '));

  // the open tail hands over to the claimed window exactly where the claim starts
  const g = termGeom(d, 'machine:aws-cloud-infrastructure-2006');
  ok('the open tail stops where the window opens',
    Math.abs(g.tailEnd - g.winOpen) < 0.51, g.tailEnd + ' vs ' + g.winOpen);
  ok('the claimed window runs on from there', g.bandEnd > g.winOpen, g.bandEnd);
  ok('and the glyph sits at the far end of it, in its declared mode',
    Math.abs(g.markX - g.bandEnd) < 4.5 && /tmark--sublimation/.test(g.markClass),
    g.markX + ' vs ' + g.bandEnd + ' / ' + g.markClass);

  // a card with a recorded close is not open to a prediction about its close
  eq('a machine with a declared end gets no predicted one',
    d.querySelector('.m[data-id="machine:capture-resistant-ai-infrastructure-class"]')
      .querySelectorAll('.m-term').length, 0);

  eq('the readout counts no window open at 2026', $('n-close').textContent, '0 / 20');
  eq('and shows the counter because there are claims', $('close-wrap').hidden, false);
  setYear(w, $, 2100);
  eq('thirteen windows are open by 2100', $('n-close').textContent, '13 / 20');
  setYear(w, $, 2400);
  eq('all twenty by 2400', $('n-close').textContent, '20 / 20');

  /* The honesty check this whole section exists for: a predicted death must
     never be styled as a recorded one. */
  const aws = classesOf(d, 'machine:aws-cloud-infrastructure-2006');
  ok('the machine is still alive at 2400, whatever the claim says',
    /m--alive/.test(aws) && !/m--dead/.test(aws), aws);
  ok('and carries only the claim marker',
    /m--closing/.test(aws), aws);
  setYear(w, $, 2026);
  ok('which is absent before its window opens',
    !/m--closing/.test(classesOf(d, 'machine:aws-cloud-infrastructure-2006')),
    classesOf(d, 'machine:aws-cloud-infrastructure-2006'));

  // the selection panel
  click(w, d.querySelector('.m[data-id="machine:aws-cloud-infrastructure-2006"]'));
  const det = $('detail');
  eq('the panel opens a predicted-end step', det.querySelectorAll('.step--term').length, 1);
  const txt = det.textContent.replace(/\s+/g, ' ');
  ok('naming the mode', /sublimation/.test(txt), txt.slice(0, 200));
  ok('the window', /2062–2100/.test(txt), txt.slice(0, 400));
  ok('the claim', /duty to serve|common-carrier/.test(txt), txt.slice(0, 600));
  ok('the successor it names', /succeeded by/.test(txt));
  ok('what would have to hold', det.querySelectorAll('.step--term .cand-trigs li').length >= 1,
    det.querySelectorAll('.step--term .cand-trigs li').length);
  ok('what tells it apart', det.querySelectorAll('.step--term .term-disc').length === 1);
  ok('and says twice over that it is a claim',
    /a claim, not a record/.test(txt) && /Not recorded/.test(txt), txt.slice(0, 300));

  click(w, $('term-ask'));
  eq('“ask the trunk” opens the cartouche', $('ask').hidden, false);
  ok('with a question about this end, at this year',
    /AWS Cloud Infrastructure/.test($('ask-q').value) &&
    /2062/.test($('ask-q').value) && /sublimation/.test($('ask-q').value),
    $('ask-q').value);

  // a zombie end names no heir, and the panel says so rather than leaving a gap
  click(w, d.querySelector('.m[data-id="machine:carbon-offset-market-2005"]'));
  ok('an end with no successor says so',
    /no successor named/.test($('detail').textContent),
    $('detail').textContent.replace(/\s+/g, ' ').slice(0, 400));

  // a corpus with no terminations must not sprout an empty counter
  const legacy = await load('?fixture=1&y=2200');
  eq('no claims, no counter', legacy.$('close-wrap').hidden, true);
  eq('and no marks', legacy.d.querySelectorAll('#map .m-term').length, 0);
}

/* ------------------------------------------------------------------------
   15. The real export, if it is on disk: the numbers the user actually sees.
   ------------------------------------------------------------------------ */
if (fs.existsSync(path.join(HERE, 'data', 'meta.json'))) {
  sec('15. The exported corpus (site/atlas/data)');
  const meta = JSON.parse(fs.readFileSync(path.join(HERE, 'data', 'meta.json'), 'utf8'));
  const { w, d, $ } = await load('?y=2020');

  eq('the map declares the exported range',
    $('corpus-line').textContent.indexOf(meta.year_min + '–' + meta.year_max) >= 0, true,
    $('corpus-line').textContent);
  eq('every exported emergence record is drawn',
    d.querySelectorAll('#map .cand').length, meta.counts.emergence);
  eq('none of them has been reached at 2020', nHere(d), 0);

  setYear(w, $, meta.year_max);
  eq('all of them have been reached at year_max', nHere(d), meta.counts.emergence);

  setYear(w, $, meta.year_min);
  eq('the deep past is reachable, not stacked on the gutter',
    parseInt($('year-input').value, 10), meta.year_min);

  // the warp is only honest if every place it changes is labelled
  const axLabels = Array.from(d.querySelectorAll('#axis .ax-lab')).map((t) => t.textContent);
  ok('the axis labels both ends of the declared range',
    axLabels.indexOf(String(meta.year_max)) >= 0 &&
    axLabels.indexOf(Math.abs(meta.year_min) + ' BCE') >= 0,
    axLabels.join(' '));
  ok('and every segment boundary in between',
    ['1200', '1500', '1700', '1850', '1950', '2000', '2050']
      .every((y) => axLabels.indexOf(y) >= 0),
    axLabels.join(' '));

  const walk = await load('?y=' + (meta.year_max - 40));
  click(walk.w, walk.$('tgl-walk'));
  await waitFor(() => walk.$('tgl-walk').textContent === 'Walk', 8000,
    'the walk never reached the exported year_max');
  eq('and the walk ends on the exported year_max',
    walk.$('year-input').value, String(meta.year_max));
}

// ================================================================= report

console.log('\n' + '='.repeat(64));
console.log(pass + ' of ' + (pass + failures.length) + ' checks passed in ' +
  ((Date.now() - t0) / 1000).toFixed(1) + 's');
if (failures.length) {
  console.log('\nFAILURES:');
  failures.forEach((f) => console.log('  · ' + f));
  process.exit(1);
}
console.log('All behavioural checks passed. Appearance is still unverified — see SMOKE.md.');
process.exit(0);
