/* ==========================================================================
   The Walkable Radiant — Atlas phase A
   Vanilla JS + inline SVG. No dependencies, no build step, no network calls
   beyond the eight JSON files named in docs/ATLAS_DATA_CONTRACT.md.

   Data source:
     ./data/*.json        (the exporter's output — default)
     ./fixture/*.json     (hand-made verification set — ?fixture=1)

   Every layer degrades on its own: a file that fails to load marks its layer
   "not exported yet" and the rest of the map still draws.
   ========================================================================== */

(function () {
  'use strict';

  // ---------------------------------------------------------------- config

  /* The time scale is deliberately warped: the corpus clusters after 1500 and
     hard after 1950, so a constant year-per-pixel would spend most of the map
     on empty centuries. Each entry is [fromYear, toYear, fractionOfWidth];
     the axis marks every boundary so the warp is visible, never hidden. */
  /* The three future bands mirror the bands the ledger seals candidates into
     (2030–2080, 2080–2200, 2200–2526). Weights are relative — buildScale
     normalises them — so widening the future compresses the past rather than
     overflowing. The near future is given the most room per year because that
     is where the claims are dense, exactly as 2000–2050 is for the record. */
  var SEGMENTS = [
    [1200, 1500, 0.10],
    [1500, 1700, 0.12],
    [1700, 1850, 0.14],
    [1850, 1950, 0.14],
    [1950, 2000, 0.14],
    [2000, 2050, 0.20],
    [2050, 2080, 0.10],
    [2080, 2200, 0.14],
    [2200, 2400, 0.11],
    [2400, 2526, 0.07]
  ];

  /* Data outside the band SEGMENTS describes gets its own compressed segment
     rather than being stacked on the gutter. The 2026-08-10 export declares
     year_min -3000 (36 cards start before 1200); without this the deep past is
     a single unreachable pixel and the walk cannot enter it. */
  var DEEP_PAST_WEIGHT = 0.09;
  var DEEP_FUTURE_WEIGHT = 0.10;

  var FILES = ['meta', 'machines', 'couplings', 'tensions', 'movers', 'series',
    'briefs', 'ledger', 'emergence', 'terminations'];

  var ERAS = [
    { key: 'MM', name: 'Modernity', sub: 'dusk' },
    { key: 'DM', name: 'Divergence', sub: 'day' },
    { key: 'LM', name: 'Liveness', sub: 'dawn' }
  ];

  var PHASES = ['latent', 'loading', 'rupturing', 'resolved'];

  /* The prophecy zone divides the way the surveyed map already divides: a band
     per class, packed into rows inside it. For a machine the class is its era.
     For a candidate the era is precisely what is not yet known — that is what
     the `??` lane says — so the class is the one the seal does record, its
     domain. Fixed order, so the lanes do not reshuffle as the walk moves. */
  var DOMAINS = ['tech', 'politics', 'economy', 'ecology', 'culture'];

  var MODES = ['sublimation', 'zombie', 'succession', 'rupture'];
  var MODE_GLOSS = {
    sublimation: 'the function dissolves into whatever carried it, and the name stops being used',
    zombie: 'the form persists after the function it existed for has gone',
    succession: 'something inherits the function, and the name is retired',
    rupture: 'it breaks, and nothing inherits'
  };

  var ROW_H = 14;         // one packed row of life-bars
  var CAND_ROW_H = 20;    // …and one of candidates: a name over its window
  var SUB_TOP = 14;       // room for a domain sub-lane label
  var LANE_TOP = 24;      // room for the lane label
  var LANE_BOT = 12;
  var PAD_R = 18;
  var AXIS_H = 64;

  /* Below this the warped scale stops being a scale: 900 years of corpus
     squeezed into a phone's width puts three centuries under one thumb. Past
     it the map keeps its width and the frame scrolls sideways instead — which
     is also what gives the walk something to follow. */
  var MIN_MAP_W = 760;

  var LEGEND_KEY = 'atlas.legend.open';
  var LEGEND_WIDE_PX = 1100;    // first visit: open on a desk, folded on a phone

  // ----------------------------------------------------------------- state

  var D = {};             // loaded payloads, keyed by file name
  var missing = {};       // file name -> reason string
  var YMIN = 1200, YMAX = 2400, PRESENT = 2026;
  var year = 1650;
  var GUTTER = 92, plotW = 700, mapW = 810;
  var byId = Object.create(null);
  var bars = Object.create(null);   // machine id -> geometry record
  var lanes = [];
  var selected = null, hovered = null, openLedger = null;
  var showTensions = true, showHorizons = true, showPanel = true, showChains = true;

  /* Formation: `formed_on` read both ways. A candidate names its parents; the
     reverse index is what lets a selection light its descendants too. Both are
     built once per load, not per paint — the graph is data, not geometry. */
  var formParents = Object.create(null);
  var formChildren = Object.create(null);
  var termBy = Object.create(null);   // target machine id -> termination record
  var walkTimer = null, walkF = 0;
  var SCALE = [];
  var availW = 810;       // the frame's own width; mapW may exceed it

  /* Horizontal auto-follow (the map is wider than the frame on small screens).
     `followSuspended` is set the moment the reader pans the map themselves and
     cleared when they press Walk again — the walk never wrestles the hand. */
  var followSuspended = false;
  var programmaticLeft = -1;

  /* Deep-link state (plan §18.2). `constellation` is the highlighted path a
     prophecy/deep-link arrived by: { grammar: string, nodes: [id, …] } in
     traversal order, or null. `pendingSelect` carries a `sel` param across
     from parse time (before loadAll) to the point after drawMap where
     `bars` exists and selection can actually be validated. */
  var constellation = null;
  var constellationDismissed = false;
  var pendingSelect = null;
  var urlUpdateTimer = null;

  // --------------------------------------------------------------- helpers

  var NS = 'http://www.w3.org/2000/svg';

  function S(tag, attrs, kids) {
    var n = document.createElementNS(NS, tag), k;
    if (attrs) for (k in attrs) {
      if (attrs[k] === null || attrs[k] === undefined || attrs[k] === false) continue;
      n.setAttribute(k, attrs[k]);
    }
    if (kids !== null && kids !== undefined) {
      if (Array.isArray(kids)) {
        for (var i = 0; i < kids.length; i++) if (kids[i]) n.appendChild(kids[i]);
      } else if (typeof kids === 'object') {
        n.appendChild(kids);
      } else {
        n.textContent = String(kids);
      }
    }
    return n;
  }

  function $(id) { return document.getElementById(id); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function r2(v) { return Math.round(v * 100) / 100; }
  function num(v, d) { return (typeof v === 'number' && isFinite(v)) ? v : d; }
  function clear(n) { while (n && n.firstChild) n.removeChild(n.firstChild); }

  function esc(s) {
    return String(s === null || s === undefined ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }

  function truncate(s, n) {
    s = String(s || '');
    return s.length > n ? s.slice(0, n - 1) + '…' : s;
  }

  function shortName(id) {
    var m = byId[id];
    if (m && m.name) return m.name;
    return String(id || '').replace(/^(machine|place):/, '').replace(/-/g, ' ');
  }

  /* The corpus reaches back past year 1; "-1000" on an axis is a minus sign
     waiting to be misread. Axis ticks say it in words. */
  function yearLabel(y) {
    y = Math.round(y);
    return y < 0 ? (-y + ' BCE') : String(y);
  }

  function reducedMotion() {
    return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  }

  function storeGet(key) {
    try { return window.localStorage.getItem(key); } catch (e) { return null; }
  }
  function storeSet(key, val) {
    try { window.localStorage.setItem(key, val); } catch (e) { /* private mode; not worth a word */ }
  }

  // ------------------------------------------------------------ time scale

  function buildScale() {
    SCALE = [];
    var kept = [], total = 0, i, s, a, b, w;

    /* SEGMENTS describes the *warp*, not the range. The corpus decides the
       range, and it reaches outside the designed band in both directions —
       so the band gets compressed bookends rather than a hard clip. */
    var segs = SEGMENTS.slice();
    var lo = segs[0][0], hi = segs[segs.length - 1][1];
    if (YMIN < lo) segs.unshift([YMIN, lo, DEEP_PAST_WEIGHT]);
    if (YMAX > hi) segs.push([hi, YMAX, DEEP_FUTURE_WEIGHT]);

    for (i = 0; i < segs.length; i++) {
      s = segs[i];
      a = Math.max(s[0], YMIN);
      b = Math.min(s[1], YMAX);
      if (b <= a) continue;
      w = s[2] * ((b - a) / (s[1] - s[0]));   // clip the weight with the span
      kept.push([a, b, w]);
      total += w;
    }
    if (!kept.length) { kept = [[YMIN, YMAX, 1]]; total = 1; }
    var acc = 0;
    for (i = 0; i < kept.length; i++) {
      var f = kept[i][2] / total;
      SCALE.push({ a: kept[i][0], b: kept[i][1], f0: acc, f1: acc + f });
      acc += f;
    }
    SCALE[SCALE.length - 1].f1 = 1;
  }

  function frac(y) {
    if (y <= SCALE[0].a) return 0;
    if (y >= SCALE[SCALE.length - 1].b) return 1;
    for (var i = 0; i < SCALE.length; i++) {
      var s = SCALE[i];
      if (y >= s.a && y <= s.b) return s.f0 + ((y - s.a) / (s.b - s.a)) * (s.f1 - s.f0);
    }
    return 1;
  }

  function unfrac(f) {
    f = clamp(f, 0, 1);
    for (var i = 0; i < SCALE.length; i++) {
      var s = SCALE[i];
      if (f >= s.f0 && f <= s.f1) {
        var span = s.f1 - s.f0;
        return s.a + (span ? (f - s.f0) / span : 0) * (s.b - s.a);
      }
    }
    return YMAX;
  }

  function X(y) { return GUTTER + frac(y) * plotW; }
  function invX(x) { return unfrac((x - GUTTER) / plotW); }

  // ------------------------------------------------------------------ load

  function loadAll() {
    var params = new URLSearchParams(location.search);
    /* `?fixture=1` is the 14-card set every earlier check is written against
       and it is deliberately frozen. `?fixture=deep` is the populated future —
       30 cards, 45 candidates in five domains, 20 predicted ends — which is
       what the density, chain and termination work is verified against. */
    var fixtureKind = params.get('fixture');
    var useFixture = !!fixtureKind && fixtureKind !== '0';
    var base = './data/';
    if (fixtureKind === 'deep') base = './fixture/deep/';
    else if (useFixture) base = './fixture/';

    if (location.protocol === 'file:') {
      banner('This page reads JSON with <code>fetch()</code>, which browsers block on ' +
        '<code>file://</code>. Serve the directory over HTTP — e.g. ' +
        '<code>python3 -m http.server</code> from <code>site/</code> — then open ' +
        '<code>/atlas/?fixture=1</code>.');
    }

    var jobs = FILES.map(function (name) {
      return fetch(base + name + '.json', { cache: 'no-store' })
        .then(function (r) {
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        })
        .then(function (j) { D[name] = j; })
        .catch(function (e) { D[name] = null; missing[name] = String(e.message || e); });
    });

    return Promise.all(jobs).then(function () {
      // shape guards — a malformed file is treated exactly like a missing one
      ['machines', 'couplings', 'tensions', 'movers', 'series', 'briefs', 'ledger',
        'emergence', 'terminations']
        .forEach(function (k) {
          if (D[k] && !Array.isArray(D[k])) { D[k] = null; missing[k] = 'not an array'; }
        });
      if (D.meta && typeof D.meta !== 'object') { D.meta = null; missing.meta = 'not an object'; }

      if (D.meta) {
        YMIN = num(D.meta.year_min, 1200);
        YMAX = num(D.meta.year_max, 2400);
        var g = String(D.meta.generated || '');
        var gy = parseInt(g.slice(0, 4), 10);
        if (isFinite(gy) && gy > 1900 && gy < 2400) PRESENT = gy;
      }
      if (YMAX <= YMIN) { YMIN = 1200; YMAX = 2400; }
      PRESENT = clamp(PRESENT, YMIN, YMAX);
      buildScale();

      byId = Object.create(null);
      (D.machines || []).forEach(function (m) { if (m && m.id) byId[m.id] = m; });

      buildFormationIndex();
      buildTerminationIndex();
      applyURLParams(params);

      chromeLine(useFixture, fixtureKind);
    });
  }

  /* `formed_on` is the only edge in this data set that reaches out of the
     surveyed map and into the prophecy zone — and, when it names another
     candidate, from one claim to the next. Both directions are indexed: a
     selection has to light its ancestry *and* what it goes on to carry. */
  function buildFormationIndex() {
    formParents = Object.create(null);
    formChildren = Object.create(null);
    (Array.isArray(D.emergence) ? D.emergence : []).forEach(function (c) {
      if (!c || !c.id || !Array.isArray(c.formed_on) || !c.formed_on.length) return;
      var ps = c.formed_on.filter(function (p) { return p && p !== c.id; });
      if (!ps.length) return;
      formParents[c.id] = ps;
      ps.forEach(function (p) {
        (formChildren[p] || (formChildren[p] = [])).push(c.id);
      });
    });
  }

  /* One machine, one predicted end. A second seal against the same card would
     be two contradictory claims drawn on one bar; the first by the exporter's
     ordering wins and the rest are left in the record but off the map. */
  function buildTerminationIndex() {
    termBy = Object.create(null);
    (Array.isArray(D.terminations) ? D.terminations : []).forEach(function (t) {
      if (!t || !t.target || typeof t.opens !== 'number' || !isFinite(t.opens)) return;
      if (!termBy[t.target]) termBy[t.target] = t;
    });
  }

  /* A predicted end is only drawable against a machine that is still running:
     a card with a declared close already has an end on the record, and the
     record wins. */
  function terminationFor(m) {
    if (!m || !m.id) return null;
    if (m.t1 !== null && m.t1 !== undefined) return null;
    return termBy[m.id] || null;
  }

  // ------------------------------------------------------------ URL state

  /* Atlas view state ↔ URL query params (plan §18.2):
       y        scrub year                         (legacy alias: year)
       sel      selected machine id
       layers   comma list of active toggles, of {tensions,horizons,panel};
                omitted entirely when it equals the default (all three on)
       grammar  ontological path grammar id (plan §16.2) — opaque string,
                grammars are data, not a fixed enum
       nodes    comma list of bound node ids, in traversal order
     `?fixture=1` is untouched by any of this — it keeps working exactly as
     before and is carried forward verbatim by the serializer. */
  function applyURLParams(params) {
    var qy = parseInt(params.get('y'), 10);
    if (!isFinite(qy)) qy = parseInt(params.get('year'), 10);
    year = isFinite(qy) ? clamp(qy, YMIN, YMAX) : clamp(1650, YMIN, YMAX);

    var layersParam = params.get('layers');
    if (layersParam !== null) {
      var active = layersParam.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
      showTensions = active.indexOf('tensions') >= 0;
      showHorizons = active.indexOf('horizons') >= 0;
      showPanel = active.indexOf('panel') >= 0;
      showChains = active.indexOf('chains') >= 0;
    }

    pendingSelect = params.get('sel') || null;
    askOpen = params.get('ask') === '1';

    var grammar = params.get('grammar');
    var nodesParam = params.get('nodes');
    if (grammar && nodesParam) {
      var ids = nodesParam.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
      if (ids.length) constellation = { grammar: grammar, nodes: ids };
    }
  }

  function setToggleBtn(id, on) {
    var b = $(id);
    if (!b) return;
    b.classList.toggle('is-on', on);
    b.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  /* Reconcile toggle-button chrome with whatever `layers` supplied — must
     run before the first `fit()` so `measure()` sees the right panel
     visibility (it reads #stage's layout, which .no-panel changes). */
  function syncToggleUI() {
    setToggleBtn('tgl-tensions', showTensions);
    setToggleBtn('tgl-horizons', showHorizons);
    setToggleBtn('tgl-chains', showChains);
    setToggleBtn('tgl-panel', showPanel);
    setToggleBtn('tgl-ask', askOpen);
    $('stage').classList.toggle('no-panel', !showPanel);
    $('stage').classList.toggle('has-ask', askOpen);
    var askHost = $('ask');
    if (askHost) askHost.hidden = !askOpen;
  }

  function serializeState() {
    var sp = new URLSearchParams();
    var cur = new URLSearchParams(location.search);
    if (cur.get('fixture')) sp.set('fixture', cur.get('fixture'));
    sp.set('y', String(Math.round(year)));
    if (selected) sp.set('sel', selected);
    if (!(showTensions && showHorizons && showPanel && showChains)) {
      var active = [];
      if (showTensions) active.push('tensions');
      if (showHorizons) active.push('horizons');
      if (showChains) active.push('chains');
      if (showPanel) active.push('panel');
      sp.set('layers', active.join(','));
    }
    if (constellation && constellation.nodes && constellation.nodes.length) {
      sp.set('grammar', constellation.grammar);
      sp.set('nodes', constellation.nodes.join(','));
    }
    if (cur.get('mockask')) sp.set('mockask', cur.get('mockask'));
    if (askOpen) sp.set('ask', '1');
    return sp;
  }

  function viewURL() {
    var qs = serializeState().toString();
    return location.pathname + (qs ? '?' + qs : '');
  }

  function updateURLNow() {
    var url = viewURL();
    if (url !== (location.pathname + location.search)) {
      history.replaceState(null, '', url);
    }
  }

  /* Debounced: setYear() fires on every scrub-drag tick and every Walk step
     (~60ms), so a naive replaceState-per-change would spam session history
     updates. The trailing 350ms means Walk settles the URL once it stops
     rather than continuously — the map itself is always live either way. */
  function scheduleURLUpdate() {
    clearTimeout(urlUpdateTimer);
    urlUpdateTimer = setTimeout(updateURLNow, 350);
  }

  function banner(html) {
    var b = $('banner');
    b.innerHTML = html;
    b.hidden = false;
  }

  function chromeLine(useFixture, fixtureKind) {
    var bits = [];
    if (D.meta) {
      if (D.meta.corpus_cards !== undefined && D.meta.corpus_cards !== null) bits.push(D.meta.corpus_cards + ' cards');
      if (D.meta.generated) bits.push(D.meta.generated);
    }
    bits.push(YMIN + '–' + YMAX);
    if (useFixture) bits.push(fixtureKind === 'deep' ? 'FIXTURE · deep' : 'FIXTURE');
    $('corpus-line').textContent = bits.join('  ·  ');
  }

  // ------------------------------------------------------------ layer chips

  function renderLayerStatus() {
    var host = $('layer-status');
    clear(host);
    var miss = FILES.filter(function (f) { return missing[f]; });
    if (!miss.length) {
      var ok = document.createElement('span');
      ok.className = 'lchip';
      ok.textContent = FILES.length + ' layers loaded';
      host.appendChild(ok);
      return;
    }
    miss.forEach(function (f) {
      var c = document.createElement('span');
      c.className = 'lchip lchip--missing';
      c.textContent = f + '.json — not exported yet';
      c.title = f + '.json: ' + missing[f];
      host.appendChild(c);
    });
  }

  // ------------------------------------------------------------- life state

  function startYear(m) {
    var e = num(m.emerge, null);
    var t0 = num(m.t0, null);
    if (e === null) return t0;
    if (t0 === null) return e;
    return Math.min(e, t0);
  }

  function stateOf(m, y) {
    var s = startYear(m);
    if (s === null) return 'alive';
    if (y < s) return 'unborn';
    if (m.t0 !== null && m.t0 !== undefined && y < m.t0) return 'gestating';
    if (m.t1 !== null && m.t1 !== undefined && y > m.t1) return 'dead';
    return 'alive';
  }

  // ---------------------------------------------------------------- layout

  function measure() {
    var host = $('mapscroll');
    availW = Math.max(320, host.clientWidth || 810);
    mapW = Math.max(MIN_MAP_W, availW);
    GUTTER = window.innerWidth < 620 ? 58 : 92;
    document.documentElement.style.setProperty('--gutter', GUTTER + 'px');
    plotW = Math.max(160, mapW - GUTTER - PAD_R);
  }

  function labelW(m) {
    return Math.min(String(m.name || m.id || '').length, 34) * 4.5 + 12;
  }

  function geomOf(m) {
    var t0 = num(m.t0, num(m.emerge, YMIN));
    var s = num(startYear(m), t0);
    var xs = X(clamp(t0, YMIN, YMAX));
    var xLead = X(clamp(s, YMIN, YMAX));
    var right = GUTTER + plotW;
    var xe;
    if (m.t1 !== null && m.t1 !== undefined) {
      xe = X(clamp(m.t1, YMIN, YMAX));
    } else {
      xe = Math.max(X(clamp(Math.max(PRESENT, t0), YMIN, YMAX)), xs + 9);
    }
    xe = clamp(xe, xs + 2, right);
    return {
      xLead: xLead, xs: xs, xe: xe,
      open: (m.t1 === null || m.t1 === undefined) ? right : null,
      w: Math.max(2, xe - xs)
    };
  }

  function packLane(list) {
    var rowEnds = [];
    list.sort(function (a, b) {
      var sa = num(startYear(a), 0), sb = num(startYear(b), 0);
      if (sa !== sb) return sa - sb;
      return String(a.id).localeCompare(String(b.id));
    });
    list.forEach(function (m) {
      var g = geomOf(m);
      m._g = g;
      var left = g.xLead - 3;
      var right = g.xe + labelW(m);
      var r = -1;
      for (var i = 0; i < rowEnds.length; i++) {
        if (rowEnds[i] <= left) { r = i; break; }
      }
      if (r < 0) { rowEnds.push(right); r = rowEnds.length - 1; }
      else rowEnds[r] = right;
      m._row = r;
    });
    return Math.max(1, rowEnds.length);
  }

  function laneContentH(L) {
    return (L.contentH !== undefined) ? L.contentH : L.rows * ROW_H;
  }

  function tickYears() {
    var out = [];
    for (var i = 0; i < SCALE.length; i++) { out.push(SCALE[i].a); }
    out.push(SCALE[SCALE.length - 1].b);
    /* The future gets ticks at the same cadence as the past, or a reader who
       walks past 2200 has nothing to fix a year against. Crowded ones drop
       themselves — placeLabel refuses anything inside its neighbour's gap. */
    var extra = [-2000, -1000, 0, 500, 1000,
      1300, 1400, 1600, 1750, 1800, 1900,
      2100, 2150, 2250, 2300, 2350, 2400, 2450, 2500];
    extra.forEach(function (y) { if (y > YMIN && y < YMAX && out.indexOf(y) < 0) out.push(y); });
    out.sort(function (a, b) { return a - b; });
    return out;
  }

  // -------------------------------------------------------------- draw map

  function drawMap() {
    var svg = $('map');
    clear(svg);
    measure();

    if (!D.machines || !D.machines.length) {
      svg.setAttribute('viewBox', '0 0 ' + mapW + ' 120');
      svg.setAttribute('width', r2(mapW));
      svg.setAttribute('height', 120);
      svg.appendChild(S('text', {
        class: 'map-empty', x: GUTTER, y: 60
      }, missing.machines
        ? 'machines.json — not exported yet. The map has nothing to draw; other layers still load.'
        : 'machines.json is empty.'));
      lanes = [];
      bars = Object.create(null);
      return;
    }

    // --- group into era lanes and pack rows
    lanes = ERAS.map(function (e) {
      var list = D.machines.filter(function (m) { return m && m.era === e.key; });
      return { key: e.key, name: e.name, sub: e.sub, list: list, rows: list.length ? packLane(list) : 1 };
    });
    var orphans = D.machines.filter(function (m) {
      return m && ERAS.every(function (e) { return e.key !== m.era; });
    });
    if (orphans.length) {
      lanes.push({ key: 'XX', name: 'unclassified', sub: '—', list: orphans, rows: packLane(orphans) });
    }

    /* The prophecy zone gets a lane of its own rather than a home inside an
       era lane. Nothing here has been surveyed into an era yet — that is the
       claim, and a lane labelled "??" says it more honestly than a guess.
       Inside it, one sub-lane per declared domain, each row-packed: forty-five
       claims stacked one-per-row is a list, not a map. */
    var cands = candidates();
    if (cands.length) {
      var groups = groupCandidates(cands);
      var labelled = groups.length > 1 || !!groups[0].domain;
      var gy = 0;
      groups.forEach(function (G) {
        G.rows = packCandidates(G.list);
        G.dy = gy + (labelled ? SUB_TOP : 0);
        gy = G.dy + G.rows * CAND_ROW_H;
      });
      lanes.push({
        key: 'PZ', mark: '??', name: 'Prophecy zone', sub: 'predicted emergence',
        list: [], cands: cands, groups: groups, labelled: labelled,
        rows: 1, contentH: gy,
        countLabel: cands.length + (cands.length === 1 ? ' candidate' : ' candidates') +
          (labelled ? ' · ' + groups.length + (groups.length === 1 ? ' domain' : ' domains') : '')
      });
    }

    var total = 0;
    lanes.forEach(function (L) { total += LANE_TOP + laneContentH(L) + LANE_BOT; });

    var avail = $('mapscroll').clientHeight || 0;
    var slack = Math.max(0, avail - total - 2);
    var perLane = lanes.length ? slack / lanes.length : 0;

    var y = 0;
    lanes.forEach(function (L) {
      L.y0 = y;
      L.h = LANE_TOP + laneContentH(L) + LANE_BOT + perLane;
      y += L.h;
    });
    var H = Math.max(120, y);

    svg.setAttribute('viewBox', '0 0 ' + mapW + ' ' + r2(H));
    svg.setAttribute('width', r2(mapW));
    svg.setAttribute('height', r2(H));

    // --- defs: coupling arrowheads + the future-region hatch pattern.
    // The pattern is defined once here and referenced by id from both this
    // svg and #axis's — a fragment url(#id) resolves against the whole HTML
    // document, not just the svg root it's written in.
    var defs = S('defs', null, [
      S('marker', {
        id: 'ah', viewBox: '0 0 8 8', refX: 7.5, refY: 4,
        markerWidth: 7, markerHeight: 7, orient: 'auto', markerUnits: 'userSpaceOnUse'
      }, S('path', { class: 'ah', d: 'M0 0L8 4L0 8Z' })),
      S('marker', {
        id: 'ahx', viewBox: '0 0 8 8', refX: 7.5, refY: 4,
        markerWidth: 8, markerHeight: 8, orient: 'auto', markerUnits: 'userSpaceOnUse'
      }, S('path', { class: 'ah ah--x', d: 'M0 0L8 4L0 8Z' })),
      // formation arrowhead: hollow, because what it points at has not happened
      S('marker', {
        id: 'ahf', viewBox: '0 0 9 9', refX: 8, refY: 4.5,
        markerWidth: 8, markerHeight: 8, orient: 'auto', markerUnits: 'userSpaceOnUse'
      }, S('path', { class: 'ah ah--f', d: 'M0.8 0.8L8 4.5L0.8 8.2Z' })),
      S('pattern', {
        id: 'future-hatch-pattern', width: 7, height: 7,
        patternUnits: 'userSpaceOnUse', patternTransform: 'rotate(45)'
      }, S('line', { class: 'future-hatch-line', x1: 0, y1: 0, x2: 0, y2: 7 }))
    ]);
    svg.appendChild(defs);

    var gLanes = S('g', { class: 'g-lanes' });
    var gGrid = S('g', { class: 'g-grid' });
    var gFuture = S('g', { id: 'g-future' });
    var gHorizon = S('g', { id: 'g-horizons' });
    var gBars = S('g', { class: 'g-bars' });
    var gForm = S('g', { id: 'g-formation' });
    var gCands = S('g', { id: 'g-cands' });
    var gTension = S('g', { id: 'g-tensions' });
    var gCoup = S('g', { id: 'g-couplings' });
    var gConst = S('g', { id: 'g-constellation' });
    var gPlay = S('g', { id: 'g-play' });
    // formation arcs sit above the bars they leave and below the pins they
    // arrive at, so a chain never covers the diamond that anchors it
    [gLanes, gGrid, gFuture, gHorizon, gBars, gForm, gCands, gTension, gCoup, gConst, gPlay]
      .forEach(function (g) { svg.appendChild(g); });

    // --- lane bands + labels
    lanes.forEach(function (L, i) {
      if (i % 2 === 0) {
        gLanes.appendChild(S('rect', { class: 'lane-band', x: 0, y: r2(L.y0), width: mapW, height: r2(L.h) }));
      }
      if (i > 0) {
        gLanes.appendChild(S('line', {
          class: 'lane-rule', x1: 0, y1: r2(L.y0) + 0.5, x2: mapW, y2: r2(L.y0) + 0.5
        }));
      }
      gLanes.appendChild(S('text', {
        class: 'lane-lab lane-lab--' + L.key, x: 10, y: r2(L.y0) + 15
      }, L.mark || L.key));
      gLanes.appendChild(S('text', { class: 'lane-sub', x: 34, y: r2(L.y0) + 15 }, L.name + ' · ' + L.sub));
      gLanes.appendChild(S('text', { class: 'lane-count', x: 10, y: r2(L.y0) + 27 },
        L.countLabel || (L.list.length + ' cards')));
    });

    // --- year grid
    var ticks = tickYears();
    var majors = SCALE.map(function (s) { return s.a; }).concat([SCALE[SCALE.length - 1].b]);
    ticks.forEach(function (ty) {
      var x = r2(X(ty)) + 0.5;
      gGrid.appendChild(S('line', {
        class: 'grid-line' + (majors.indexOf(ty) >= 0 ? ' grid-line--major' : ''),
        x1: x, y1: 0, x2: x, y2: r2(H)
      }));
    });
    if (PRESENT > YMIN && PRESENT < YMAX) {
      gGrid.appendChild(S('line', {
        class: 'now-line', x1: r2(X(PRESENT)) + 0.5, y1: 0, x2: r2(X(PRESENT)) + 0.5, y2: r2(H)
      }));
    }

    // --- future region: unsurveyed territory past meta.generated (§18.3)
    drawFutureRegion(gFuture, H);

    // --- ledger horizon lines
    drawHorizons(gHorizon, H);

    // --- life-bars
    bars = Object.create(null);
    lanes.forEach(function (L) {
      L.list.forEach(function (m) {
        var g = m._g || geomOf(m);
        var cy = L.y0 + LANE_TOP + m._row * ROW_H + ROW_H / 2;
        var w = num(m.weight, 0.3);
        var bh = 2.4 + 6 * clamp(w, 0, 1);
        var right = GUTTER + plotW;

        var node = S('g', {
          class: 'm m--' + (m.era || 'XX'),
          'data-id': m.id,
          tabindex: 0,
          role: 'button',
          'aria-label': (m.name || m.id) + ', ' + (m.era || '?') + ', ' + windowText(m)
        });

        node.appendChild(S('rect', {
          class: 'm-hit',
          x: r2(Math.min(g.xLead, g.xs) - 4),
          y: r2(cy - ROW_H / 2),
          width: r2(Math.max(10, (g.open || g.xe) + labelW(m) - Math.min(g.xLead, g.xs) + 8)),
          height: ROW_H
        }));

        if (g.xLead < g.xs - 1) {
          node.appendChild(S('line', {
            class: 'm-lead', x1: r2(g.xLead), y1: r2(cy), x2: r2(g.xs), y2: r2(cy)
          }));
        }
        /* A predicted end shortens the open tail and puts a mode glyph where
           the claim says the machine stops. The tail keeps its own dash (no
           declared end); the window past it gets a sparser one and a bracket,
           because "we have no end for this" and "the ledger claims it ends
           here" are different statements and must not share a line style. */
        var term = terminationFor(m);
        var xTo = null, xTc = null;
        if (term && g.open !== null) {
          xTo = clamp(X(clamp(term.opens, YMIN, YMAX)), g.xe, right);
          xTc = (term.closes === null || term.closes === undefined)
            ? xTo
            : clamp(X(clamp(term.closes, YMIN, YMAX)), xTo, right);
        }
        var tailEnd = (xTo !== null) ? xTo : (g.open !== null ? Math.min(g.open, right) : null);

        if (tailEnd !== null && tailEnd > g.xe + 1) {
          node.appendChild(S('line', {
            class: 'm-open', x1: r2(g.xe), y1: r2(cy), x2: r2(tailEnd), y2: r2(cy)
          }));
        }
        if (xTo !== null) {
          node.appendChild(S('line', {
            class: 'm-term-open', x1: r2(xTo), y1: r2(cy - 3.6), x2: r2(xTo), y2: r2(cy + 3.6)
          }));
          if (xTc > xTo + 1) {
            node.appendChild(S('line', {
              class: 'm-term', x1: r2(xTo), y1: r2(cy), x2: r2(xTc), y2: r2(cy)
            }));
          }
          node.appendChild(termGlyph(term.mode, xTc, cy));
        }
        node.appendChild(S('rect', {
          class: 'm-bar', x: r2(g.xs), y: r2(cy - bh / 2), width: r2(g.w), height: r2(bh)
        }));
        if (m.place) {
          node.appendChild(S('rect', {
            class: 'm-place', x: r2(g.xs - 4.5), y: r2(cy - 3.5), width: 7, height: 7
          }));
        }

        var lx = g.xe + 5, anchor = 'start';
        if (lx + labelW(m) > right) { lx = g.xs - 5; anchor = 'end'; }
        node.appendChild(S('text', {
          class: 'm-lab halo', x: r2(lx), y: r2(cy + 3), 'text-anchor': anchor
        }, truncate(m.name || m.id, 34)));

        if (term) {
          node.setAttribute('aria-label', node.getAttribute('aria-label') +
            ', predicted end ' + term.opens +
            (term.closes ? '–' + term.closes : ' onward') +
            (term.mode ? ' by ' + term.mode : '') + ', claimed not recorded');
        }

        gBars.appendChild(node);
        bars[m.id] = {
          node: node, cy: cy, bh: bh, xs: g.xs, xe: g.xe,
          xRight: (xTc !== null) ? xTc
            : (g.open !== null ? Math.min(g.open, right) : g.xe),
          era: m.era, m: m, term: term || null
        };
      });
    });

    // --- emergence candidates (the prophecy zone's only inhabitants)
    lanes.forEach(function (L) {
      if (!L.groups) return;
      L.groups.forEach(function (G, gi) {
        var top = L.y0 + LANE_TOP + G.dy;
        if (L.labelled) {
          if (gi > 0) {
            gCands.appendChild(S('line', {
              class: 'sub-rule', x1: 0, y1: r2(top - SUB_TOP + 2) + 0.5,
              x2: mapW, y2: r2(top - SUB_TOP + 2) + 0.5
            }));
          }
          gCands.appendChild(S('text', {
            class: 'dom-lab', x: 22, y: r2(top - 3)
          }, G.domain || 'unattributed'));
          gCands.appendChild(S('text', {
            class: 'dom-count', x: mapW - 6, y: r2(top - 3), 'text-anchor': 'end'
          }, G.list.length));
        }
        G.list.forEach(function (c) {
          drawCandidate(gCands, c, top + c._crow * CAND_ROW_H + CAND_ROW_H / 2);
        });
      });
    });

    // --- playhead
    gPlay.appendChild(S('line', { class: 'play-line', id: 'play-line', x1: 0, y1: 0, x2: 0, y2: r2(H) }));
  }

  // ------------------------------------------------- emergence candidates

  /* Nothing in the corpus starts after the generation year — a Machine Card
     documents a machine that exists — so walking into the future used to show
     persistence and never arrival. These are the ledger's dated claims, drawn
     in the grammar the map already uses for "predicted": dashed, hollow, and
     never the solid bar of a surveyed machine. */
  function candidates() {
    var list = D.emergence;
    if (!Array.isArray(list)) return [];
    return list.filter(function (c) {
      return c && c.id && typeof c.year === 'number' && isFinite(c.year);
    }).slice().sort(function (a, b) {
      return (a.year - b.year) || String(a.id).localeCompare(String(b.id));
    });
  }

  function candLabel(c) {
    return c.label || shortName(c.target || c.id);
  }

  function candDomain(c) {
    return (c && DOMAINS.indexOf(c.domain) >= 0) ? c.domain : '';
  }

  function groupCandidates(cands) {
    var byDom = Object.create(null);
    cands.forEach(function (c) {
      var d = candDomain(c);
      (byDom[d] || (byDom[d] = [])).push(c);
    });
    var keys = DOMAINS.filter(function (d) { return byDom[d]; });
    if (byDom['']) keys.push('');       // unattributed reads last, never first
    return keys.map(function (d) { return { domain: d, list: byDom[d] }; });
  }

  /* A candidate's extent, and where its name goes.
     One rule decides the label: it is written away from the mark's open side.
     A seal that names `closes_by` has no open side — the claim is a bounded
     window — so the name sits over it, reading rightward from the pin the way
     the years do. A seal that names none runs open to the edge, and the name
     goes left, on the surveyed side, or it would be truncated to a stub. */
  function candGeom(c) {
    var right = GUTTER + plotW;
    var x = X(clamp(c.year, YMIN, YMAX));
    var closes = num(c.closes, null);
    var xc = (closes !== null && closes > c.year)
      ? clamp(X(clamp(closes, YMIN, YMAX)), x + 7, right)
      : null;
    var text = truncate(candLabel(c), 34);
    var lw = labelW({ name: text });

    if (xc === null) {
      var hitL = x - 8 - lw;
      var lx = x - 8, anchor = 'end';
      if (hitL < GUTTER - 2 && right - x > lw + 14) {
        lx = x + 8; anchor = 'start'; hitL = x - 7;
      } else if (hitL < 2) {
        hitL = 2;
      }
      return { x: x, xc: null, bounded: false, text: text,
        lx: lx, anchor: anchor, left: hitL, right: right, sameLine: true };
    }

    var lx2 = x - 1, anchor2 = 'start';
    var ext = Math.max(xc, x + lw);
    if (ext > right) { anchor2 = 'end'; lx2 = right; ext = right; }
    return {
      x: x, xc: xc, bounded: true, text: text,
      lx: lx2, anchor: anchor2,
      left: Math.min(x - 5, anchor2 === 'end' ? right - lw : x - 1),
      right: ext, sameLine: false
    };
  }

  /* Row-packing inside a domain sub-lane. Forty-five open-ended tails could
     never share a row — they all end at the same right edge — which is why the
     old one-per-row layout was the only option. A bounded window ends where the
     claim ends, and bounded marks pack. */
  function packCandidates(list) {
    var rowEnds = [];
    list.forEach(function (c) {
      var g = candGeom(c);
      c._cg = g;
      var r = -1;
      for (var i = 0; i < rowEnds.length; i++) {
        if (rowEnds[i] <= g.left - 6) { r = i; break; }
      }
      if (r < 0) { rowEnds.push(g.right); r = rowEnds.length - 1; }
      else rowEnds[r] = g.right;
      c._crow = r;
    });
    return Math.max(1, rowEnds.length);
  }

  function candWindowText(c) {
    var closes = num(c.closes, null);
    return c.year + (closes !== null ? '–' + closes : ' onward');
  }

  function drawCandidate(g, c, cy) {
    var cg = c._cg || candGeom(c);
    var right = GUTTER + plotW;
    var ly = cg.sameLine ? (cy + 3) : (cy - 4);
    var my = cg.sameLine ? cy : (cy + 4);

    var node = S('g', {
      class: 'cand',
      'data-id': c.id,
      tabindex: 0,
      role: 'button',
      'aria-label': candLabel(c) + ', predicted emergence ' + candWindowText(c) +
        (c.domain ? ', ' + c.domain : '') + ', ' +
        (c.provenance === 'brief' ? 'from a ledger brief' : 'sealed in the ledger') +
        ', not a surveyed machine'
    });

    node.appendChild(S('rect', {
      class: 'm-hit',
      x: r2(cg.left - 4), y: r2(cy - CAND_ROW_H / 2),
      width: r2(Math.max(16, cg.right - cg.left + 12)), height: CAND_ROW_H
    }));

    if (cg.bounded) {
      // the window in which the claim says it may form — and where it shuts
      node.appendChild(S('line', {
        class: 'cand-win', x1: r2(cg.x), y1: r2(my), x2: r2(cg.xc), y2: r2(my)
      }));
      node.appendChild(S('line', {
        class: 'cand-shut', x1: r2(cg.xc), y1: r2(my - 4), x2: r2(cg.xc), y2: r2(my + 4)
      }));
    } else {
      // no closing year on the seal: the claim says "from this year on" and
      // names no end, so the map must not draw one
      node.appendChild(S('line', {
        class: 'cand-tail', x1: r2(cg.x), y1: r2(my), x2: r2(right), y2: r2(my)
      }));
    }
    node.appendChild(S('path', {
      class: 'cand-pin',
      d: 'M' + r2(cg.x) + ' ' + r2(my - 4.4) + 'L' + r2(cg.x + 4.4) + ' ' + r2(my) +
         'L' + r2(cg.x) + ' ' + r2(my + 4.4) + 'L' + r2(cg.x - 4.4) + ' ' + r2(my) + 'Z'
    }));
    node.appendChild(S('text', {
      class: 'cand-lab halo', x: r2(cg.lx), y: r2(ly), 'text-anchor': cg.anchor
    }, cg.text));

    g.appendChild(node);
    bars[c.id] = {
      node: node, cy: my, bh: 6, xs: cg.x,
      xe: cg.bounded ? cg.xc : right,
      xRight: cg.bounded ? cg.xc : right,
      era: 'PZ', cand: c
    };
  }

  function candidateOf(id) {
    var rec = id ? bars[id] : null;
    return (rec && rec.cand) ? rec.cand : null;
  }

  function paintCandidates() {
    var arrived = 0, total = 0;
    var constNodes = highlightSet();
    candidates().forEach(function (c) {
      total++;
      var rec = bars[c.id];
      var here = year >= c.year;
      var closes = num(c.closes, null);
      if (here) arrived++;
      if (!rec) return;
      var cls = 'cand cand--' + (c.provenance === 'brief' ? 'brief' : 'sealed') +
        (here ? ' cand--here' : ' cand--ahead');
      // a candidate the walk has just reached is worth a beat of emphasis
      if (here && year - c.year <= 15) cls += ' cand--fresh';
      // …and one whose window has run out is worth saying so: the claim named
      // a closing year and the walk is past it. That is a fact about the claim,
      // not a verdict on the world, so it recedes rather than changing kind.
      if (closes !== null && year > closes) cls += ' cand--shut';
      if (hovered === c.id) cls += ' cand--hot';
      if (selected === c.id) cls += ' cand--sel';
      if (constNodes) cls += constNodes[c.id] ? ' m--consel' : ' m--constdim';
      rec.node.setAttribute('class', cls);
    });

    var lab = $('future-lab-text');
    if (lab) {
      lab.textContent = total
        ? 'unsurveyed — the prophecy zone · ' + arrived + ' of ' + total + ' candidates reached'
        : 'unsurveyed — the prophecy zone';
    }
    /* The prophecy lane is the last of four and on a 352-card map it is a long
       scroll down — a reader walking into the future would miss every arrival.
       The readout carries the count where the year already is. */
    var wrap = $('pred-wrap'), n = $('n-pred');
    if (wrap) wrap.hidden = !total;
    if (n && total) n.textContent = arrived + ' / ' + total;
  }

  /* The second counter the populated future needs: how many machines still
     running at this year stand inside a window the ledger says they end in.
     Deliberately *not* a life-state — nothing here dims a bar or greys a
     label, because that is the styling the map reserves for the record. */
  function paintTerminations() {
    var open = 0, total = 0;
    (Array.isArray(D.terminations) ? D.terminations : []).forEach(function (t) {
      if (!t || !t.target) return;
      var m = byId[t.target];
      if (!terminationFor(m)) return;
      total++;
      if (year >= t.opens) open++;
    });
    var wrap = $('close-wrap'), n = $('n-close');
    if (wrap) wrap.hidden = !total;
    if (n && total) n.textContent = open + ' / ' + total;
  }

  // --------------------------------------------------------- mode glyphs

  /* Four ends, four shapes — never four hues. The same discipline the tension
     phases hold themselves to: the mark has to survive greyscale, and a reader
     has to be able to tell a machine that dissolved from one that broke. All
     of them are hollow, because filled is what this map means by recorded. */
  function termGlyph(mode, x, y) {
    x = r2(x); y = r2(y);
    var c = 'tmark tmark--' + (MODES.indexOf(mode) >= 0 ? mode : 'unnamed');
    if (mode === 'sublimation') {
      // two chevrons rising: the function leaves the plane it was drawn on
      return S('path', { class: c, d:
        'M' + (x - 4) + ' ' + (y + 1.4) + 'L' + x + ' ' + (y - 3) + 'L' + (x + 4) + ' ' + (y + 1.4) +
        'M' + (x - 4) + ' ' + (y + 5.4) + 'L' + x + ' ' + (y + 1) + 'L' + (x + 4) + ' ' + (y + 5.4) });
    }
    if (mode === 'zombie') {
      // an outline with nothing in it
      return S('rect', { class: c, x: r2(x - 3.4), y: r2(y - 3.4), width: 6.8, height: 6.8 });
    }
    if (mode === 'succession') {
      // a stop, then a chevron pointing at whatever inherits
      return S('path', { class: c, d:
        'M' + (x - 4.2) + ' ' + (y - 4) + 'L' + (x - 4.2) + ' ' + (y + 4) +
        'M' + (x - 1) + ' ' + (y - 3.6) + 'L' + (x + 3.6) + ' ' + y + 'L' + (x - 1) + ' ' + (y + 3.6) });
    }
    if (mode === 'rupture') {
      return S('path', { class: c, d:
        'M' + (x - 3.6) + ' ' + (y - 3.6) + 'L' + (x + 3.6) + ' ' + (y + 3.6) +
        'M' + (x + 3.6) + ' ' + (y - 3.6) + 'L' + (x - 3.6) + ' ' + (y + 3.6) });
    }
    // no mode on the seal — a bare stop, and the panel says the mode is absent
    return S('path', { class: c, d: 'M' + x + ' ' + (y - 4) + 'L' + x + ' ' + (y + 4) });
  }

  function termGlyphMarkup(mode) {
    var d;
    if (mode === 'sublimation') d = '<path class="tmark tmark--sublimation" d="M2 7.4L6 3L10 7.4M2 11.4L6 7L10 11.4"/>';
    else if (mode === 'zombie') d = '<rect class="tmark tmark--zombie" x="2.6" y="2.6" width="6.8" height="6.8"/>';
    else if (mode === 'succession') d = '<path class="tmark tmark--succession" d="M1.8 2L1.8 10M5 2.4L9.6 6L5 9.6"/>';
    else if (mode === 'rupture') d = '<path class="tmark tmark--rupture" d="M2.4 2.4L9.6 9.6M9.6 2.4L2.4 9.6"/>';
    else d = '<path class="tmark tmark--unnamed" d="M6 2L6 10"/>';
    return '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">' + d + '</svg>';
  }

  // ------------------------------------------------------ formation chains

  /* `formed_on` is the one edge that grows: a claim standing on machines that
     exist, or on claims that do not yet. An arc is drawn only once the walk has
     reached the candidate at its head, so walking forward *builds* the chains
     root to leaf instead of presenting them finished. */
  function formationClosure(id) {
    var set = Object.create(null);
    set[id] = true;
    var s = [id], cur;
    while (s.length) {
      cur = s.pop();
      (formParents[cur] || []).forEach(function (p) {
        if (!set[p]) { set[p] = true; s.push(p); }
      });
    }
    s = [id];
    while (s.length) {
      cur = s.pop();
      (formChildren[cur] || []).forEach(function (k) {
        if (!set[k]) { set[k] = true; s.push(k); }
      });
    }
    return set;
  }

  /* A selection lights its own formation ancestry and descendants — but an
     explicit path (a deep link, or an answer's atlas_view) always wins: that
     one was asked for, this one is inferred from where the cursor happens to
     be. */
  function formationFocusSet() {
    if (!selected) return null;
    if (!formParents[selected] && !formChildren[selected]) return null;
    return formationClosure(selected);
  }

  function highlightSet() {
    return constellationSet() || formationFocusSet();
  }

  function formationAnchorable(id) {
    var rec = bars[id];
    if (!rec) return null;
    if (rec.cand) return (year >= rec.cand.year) ? rec : null;
    if (rec.m && stateOf(rec.m, year) === 'unborn') return null;
    return rec;
  }

  function drawFormation() {
    var g = $('g-formation');
    if (!g) return;
    clear(g);
    if (!showChains) return;
    var focus = highlightSet();

    candidates().forEach(function (c) {
      if (year < c.year) return;                    // its chain has not grown here yet
      var b = bars[c.id];
      if (!b) return;
      (formParents[c.id] || []).forEach(function (pid) {
        var a = formationAnchorable(pid);
        if (!a || a === b) return;

        /* The parent is anchored at the year the child forms, not under the
           playhead: the arc's claim is "this was standing when that arrived",
           which is a fixed fact and should not slide as the reader scrubs. */
        var ax = clamp(X(clamp(c.year, YMIN, YMAX)), a.xs, Math.max(a.xs + 2, a.xRight));
        var bx = b.xs;
        var ay = a.cy, by = b.cy;
        var dx = bx - ax, dy = by - ay;
        var len = Math.hypot(dx, dy) || 1;
        var bow = Math.min(52, Math.max(10, len * 0.16));
        var mx = (ax + bx) / 2 + (-dy / len) * bow;
        var my = (ay + by) / 2 + (dx / len) * bow;
        var cls = 'farc';
        if (focus) cls += (focus[c.id] && focus[pid]) ? ' farc--lit' : ' farc--dim';
        g.appendChild(S('path', {
          class: cls, 'marker-end': 'url(#ahf)',
          d: 'M' + r2(ax) + ' ' + r2(ay) + 'Q' + r2(mx) + ' ' + r2(my) + ' ' + r2(bx) + ' ' + r2(by)
        }));
      });
    });
  }

  function windowText(m) {
    var a = (m.t0 === null || m.t0 === undefined) ? '?' : m.t0;
    var b = (m.t1 === null || m.t1 === undefined) ? 'open' : m.t1;
    return a + '–' + b;
  }

  function drawHorizons(g, H) {
    clear(g);
    if (!showHorizons || !D.ledger) return;
    D.ledger.forEach(function (L) {
      var h = num(L.horizon, null);
      if (h === null || h < YMIN || h > YMAX) return;
      var x = r2(X(h)) + 0.5;
      g.appendChild(S('line', { class: 'horizon-line', x1: x, y1: 0, x2: x, y2: r2(H) }));
      g.appendChild(S('text', { class: 'horizon-lab halo', x: x + 3, y: 10 }, String(h)));
    });
  }

  /* Years beyond meta.generated (PRESENT) are unsurveyed — the prophecy
     zone. Style shift only: never crop, never dim ledger pins or horizons,
     both of which are drawn in their own groups on top of this one. */
  function drawFutureRegion(g, H) {
    clear(g);
    if (!(PRESENT > YMIN && PRESENT < YMAX)) return;
    var x0 = r2(X(PRESENT));
    var x1 = r2(GUTTER + plotW);
    if (x1 <= x0) return;
    var w = r2(x1 - x0);
    g.appendChild(S('rect', { class: 'future-tint', x: x0, y: 0, width: w, height: r2(H) }));
    g.appendChild(S('rect', { class: 'future-hatch', x: x0, y: 0, width: w, height: r2(H) }));
    g.appendChild(S('text', {
      class: 'future-lab halo', id: 'future-lab-text', x: x0 + 6, y: 12
    }, 'unsurveyed — the prophecy zone'));
  }

  // ------------------------------------------------------------- draw axis

  function drawAxis() {
    var svg = $('axis');
    clear(svg);
    svg.setAttribute('viewBox', '0 0 ' + mapW + ' ' + AXIS_H);
    svg.setAttribute('width', r2(mapW));
    svg.setAttribute('height', AXIS_H);

    var RULE_Y = 28;

    // future region (§18.3) — drawn first so ticks, the now-line, pins and
    // the playhead all layer on top of it. Same pattern id as #map's defs;
    // url(#id) resolves document-wide, so no need to redefine it here.
    if (PRESENT > YMIN && PRESENT < YMAX) {
      var fx0 = r2(X(PRESENT));
      var fx1 = r2(GUTTER + plotW);
      if (fx1 > fx0) {
        var fw = r2(fx1 - fx0);
        svg.appendChild(S('rect', { class: 'future-tint', x: fx0, y: 0, width: fw, height: AXIS_H }));
        svg.appendChild(S('rect', { class: 'future-hatch', x: fx0, y: 0, width: fw, height: AXIS_H }));
      }
    }

    svg.appendChild(S('line', { class: 'ax-rule', x1: GUTTER, y1: RULE_Y + 0.5, x2: GUTTER + plotW, y2: RULE_Y + 0.5 }));

    var majors = SCALE.map(function (s) { return s.a; }).concat([SCALE[SCALE.length - 1].b]);
    var ticks = tickYears();

    ticks.forEach(function (ty) {
      var isMajor = majors.indexOf(ty) >= 0;
      svg.appendChild(S('line', {
        class: 'ax-tick' + (isMajor ? ' ax-tick--major' : ''),
        x1: r2(X(ty)) + 0.5, y1: RULE_Y, x2: r2(X(ty)) + 0.5, y2: RULE_Y + (isMajor ? 7 : 4)
      }));
    });

    /* Segment boundaries are labelled first and the round years fill in around
       them. Labelling strictly left to right dropped boundaries wherever the
       warp compresses — and the boundaries are the one thing on this axis that
       has to be readable, since they are where the warp changes. */
    var placed = [];
    function placeLabel(ty, isMajor, gap) {
      var x = r2(X(ty)) + 0.5;
      for (var i = 0; i < placed.length; i++) {
        if (Math.abs(placed[i] - x) < gap) return;
      }
      placed.push(x);
      svg.appendChild(S('text', {
        class: 'ax-lab' + (isMajor ? ' ax-lab--major' : ''),
        x: x, y: RULE_Y + 17, 'text-anchor': 'middle'
      }, yearLabel(ty)));
    }
    ticks.forEach(function (ty) { if (majors.indexOf(ty) >= 0) placeLabel(ty, true, 22); });
    ticks.forEach(function (ty) { if (majors.indexOf(ty) < 0) placeLabel(ty, false, 34); });

    if (PRESENT > YMIN && PRESENT < YMAX) {
      svg.appendChild(S('line', {
        class: 'now-line', x1: r2(X(PRESENT)) + 0.5, y1: 20, x2: r2(X(PRESENT)) + 0.5, y2: RULE_Y
      }));
      svg.appendChild(S('text', {
        class: 'ax-now', x: r2(X(PRESENT)), y: 17, 'text-anchor': 'middle'
      }, 'now'));
      if (GUTTER + plotW - X(PRESENT) > 60) {
        svg.appendChild(S('text', {
          class: 'future-lab', x: r2(X(PRESENT)) + 16, y: 9
        }, 'unsurveyed →'));
      }
    }

    // ledger pins on the rail above the rule
    var pins = S('g', { id: 'g-pins' });
    svg.appendChild(pins);
    if (D.ledger) {
      D.ledger.forEach(function (L, i) {
        var h = num(L.horizon, null);
        if (h === null) return;
        var x = r2(X(clamp(h, YMIN, YMAX)));
        var status = (L.status === 'vaulted') ? 'vaulted' : 'published';
        var gp = S('g', {
          class: 'lpin lpin--' + status,
          'data-idx': i, tabindex: 0, role: 'button',
          'aria-label': 'Ledger entry ' + (L.id || i) + ', ' + status + ', horizon ' + h
        });
        gp.appendChild(S('rect', { class: 'pin-hit', x: x - 9, y: 2, width: 18, height: 22 }));
        gp.appendChild(S('path', {
          class: 'pin-glyph',
          d: 'M' + x + ' 6L' + (x + 4.6) + ' 12L' + x + ' 18L' + (x - 4.6) + ' 12Z'
        }));
        if (status === 'vaulted') {
          gp.appendChild(S('line', { class: 'pin-seal', x1: x, y1: 18, x2: x, y2: 24 }));
        }
        gp.appendChild(S('text', {
          class: 'lpin-lab halo', x: x + 7, y: 11
        }, (L.kind === 'prophecy' ? '◈' : '◆') + ' ' + truncate(L.id || ('entry ' + (i + 1)), 14)));
        pins.appendChild(gp);
      });
    }

    // playhead marker + year plaque
    var gp2 = S('g', { id: 'ax-play' });
    gp2.appendChild(S('path', { class: 'ax-play', id: 'ax-play-tri', d: 'M0 0' }));
    gp2.appendChild(S('rect', { class: 'ax-playbox', id: 'ax-play-box', x: 0, y: 46, width: 44, height: 15 }));
    gp2.appendChild(S('text', { class: 'ax-playlab', id: 'ax-play-lab', x: 0, y: 57, 'text-anchor': 'middle' }, ''));
    svg.appendChild(gp2);
  }

  // ---------------------------------------------------------------- paint

  function constellationSet() {
    if (!constellation || !constellation.nodes.length) return null;
    var set = Object.create(null);
    constellation.nodes.forEach(function (id) { set[id] = true; });
    return set;
  }

  function paint() {
    var counts = { alive: 0, gestating: 0, dead: 0, unborn: 0 };
    var eraWeight = { MM: 0, DM: 0, LM: 0 };

    var constNodes = highlightSet();

    (D.machines || []).forEach(function (m) {
      var st = stateOf(m, year);
      counts[st] = (counts[st] || 0) + 1;
      var rec = bars[m.id];
      if (rec) {
        var cls = 'm m--' + (m.era || 'XX') + ' m--' + st;
        /* The playhead standing inside a predicted end-window lifts the
           *claim*, and nothing else: no dimming, no grey, no change of life
           state. A machine that read as spent because someone predicted its
           death would be the map telling a lie in its own voice. */
        if (rec.term && year >= rec.term.opens) cls += ' m--closing';
        if (hovered === m.id) cls += ' m--hot';
        if (selected === m.id) cls += ' m--sel';
        if (constNodes) cls += constNodes[m.id] ? ' m--consel' : ' m--constdim';
        rec.node.setAttribute('class', cls);
      }
      if (st === 'alive' && eraWeight[m.era] !== undefined) eraWeight[m.era] += num(m.weight, 0.3);
    });

    $('n-alive').textContent = counts.alive;
    $('n-gest').textContent = counts.gestating;
    $('n-dead').textContent = counts.dead;
    $('n-unborn').textContent = counts.unborn;

    var dom = null, best = 0;
    Object.keys(eraWeight).forEach(function (k) { if (eraWeight[k] > best) { best = eraWeight[k]; dom = k; } });
    var domName = counts.alive ? '—' : 'none active';
    if (dom) {
      var e = ERAS.filter(function (x) { return x.key === dom; })[0];
      domName = e ? (e.name + ' · ' + e.sub) : dom;
    }
    $('n-dom').textContent = domName;

    // playhead
    var px = r2(X(year)) + 0.5;
    var pl = $('play-line');
    if (pl) { pl.setAttribute('x1', px); pl.setAttribute('x2', px); }

    var tri = $('ax-play-tri');
    if (tri) tri.setAttribute('d', 'M' + r2(px - 5) + ' 22L' + r2(px + 5) + ' 22L' + px + ' 28Z');
    var box = $('ax-play-box'), lab = $('ax-play-lab');
    if (box && lab) {
      var bw = 44;
      var bx = clamp(px - bw / 2, GUTTER - 8, GUTTER + plotW - bw + 8);
      box.setAttribute('x', r2(bx));
      lab.setAttribute('x', r2(bx + bw / 2));
      lab.textContent = Math.round(year);
    }

    // controls sync
    var sc = $('scrub');
    var f = Math.round(frac(year) * 1000);
    if (String(sc.value) !== String(f)) sc.value = f;
    sc.setAttribute('aria-valuetext', Math.round(year) + ' CE');
    var yi = $('year-input');
    if (document.activeElement !== yi) yi.value = Math.round(year);

    paintCandidates();
    paintTerminations();
    drawFormation();
    drawTensions();
    drawCouplings(selected || hovered);
    drawConstellation();
    paintSparklines();
    followYear(false);
  }

  // -------------------------------------------------------------- tensions

  function tglyph(phase, x, y, extra) {
    var c = 'tg tg--' + phase + (extra || '');
    x = r2(x); y = r2(y);
    if (phase === 'loading') {
      return S('path', { class: c, d: 'M' + x + ' ' + (y - 3.6) + 'L' + (x + 3.4) + ' ' + (y + 2.9) + 'L' + (x - 3.4) + ' ' + (y + 2.9) + 'Z' });
    }
    if (phase === 'rupturing') {
      return S('path', {
        class: c,
        d: 'M' + (x - 3.4) + ' ' + (y - 3.4) + 'L' + (x + 3.4) + ' ' + (y + 3.4) +
           'M' + (x + 3.4) + ' ' + (y - 3.4) + 'L' + (x - 3.4) + ' ' + (y + 3.4)
      });
    }
    if (phase === 'resolved') {
      return S('circle', { class: c, cx: x, cy: y, r: 2.9 });
    }
    return S('path', {
      class: c,
      d: 'M' + x + ' ' + (y - 3.5) + 'L' + (x + 3.5) + ' ' + y + 'L' + x + ' ' + (y + 3.5) + 'L' + (x - 3.5) + ' ' + y + 'Z'
    });
  }

  function phaseOf(t) {
    var p = String(t && t.phase || '').toLowerCase();
    return PHASES.indexOf(p) >= 0 ? p : 'latent';
  }

  /* Contract note: tensions.json carries no years. A tension is shown when its
     own card is on the map at the scrub year (i.e. not unborn), and — for a
     tension whose counterparty is another card — when that counterparty is on
     the map too. Anchors ride the playhead, clamped to each bar, so a tension
     travels with the year rather than sitting at a fixed point. */
  function drawTensions() {
    var g = $('g-tensions');
    var tally = { latent: 0, loading: 0, rupturing: 0, resolved: 0 };
    if (g) clear(g);

    if (g && showTensions && D.tensions) {
      D.tensions.forEach(function (t) {
        if (!t || !t.card) return;
        var a = bars[t.card];
        if (!a) return;
        if (stateOf(a.m, year) === 'unborn') return;

        var phase = phaseOf(t);
        var b = t.counterparty ? bars[t.counterparty] : null;
        if (b && stateOf(b.m, year) === 'unborn') b = null;

        // a tension whose machines are not both alive at this year has already
        // been settled by history — draw it, but let it recede
        var live = stateOf(a.m, year) === 'alive' && (!b || stateOf(b.m, year) === 'alive');
        var past = live ? '' : ' is-past';

        var ax = clamp(X(year), a.xs, Math.max(a.xs + 2, a.xRight));

        if (b && b !== a) {
          var bx = clamp(X(year), b.xs, Math.max(b.xs + 2, b.xRight));
          var ay = a.cy, by = b.cy;
          var dx = bx - ax, dy = by - ay;
          var len = Math.hypot(dx, dy) || 1;
          var bow = Math.min(30, len * 0.2);
          var mx = (ax + bx) / 2 + (-dy / len) * bow;
          var my = (ay + by) / 2 + (dx / len) * bow;
          g.appendChild(S('path', {
            class: 'tedge tn tn--' + phase + past,
            d: 'M' + r2(ax) + ' ' + r2(ay) + 'Q' + r2(mx) + ' ' + r2(my) + ' ' + r2(bx) + ' ' + r2(by)
          }));
          g.appendChild(tglyph(phase, 0.25 * ax + 0.5 * mx + 0.25 * bx, 0.25 * ay + 0.5 * my + 0.25 * by, past));
        } else {
          // counterparty has no card — stand the tension on the bar as a notch
          var top = a.cy - a.bh / 2;
          g.appendChild(S('line', {
            class: 'tnotch tn tn--' + phase + past,
            x1: r2(ax), y1: r2(top), x2: r2(ax), y2: r2(top - 8)
          }));
          g.appendChild(tglyph(phase, ax, top - 11, past));
        }
        tally[phase]++;
      });
    }
    renderTally(tally);
  }

  function glyphMarkup(phase) {
    var d;
    if (phase === 'loading') d = '<path class="tg tg--loading" d="M6 2.4L9.4 8.9L2.6 8.9Z"/>';
    else if (phase === 'rupturing') d = '<path class="tg tg--rupturing" d="M2.6 2.6L9.4 9.4M9.4 2.6L2.6 9.4"/>';
    else if (phase === 'resolved') d = '<circle class="tg tg--resolved" cx="6" cy="6" r="2.9"/>';
    else d = '<path class="tg tg--latent" d="M6 2.5L9.5 6L6 9.5L2.5 6Z"/>';
    return '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true">' + d + '</svg>';
  }

  function renderTally(tally) {
    var host = $('tension-tally');
    if (!showTensions) {
      host.innerHTML = '<span class="lchip">tension layer off</span>';
      return;
    }
    if (missing.tensions) {
      host.innerHTML = '<span class="lchip lchip--missing">tensions.json — not exported yet</span>';
      return;
    }
    host.innerHTML = PHASES.map(function (p) {
      return '<span class="tchip" data-n="' + tally[p] + '" title="' + p + ' tensions in view">' +
        glyphMarkup(p) + '<span>' + tally[p] + '</span></span>';
    }).join('');
  }

  // ------------------------------------------------------------- couplings

  /* Couplings are drawn only for the machine under the cursor or selected.
     Drawing all of them at once is noise, not a map. */
  function drawCouplings(focusId) {
    var g = $('g-couplings');
    if (!g) return;
    clear(g);
    if (!focusId || !D.couplings || !bars[focusId]) return;

    D.couplings.forEach(function (c) {
      if (!c || (c.src !== focusId && c.dst !== focusId)) return;
      var a = bars[c.src], b = bars[c.dst];
      if (!a || !b || a === b) return;
      if (stateOf(a.m, year) === 'unborn' || stateOf(b.m, year) === 'unborn') return;

      var anchorYear = num(c.t0, year);
      var ax = clamp(X(anchorYear), a.xs, Math.max(a.xs + 2, a.xRight));
      var bx = clamp(X(anchorYear), b.xs, Math.max(b.xs + 2, b.xRight));
      var ay = a.cy, by = b.cy;
      var dx = bx - ax, dy = by - ay;
      var len = Math.hypot(dx, dy) || 1;
      var bow = Math.min(40, Math.max(12, len * 0.24));
      var mx = (ax + bx) / 2 + (-dy / len) * bow;
      var my = (ay + by) / 2 + (dx / len) * bow;
      var xera = !!c.xera;

      g.appendChild(S('path', {
        class: 'carc' + (xera ? ' carc--x' : ''),
        'marker-end': 'url(#' + (xera ? 'ahx' : 'ah') + ')',
        d: 'M' + r2(ax) + ' ' + r2(ay) + 'Q' + r2(mx) + ' ' + r2(my) + ' ' + r2(bx) + ' ' + r2(by)
      }));

      var qx = 0.25 * ax + 0.5 * mx + 0.25 * bx;
      var qy = 0.25 * ay + 0.5 * my + 0.25 * by;
      if (xera) g.appendChild(S('circle', { class: 'cbead', cx: r2(qx), cy: r2(qy), r: 2.2 }));
      g.appendChild(S('text', {
        class: 'clab halo' + (xera ? ' clab--x' : ''),
        x: r2(qx), y: r2(qy - 5), 'text-anchor': 'middle'
      }, (xera ? '↗ ' : '') + (c.kind || 'coupled')));
    });
  }

  // ---------------------------------------------------------- detail panel

  /* Stepped disclosure per PLAN_TRUNK_AND_HEADS.md §17: the big picture is
     always visible; path, material and raw record are each one click deeper. */
  function renderDetail() {
    var host = $('detail');
    var cand = candidateOf(selected);
    if (cand) { renderCandidateDetail(host, cand); return; }
    if (!selected || !byId[selected]) {
      host.innerHTML = '<p class="muted">No machine selected. Click a life-bar to open it — ' +
        'name and window first, then its tensions, its couplings, then the raw record.</p>';
      return;
    }
    var m = byId[selected];
    var st = stateOf(m, year);
    var stateWord = { alive: 'alive at this year', gestating: 'emerging — not yet active', dead: 'spent', unborn: 'not yet emerged' }[st];

    var facts = [];
    if (m.phase) facts.push(['phase', m.phase]);
    if (m.pace_layer) facts.push(['pace', m.pace_layer]);
    if (m.motor) facts.push(['motor', m.motor]);
    if (m.geo) facts.push(['position', m.geo]);
    if (m.type) facts.push(['substrate', m.type]);
    facts.push(['weight', num(m.weight, 0.3).toFixed(2)]);
    if (m.place) facts.push(['kind', 'place']);

    var h = '';
    h += '<span class="d-era d-era--' + esc(m.era || 'XX') + '">' + esc(m.era || '??') + '</span>';
    h += '<h3 class="d-name">' + esc(m.name || m.id) + '</h3>';
    if (m.line) h += '<p class="d-line">' + esc(m.line) + '</p>';
    h += '<p class="d-window">' +
      esc((m.emerge !== null && m.emerge !== undefined && m.emerge !== m.t0) ? (m.emerge + ' ⟶ ') : '') +
      esc(windowText(m)) + ' <span class="d-state">· ' + esc(stateWord) + '</span></p>';
    h += '<div class="d-facts">' + facts.map(function (f) {
      return '<span class="d-fact">' + esc(f[0]) + ' <b>' + esc(f[1]) + '</b></span>';
    }).join('') + '</div>';
    h += '<p class="d-id">' + esc(m.id) + '</p>';

    // the predicted end, when the ledger has sealed one against this card
    h += terminationStep(m);

    // level 1 — tensions
    var ts = (D.tensions || []).filter(function (t) {
      return t && (t.card === m.id || t.counterparty === m.id);
    });
    h += '<details class="step" open><summary>Tensions <span class="step__n">' + ts.length +
      '</span><span class="step__lvl">level 1</span></summary><div>';
    if (missing.tensions) {
      h += '<div class="absent"><b>tensions.json</b> — not exported yet.</div>';
    } else if (!ts.length) {
      h += '<p class="muted">No tension recorded against this card.</p>';
    } else {
      h += ts.map(function (t) {
        var p = phaseOf(t);
        var other = (t.card === m.id) ? t.counterparty : t.card;
        var known = !!byId[other];
        return '<div class="t-item">' +
          '<div class="t-head">' +
          '<span class="t-phase t-phase--' + p + '">' + glyphMarkup(p) + p + '</span>' +
          '<span class="t-kind">' + esc(t.kind || '—') + '</span>' +
          '</div>' +
          '<p class="t-cp">against ' + (known
            ? '<a href="#" data-goto="' + esc(other) + '">' + esc(shortName(other)) + '</a>'
            : '<em>' + esc(other || 'unnamed counterparty') + '</em> (no card yet)') + '</p>' +
          '<p class="t-claim">' + esc(t.claim || '') + '</p>' +
          (t.signal ? '<p class="t-sig">' + esc(t.signal) + '</p>' : '') +
          '</div>';
      }).join('');
    }
    h += '</div></details>';

    // level 2 — couplings
    var cs = (D.couplings || []).filter(function (c) {
      return c && (c.src === m.id || c.dst === m.id);
    });
    h += '<details class="step"><summary>Couplings <span class="step__n">' + cs.length +
      '</span><span class="step__lvl">level 2</span></summary><div>';
    if (missing.couplings) {
      h += '<div class="absent"><b>couplings.json</b> — not exported yet.</div>';
    } else if (!cs.length) {
      h += '<p class="muted">No coupling recorded on this card.</p>';
    } else {
      h += cs.map(function (c) {
        var out = c.src === m.id;
        var other = out ? c.dst : c.src;
        var known = !!byId[other];
        var win = (c.t0 === null || c.t0 === undefined ? '?' : c.t0) + '–' +
          (c.t1 === null || c.t1 === undefined ? 'open' : c.t1);
        return '<div class="c-item">' +
          '<div class="c-head">' +
          '<span class="c-dir">' + (out ? '⟶' : '⟵') + '</span>' +
          '<span class="c-kind">' + esc(c.kind || 'coupled') + '</span>' +
          (c.xera ? '<span class="c-x">cross-era</span>' : '') +
          '</div>' +
          '<div class="c-target">' + (known
            ? '<a href="#" data-goto="' + esc(other) + '">' + esc(shortName(other)) + '</a>'
            : '<em>' + esc(other) + '</em>') + '</div>' +
          '<div class="c-meta">strength ' + esc(num(c.strength, 0).toFixed(2)) + ' · ' + esc(win) + '</div>' +
          '</div>';
      }).join('');
    }
    h += '</div></details>';

    // level 3 — the raw record
    h += '<details class="step"><summary>Raw record <span class="step__lvl">level 3</span></summary>' +
      '<pre class="raw">' + esc(JSON.stringify(m, null, 1)) + '</pre></details>';

    host.innerHTML = h;

    Array.prototype.forEach.call(host.querySelectorAll('a[data-goto]'), function (a) {
      a.addEventListener('click', function (ev) {
        ev.preventDefault();
        select(a.getAttribute('data-goto'), true);
      });
    });
    var tAsk = $('term-ask');
    if (tAsk) tAsk.addEventListener('click', function () {
      askAbout(terminationQuestion(m, terminationFor(m)));
    });
  }

  // ------------------------------------------------ detail: a predicted end

  /* A death claim on a living machine. Everything in here is a claim and the
     panel says so twice — once in the badge, once in the warning — because the
     rest of this panel is record and a reader arriving mid-scroll should never
     have to work out which is which. */
  function terminationStep(m) {
    var t = terminationFor(m);
    if (!t) return '';
    var mode = MODES.indexOf(t.mode) >= 0 ? t.mode : null;
    var reached = year >= t.opens;
    var shut = (t.closes !== null && t.closes !== undefined) && year > t.closes;

    var h = '<details class="step step--term" open><summary>Predicted end ' +
      '<span class="step__n">' + esc(mode || 'mode not sealed') + '</span>' +
      '<span class="step__lvl">a claim, not a record</span></summary><div>';
    h += '<p class="cand-warn">Not recorded. The Divergence Ledger claims this machine ends ' +
      'inside the window below; the bar is drawn dashed from there and stops where the claim ' +
      'stops. Nothing on this map says it happened.</p>';
    h += '<p class="d-window">' + esc(t.opens) +
      esc(t.closes ? '–' + t.closes : ' onward') +
      ' <span class="d-state">· ' + (shut ? 'the window has closed'
        : (reached ? 'the window is open' : 'still ahead of the walk')) + '</span></p>';
    h += '<p class="term-mode">' + termGlyphMarkup(mode) +
      '<b>' + esc(mode || 'no mode sealed') + '</b>' +
      (mode ? ' — ' + esc(MODE_GLOSS[mode]) : ' — the seal names a window but not a manner of ending') +
      '</p>';
    if (t.claim) h += '<p class="d-line">' + esc(t.claim) + '</p>';

    var facts = [];
    if (typeof t.prob === 'number' && isFinite(t.prob)) facts.push(['probability', t.prob.toFixed(2)]);
    if (typeof t.armed === 'number' && isFinite(t.armed)) facts.push(['armed', t.armed.toFixed(2)]);
    if (t.status) facts.push(['status', t.status]);
    if (facts.length) {
      h += '<div class="d-facts">' + facts.map(function (f) {
        return '<span class="d-fact">' + esc(f[0]) + ' <b>' + esc(f[1]) + '</b></span>';
      }).join('') + '</div>';
    }

    h += '<p class="term-succ">' + (t.successor
      ? 'succeeded by <em>' + esc(t.successor) + '</em>'
      : '<span class="muted">no successor named — the seal claims an end and not an heir</span>') +
      '</p>';

    var trigs = (t.triggers && t.triggers.length) ? t.triggers : [];
    if (trigs.length) {
      h += '<p class="term-sub">what would have to hold</p><ul class="cand-trigs">' +
        trigs.map(function (x) { return '<li>' + esc(x) + '</li>'; }).join('') + '</ul>';
    }
    if (t.discriminator) {
      h += '<p class="term-disc"><span>tells it apart</span>' + esc(t.discriminator) + '</p>';
    }
    if (t.atlas_view) {
      h += '<a class="ledger-note__view" href="' + esc(t.atlas_view) +
        '">open the view this claim was sealed from ↗</a>';
    }
    h += '<p class="d-id">' + esc(t.source || t.id) + '</p>';
    h += '<button type="button" class="pfill pfill--cand" id="term-ask">Ask the trunk about this' +
      '<span class="pfill__for">' + esc(truncate(m.name || m.id, 26)) + ' · ends ' + esc(t.opens) +
      '</span></button>';
    return h + '</div></details>';
  }

  function terminationQuestion(m, t) {
    if (!t) return '';
    var name = m.name || m.id;
    return 'The Divergence Ledger claims ' + name + ' ends between ' + t.opens +
      ' and ' + (t.closes || 'an unnamed year') +
      (t.mode ? ', by ' + t.mode : '') +
      '. What in this corpus arms that end or holds it off — which couplings would have ' +
      'to fail, which tensions would have to rupture — and what is already true in ' +
      Math.round(year) + '?';
  }

  function askAbout(question) {
    if (!question) return;
    setAskMode('query');
    setAskOpen(true);
    var q = $('ask-q');
    if (q) { q.value = question; q.focus(); }
    syncSendState();
  }

  // --------------------------------------------- detail: emergence candidate

  /* A candidate is not a machine and its panel must never read like one. No
     couplings, no raw card, no life window — it has none of those. What it has
     is a date, a provenance, a trigger set and an armed fraction, and one
     honest next move: ask the trunk. */
  function renderCandidateDetail(host, c) {
    var here = year >= c.year;
    var closes = num(c.closes, null);
    var shut = closes !== null && year > closes;
    var armed = (typeof c.armed === 'number' && isFinite(c.armed)) ? clamp(c.armed, 0, 1) : null;
    var prov = c.provenance === 'brief' ? 'from a ledger brief' : 'sealed in the ledger';

    var h = '';
    h += '<span class="d-era d-era--cand">predicted</span>';
    if (c.domain) h += '<span class="d-dom">' + esc(c.domain) + '</span>';
    h += '<h3 class="d-name">' + esc(candLabel(c)) + '</h3>';
    h += '<p class="d-window">' + esc(candWindowText(c)) + ' · ' + esc(prov) +
      ' <span class="d-state">· ' + (shut ? 'its window has closed'
        : (here ? 'the walk is inside its window' : 'still ahead of the walk')) +
      '</span></p>';
    h += '<p class="cand-warn">Not a surveyed machine. This is a dated claim from the ' +
      'Divergence Ledger, drawn so the future has something in it — no card in the corpus ' +
      'starts after ' + esc(PRESENT) + '.</p>';
    if (c.claim) h += '<p class="d-line">' + esc(c.claim) + '</p>';

    var facts = [];
    if (c.kind) facts.push(['kind', c.kind]);
    if (c.domain) facts.push(['domain', c.domain]);
    if (c.shape) facts.push(['shape', c.shape]);
    if (c.status) facts.push(['status', c.status]);
    if (typeof c.prob === 'number' && isFinite(c.prob)) facts.push(['probability', c.prob.toFixed(2)]);
    if (closes !== null) facts.push(['window shuts', String(closes)]);
    if (c.derived) facts.push(['year read from', c.derived]);
    h += '<div class="d-facts">' + facts.map(function (f) {
      return '<span class="d-fact">' + esc(f[0]) + ' <b>' + esc(f[1]) + '</b></span>';
    }).join('') + '</div>';

    h += '<div class="armed"><span class="armed__lab">armed</span>' +
      '<span class="armed__bar"><span class="armed__fill" style="width:' +
      r2((armed === null ? 0 : armed) * 100) + '%"></span></span>' +
      '<span class="armed__n">' + (armed === null ? 'not recorded' : armed.toFixed(2)) +
      '</span></div>';

    // the trigger set — the §15.2 vault question, in the reader's hands
    var trigs = (c.triggers && c.triggers.length) ? c.triggers : (c.trigger ? [c.trigger] : []);
    h += '<details class="step" open><summary>Trigger set <span class="step__n">' +
      trigs.length + '</span><span class="step__lvl">what would have to hold</span></summary><div>';
    if (!trigs.length) {
      h += '<p class="muted">No trigger conditions recorded against this entry.</p>';
    } else {
      h += '<ul class="cand-trigs">' + trigs.map(function (t) {
        return '<li>' + esc(t) + '</li>';
      }).join('') + '</ul>';
    }
    if (c.discriminator) {
      h += '<p class="term-disc"><span>tells it apart</span>' + esc(c.discriminator) + '</p>';
    }
    h += '</div></details>';

    // what it stands on, and what stands on it
    h += formationStep(c);

    // where it came from — every id, linked when the corpus actually holds it
    h += '<details class="step"><summary>Provenance <span class="step__lvl">the record</span></summary><div>';
    if (c.target) {
      h += '<p class="cand-target">names <b>' + esc(c.target) + '</b>' +
        (byId[c.target]
          ? ' — <a href="#" data-goto="' + esc(c.target) + '">on the map</a>'
          : ' — <em>no card in this corpus yet</em>') + '</p>';
    }
    if ((c.cards || []).length) {
      h += '<p class="cand-src">stands on ' + c.cards.map(function (id) {
        return byId[id]
          ? '<a href="#" data-goto="' + esc(id) + '">' + esc(shortName(id)) + '</a>'
          : '<em>' + esc(id) + '</em>';
      }).join(', ') + '</p>';
    }
    if ((c.tensions || []).length) {
      h += '<p class="cand-src">tensions: ' + c.tensions.map(function (t) {
        return '<code>' + esc(t) + '</code>';
      }).join(' ') + '</p>';
    }
    if (c.atlas_view) {
      h += '<a class="ledger-note__view" href="' + esc(c.atlas_view) +
        '">open the view this claim was sealed from ↗</a>';
    }
    h += '<p class="d-id">' + esc(c.source || c.id) + '</p>';
    h += '</div></details>';

    h += '<button type="button" class="pfill pfill--cand" id="cand-ask">Ask the trunk about this' +
      '<span class="pfill__for">' + esc(truncate(candLabel(c), 30)) + ' · ' + esc(c.year) + '</span>' +
      '</button>';

    host.innerHTML = h;

    Array.prototype.forEach.call(host.querySelectorAll('a[data-goto]'), function (a) {
      a.addEventListener('click', function (ev) {
        ev.preventDefault();
        select(a.getAttribute('data-goto'), true);
      });
    });
    var ask = $('cand-ask');
    if (ask) ask.addEventListener('click', function () { askAboutCandidate(c); });
  }

  /* Formation, both directions, with every id resolved against the map: a
     parent that is a real machine links into the surveyed part, a parent that
     is another claim links along the chain, and an id this corpus does not hold
     is italicised rather than linked. Nothing here is inferred — the arcs on
     the map and the links in this list read the same `formed_on` array. */
  function formationStep(c) {
    var parents = formParents[c.id] || [];
    var children = formChildren[c.id] || [];
    if (!parents.length && !children.length) return '';

    function link(id) {
      var cand = (bars[id] && bars[id].cand) ? bars[id].cand : null;
      var label = cand ? candLabel(cand) : (byId[id] ? shortName(id) : id);
      if (!bars[id]) return '<em>' + esc(label) + '</em>';
      return '<a href="#" data-goto="' + esc(id) + '"' +
        (cand ? ' class="fl fl--cand"' : ' class="fl"') + '>' + esc(label) + '</a>';
    }

    var h = '<details class="step" open><summary>Formation ' +
      '<span class="step__n">' + (parents.length + children.length) + '</span>' +
      '<span class="step__lvl">what it stands on</span></summary><div>';
    if (parents.length) {
      h += '<p class="cand-src"><span class="fl-lab">formed on</span>' +
        parents.map(link).join(', ') + '</p>';
    } else {
      h += '<p class="muted">Stands on nothing this seal names — a root of its chain.</p>';
    }
    if (children.length) {
      h += '<p class="cand-src"><span class="fl-lab">carries</span>' +
        children.map(link).join(', ') + '</p>';
    }
    h += '<p class="muted fl-note">Selecting this claim lights its whole formation ' +
      'ancestry and everything downstream of it on the map.</p>';
    return h + '</div></details>';
  }

  function candidateQuestion(c) {
    return 'The Divergence Ledger dates "' + candLabel(c) + '" to ' + candWindowText(c) +
      (c.domain ? ' in the ' + c.domain + ' domain' : '') +
      '. What in this corpus arms it or blocks it — which machines carry the trend, ' +
      'which tensions would have to rupture first, and what is already in place by ' +
      Math.round(year) + '?';
  }

  function askAboutCandidate(c) {
    askAbout(candidateQuestion(c));
  }

  // ------------------------------------------------------------ topography

  function seriesValueAt(s, y) {
    var pts = s.points || [];
    if (!pts.length) return null;
    if (y < pts[0][0] || y > pts[pts.length - 1][0]) return null;
    for (var i = 0; i < pts.length - 1; i++) {
      var a = pts[i], b = pts[i + 1];
      if (y >= a[0] && y <= b[0]) {
        var span = b[0] - a[0];
        var t = span ? (y - a[0]) / span : 0;
        return a[1] + (b[1] - a[1]) * t;
      }
    }
    return pts[pts.length - 1][1];
  }

  function renderTopography() {
    var mh = $('movers'), sh = $('series');
    clear(mh); clear(sh);

    if (missing.movers) {
      mh.innerHTML = '<div class="absent"><b>movers.json</b> — not exported yet. ' +
        'Prime-mover classes will appear here once the ledger pipeline runs.</div>';
    } else if (!D.movers || !D.movers.length) {
      mh.innerHTML = '<p class="muted">No prime movers recorded.</p>';
    } else {
      mh.innerHTML = D.movers.map(function (mv) {
        var cls = String(mv.cls || 'unknown');
        return '<div class="mover">' +
          '<span class="mover__var">' + esc(mv.var) + '</span>' +
          '<span class="cls cls--' + esc(cls) + '">' + esc(cls) + '</span>' +
          (mv.integrable ? '<span class="intg" title="integrable — can be carried forward">∫</span>' : '') +
          '<span class="mover__conf">conf ' + esc(num(mv.conf, 0).toFixed(2)) + ' · ' +
          ((mv.machines || []).length) + ' cards</span>' +
          '</div>';
      }).join('');
    }

    if (missing.series) {
      sh.innerHTML = '<div class="absent"><b>series.json</b> — not exported yet. ' +
        'Trajectory fields will appear here once snapshots are exported.</div>';
      return;
    }
    if (!D.series || !D.series.length) {
      sh.innerHTML = '<p class="muted">No trajectories recorded.</p>';
      return;
    }

    var moverBy = {};
    (D.movers || []).forEach(function (mv) { if (mv && mv.var) moverBy[mv.var] = mv; });

    var groups = {}, order = [];
    D.series.forEach(function (s) {
      if (!s || !s.var || !s.points || s.points.length < 2) return;
      if (!groups[s.var]) { groups[s.var] = []; order.push(s.var); }
      groups[s.var].push(s);
    });

    order.forEach(function (v) {
      var mv = moverBy[v];
      var wrap = document.createElement('div');
      wrap.className = 'vargroup';
      var head = '<div class="vargroup__h"><span class="vargroup__var">' + esc(v) + '</span>';
      if (mv) {
        head += '<span class="cls cls--' + esc(mv.cls || 'unknown') + '">' + esc(mv.cls || '—') + '</span>';
        if (mv.integrable) head += '<span class="intg" title="integrable">∫</span>';
      } else {
        head += '<span class="cls">unclassed</span>';
      }
      head += '</div>';
      wrap.innerHTML = head;

      groups[v].forEach(function (s) {
        var pts = s.points.slice().sort(function (a, b) { return a[0] - b[0]; });
        var y0 = pts[0][0], y1 = pts[pts.length - 1][0];
        var useNorm = pts.every(function (p) { return typeof p[2] === 'number' && isFinite(p[2]); });
        var vals = pts.map(function (p) { return useNorm ? p[2] : p[1]; });
        var lo = Math.min.apply(null, vals), hi = Math.max.apply(null, vals);
        if (!useNorm && hi === lo) { hi = lo + 1; }
        if (useNorm) { lo = 0; hi = 1; }

        var row = document.createElement('div');
        row.className = 'spark';
        row.setAttribute('data-var', v);
        row.setAttribute('data-machine', s.machine || '');
        row.setAttribute('data-y0', y0);
        row.setAttribute('data-y1', y1);

        var lab = document.createElement('div');
        lab.className = 'spark__lab';
        lab.textContent = truncate(shortName(s.machine), 40) + '  ·  ' + y0 + '–' + y1 +
          (useNorm ? '' : '  (raw)');
        row.appendChild(lab);

        var svg = S('svg', {
          class: 'spark__svg', viewBox: '0 0 200 26', preserveAspectRatio: 'none',
          role: 'img', 'aria-label': v + ' for ' + shortName(s.machine)
        });
        var d = pts.map(function (p, i) {
          var vv = useNorm ? p[2] : p[1];
          var px = 2 + ((y1 - y0) ? (p[0] - y0) / (y1 - y0) : 0.5) * 196;
          var py = 24 - ((vv - lo) / (hi - lo)) * 22;
          return (i ? 'L' : 'M') + r2(px) + ' ' + r2(py);
        }).join('');
        svg.appendChild(S('path', { class: 'spk-line', d: d, 'vector-effect': 'non-scaling-stroke' }));
        svg.appendChild(S('line', {
          class: 'spk-play', x1: -99, y1: 0, x2: -99, y2: 26, 'vector-effect': 'non-scaling-stroke'
        }));
        row.appendChild(svg);

        var val = document.createElement('div');
        val.className = 'spark__val';
        row.appendChild(val);

        wrap.appendChild(row);
      });

      sh.appendChild(wrap);
    });

    paintSparklines();
  }

  function paintSparklines() {
    var rows = document.querySelectorAll('.spark');
    Array.prototype.forEach.call(rows, function (row) {
      var y0 = parseFloat(row.getAttribute('data-y0'));
      var y1 = parseFloat(row.getAttribute('data-y1'));
      var line = row.querySelector('.spk-play');
      var val = row.querySelector('.spark__val');
      var inRange = year >= y0 && year <= y1;
      if (line) {
        var px = inRange ? (2 + ((y1 - y0) ? (year - y0) / (y1 - y0) : 0.5) * 196) : -99;
        line.setAttribute('x1', r2(px));
        line.setAttribute('x2', r2(px));
      }
      if (val) {
        var v = null;
        var vv = row.getAttribute('data-var'), mm = row.getAttribute('data-machine');
        (D.series || []).forEach(function (s) {
          if (s && s.var === vv && s.machine === mm) v = seriesValueAt(s, year);
        });
        if (v === null) {
          val.textContent = '—';
          val.className = 'spark__val is-off';
        } else {
          val.textContent = v.toFixed(2);
          val.className = 'spark__val';
        }
      }
    });
  }

  // ---------------------------------------------------------------- briefs

  function renderBriefs() {
    var host = $('briefs');
    clear(host);
    if (missing.briefs) {
      host.innerHTML = '<div class="absent"><b>briefs.json</b> — not exported yet.</div>';
      return;
    }
    if (!D.briefs || !D.briefs.length) {
      host.innerHTML = '<p class="muted">No briefs assembled.</p>';
      return;
    }
    host.innerHTML = D.briefs.slice().sort(function (a, b) {
      return num(a.rank, 99) - num(b.rank, 99);
    }).map(function (b) {
      var armed = clamp(num(b.armed, 0), 0, 1);
      return '<div class="brief">' +
        '<div class="brief__h">' +
        '<span class="brief__rank">#' + esc(num(b.rank, '?')) + '</span>' +
        '<span class="d-era d-era--' + esc(b.era || 'XX') + '">' + esc(b.era || '??') + '</span>' +
        '<span class="mover__conf">' + esc(b.id || '') + '</span>' +
        '</div>' +
        '<p class="brief__q">' + esc(b.question || '') + '</p>' +
        '<div class="armed"><span class="armed__lab">armed</span>' +
        '<span class="armed__bar"><span class="armed__fill" style="width:' + r2(armed * 100) + '%"></span></span>' +
        '<span class="armed__n">' + armed.toFixed(2) + '</span></div>' +
        '<div class="d-facts">' + (b.movers || []).map(function (v) {
          return '<span class="d-fact">' + esc(v) + '</span>';
        }).join('') + '</div>' +
        ((b.tension_claims || []).length
          ? '<ul class="brief__claims">' + b.tension_claims.map(function (c) {
              return '<li>' + esc(c) + '</li>';
            }).join('') + '</ul>'
          : '') +
        '</div>';
    }).join('');
  }

  // ----------------------------------------------------------- ledger note

  function showLedger(i) {
    var note = $('ledger-note');
    var L = (D.ledger || [])[i];
    if (!L) { note.hidden = true; return; }
    openLedger = i;
    var vaulted = L.status === 'vaulted';
    note.className = 'ledger-note' + (vaulted ? ' ledger-note--vaulted' : '');
    note.innerHTML =
      '<button class="ledger-note__close" type="button" aria-label="Close ledger entry">×</button>' +
      '<div class="ledger-note__head">' +
      '<span>' + esc(L.id || 'entry') + '</span>' +
      '<span>' + esc(L.kind || '—') + '</span>' +
      '<span>' + (vaulted ? 'VAULTED — sealed' : 'PUBLISHED') + '</span>' +
      '<span>horizon ' + esc(num(L.horizon, '?')) + '</span>' +
      (L.review ? '<span>review ' + esc(L.review) + '</span>' : '') +
      (L.verdict ? '<span>verdict ' + esc(L.verdict) + '</span>' : '<span>no verdict yet</span>') +
      '</div>' +
      '<div class="ledger-note__text">' + esc(L.text || '') + '</div>' +
      (L.atlas_view
        ? '<a class="ledger-note__view" href="' + esc(L.atlas_view) +
          '">open the view this entry links to — how it was arrived at ↗</a>'
        : '');
    note.hidden = false;
    note.querySelector('.ledger-note__close').addEventListener('click', function () {
      note.hidden = true;
      openLedger = null;
      markPins();
    });
    markPins();
  }

  function markPins() {
    Array.prototype.forEach.call(document.querySelectorAll('.lpin'), function (p) {
      var i = parseInt(p.getAttribute('data-idx'), 10);
      p.classList.toggle('is-open', i === openLedger);
    });
  }

  // ------------------------------------------------------------ selection

  function scrollBarIntoView(id) {
    if (!id || !bars[id]) return;
    var host = $('mapscroll');
    var cy = bars[id].cy;
    if (cy < host.scrollTop + 20 || cy > host.scrollTop + host.clientHeight - 20) {
      host.scrollTop = Math.max(0, cy - host.clientHeight / 2);
    }
  }

  function scrollSelectedIntoView() { scrollBarIntoView(selected); }

  function select(id, scrollTo) {
    selected = (id && bars[id]) ? id : null;
    renderDetail();
    renderPrefill();
    paint();
    if (selected && scrollTo) scrollSelectedIntoView();
    scheduleURLUpdate();
  }

  function setYear(y) {
    year = clamp(Math.round(y), YMIN, YMAX);
    paint();
    if (selected) renderDetail();
    renderAskContext();
    renderNarratorNote();
    scheduleURLUpdate();
  }

  // ---------------------------------------------------------------- events

  function wire() {
    var map = $('map');

    map.addEventListener('pointerover', function (e) {
      var g = e.target.closest ? e.target.closest('.m,.cand') : null;
      var id = g ? g.getAttribute('data-id') : null;
      if (id !== hovered) { hovered = id; paint(); }
    });
    map.addEventListener('pointerleave', function () {
      if (hovered) { hovered = null; paint(); }
    });
    map.addEventListener('click', function (e) {
      var g = e.target.closest ? e.target.closest('.m,.cand') : null;
      select(g ? g.getAttribute('data-id') : null, false);
    });
    map.addEventListener('focusin', function (e) {
      var g = e.target.closest ? e.target.closest('.m,.cand') : null;
      var id = g ? g.getAttribute('data-id') : null;
      if (id && id !== hovered) { hovered = id; paint(); }
    });
    map.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      var g = e.target.closest ? e.target.closest('.m,.cand') : null;
      if (g) { e.preventDefault(); select(g.getAttribute('data-id'), false); }
    });

    var axis = $('axis');
    axis.addEventListener('click', function (e) {
      var p = e.target.closest ? e.target.closest('.lpin') : null;
      if (p) showLedger(parseInt(p.getAttribute('data-idx'), 10));
    });
    axis.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      var p = e.target.closest ? e.target.closest('.lpin') : null;
      if (p) { e.preventDefault(); showLedger(parseInt(p.getAttribute('data-idx'), 10)); }
    });

    $('scrub').addEventListener('input', function (e) {
      stopWalk();
      setYear(unfrac(parseFloat(e.target.value) / 1000));
    });

    $('year-input').addEventListener('change', function (e) {
      var v = parseInt(e.target.value, 10);
      if (isFinite(v)) setYear(v); else paint();
    });

    document.addEventListener('keydown', function (e) {
      var t = e.target;
      if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) {
        if (t.id !== 'scrub') return;
      }
      var step = e.shiftKey ? 0.04 : 0.004;
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        if (t && t.id === 'scrub') return;  // the range input handles its own arrows
        e.preventDefault();
        stopWalk();
        setYear(unfrac(frac(year) + (e.key === 'ArrowRight' ? step : -step)));
      } else if (e.key === 'Home') {
        e.preventDefault(); stopWalk(); setYear(YMIN);
      } else if (e.key === 'End') {
        e.preventDefault(); stopWalk(); setYear(YMAX);
      } else if (e.key === 'Escape') {
        select(null, false);
        $('ledger-note').hidden = true; openLedger = null; markPins();
        clearConstellation();
      }
    });

    toggle('tgl-tensions', function (on) { showTensions = on; drawTensions(); scheduleURLUpdate(); });
    toggle('tgl-horizons', function (on) {
      showHorizons = on;
      var g = $('g-horizons');
      if (g) drawHorizons(g, parseFloat($('map').getAttribute('height')) || 200);
      scheduleURLUpdate();
    });
    toggle('tgl-chains', function (on) { showChains = on; drawFormation(); scheduleURLUpdate(); });
    toggle('tgl-panel', function (on) { showPanel = on; $('stage').classList.toggle('no-panel', !on); relayout(); scheduleURLUpdate(); });

    $('tgl-walk').addEventListener('click', function () {
      if (walkTimer) stopWalk(); else startWalk();
    });

    var t = null;
    window.addEventListener('resize', function () {
      clearTimeout(t);
      t = setTimeout(relayout, 160);
    });

    wireCopyLink();
    wireAsk();
    wireHScroll();
    wireLegend();

    var cbClose = $('constellation-banner-close');
    if (cbClose) cbClose.addEventListener('click', function () {
      constellationDismissed = true;
      $('constellation-banner').hidden = true;
    });
  }

  function toggle(id, fn) {
    var b = $(id);
    b.addEventListener('click', function () {
      var on = !b.classList.contains('is-on');
      setToggleBtn(id, on);
      fn(on);
    });
  }

  // --------------------------------------------------------------- legend

  /* The legend is the longest thing on the page and the first thing a
     returning reader stops needing. It folds, and the fold is remembered:
     a reader who put it away should not have to put it away again. First
     visit only, the width decides — open at a desk, folded on a phone. */
  function initLegend() {
    var el = $('legend');
    if (!el) return;
    var stored = storeGet(LEGEND_KEY);
    el.open = (stored === null)
      ? (window.innerWidth >= LEGEND_WIDE_PX)
      : (stored === '1');
  }

  function wireLegend() {
    var el = $('legend');
    if (!el) return;
    el.addEventListener('toggle', function () {
      storeSet(LEGEND_KEY, el.open ? '1' : '0');
      // folding it away gives the map back its height
      relayout();
    });
  }

  // ------------------------------------------------------------ copy link

  function wireCopyLink() {
    var btn = $('btn-copy-link');
    var lab = $('btn-copy-link-lab');
    if (!btn || !lab) return;
    var baseText = lab.textContent;

    btn.addEventListener('click', function () {
      updateURLNow();
      var origin = (location.origin && location.origin !== 'null') ? location.origin : '';
      var full = origin + viewURL();
      var report = function (ok) {
        lab.textContent = ok ? 'Copied!' : 'Copy failed';
        btn.classList.toggle('linkbtn--ok', ok);
        setTimeout(function () {
          lab.textContent = baseText;
          btn.classList.remove('linkbtn--ok');
        }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(full).then(function () { report(true); }, function () { fallbackCopy(full, report); });
      } else {
        fallbackCopy(full, report);
      }
    });
  }

  function fallbackCopy(text, report) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.focus(); ta.select();
      var ok = document.execCommand && document.execCommand('copy');
      document.body.removeChild(ta);
      if (ok) { report(true); return; }
    } catch (e) { /* fall through to the prompt */ }
    window.prompt('Copy this view link:', text);
    report(true);
  }

  // ------------------------------------------------------- constellation

  function clearConstellation() {
    replayStop();
    if (!constellation) return;
    constellation = null;
    constellationDismissed = false;
    applyConstellationUI();
    paint();
    scheduleURLUpdate();
  }

  function applyConstellationUI() {
    var host = $('constellation-banner');
    var text = $('constellation-banner-text');
    if (!host) return;
    if (!constellation || !constellation.nodes.length) {
      host.hidden = true;
      return;
    }
    var found = constellation.nodes.filter(function (id) { return byId[id]; });
    var n = found.length;
    var missing_ = constellation.nodes.length - n;
    if (text) {
      text.textContent = 'view arrived via ' + constellation.grammar + ' — ' +
        n + ' bound machine' + (n === 1 ? '' : 's') +
        (missing_ ? ' (' + missing_ + ' not in this corpus)' : '');
    }
    host.hidden = constellationDismissed;
  }

  function drawConstellation() {
    var g = $('g-constellation');
    if (!g) return;
    clear(g);
    if (!constellation || constellation.nodes.length < 2) return;
    var ids = constellation.nodes;
    for (var i = 0; i < ids.length - 1; i++) {
      var a = bars[ids[i]], b = bars[ids[i + 1]];
      if (!a || !b || a === b) continue;
      var ax = clamp(X(year), a.xs, Math.max(a.xs + 2, a.xRight));
      var bx = clamp(X(year), b.xs, Math.max(b.xs + 2, b.xRight));
      var ay = a.cy, by = b.cy;
      var dx = bx - ax, dy = by - ay;
      var len = Math.hypot(dx, dy) || 1;
      var bow = Math.min(46, Math.max(14, len * 0.22));
      var mx = (ax + bx) / 2 + (-dy / len) * bow;
      var my = (ay + by) / 2 + (dx / len) * bow;
      var d = 'M' + r2(ax) + ' ' + r2(ay) + 'Q' + r2(mx) + ' ' + r2(my) + ' ' + r2(bx) + ' ' + r2(by);
      g.appendChild(S('path', { class: 'cons-glow', d: d }));
      g.appendChild(S('path', { class: 'cons-arc', d: d }));
    }
  }

  /* The walk used to read its own position back out of `year`, which setYear
     rounds to a whole year for the readout. Wherever one step advanced less
     than half a year the rounding cancelled it and the next tick started from
     the same integer — a standstill, not a slow patch. That is precisely the
     2000–2050 band, the widest allocation on the warped scale (0.48 years per
     step), so every walk stalled on the doorstep of the prophecy zone and no
     reader ever saw 2126. The cursor is a float now and lives here; `year` is
     what it prints, never where it is. */
  function startWalk() {
    var reduce = reducedMotion();
    var stepF = reduce ? 0.002 : 0.0022;
    var everyMs = reduce ? 160 : 60;
    var b = $('tgl-walk');
    b.classList.add('is-on');
    b.setAttribute('aria-pressed', 'true');
    b.textContent = 'Stop';

    followSuspended = false;          // pressing play hands the reins back
    walkF = frac(year);
    if (walkF >= 1) walkF = 0;        // at the end, Walk starts the map over

    walkTimer = setInterval(function () {
      walkF += stepF;
      if (walkF >= 1) { walkF = 1; setYear(YMAX); stopWalk(); return; }
      setYear(unfrac(walkF));
    }, everyMs);
    followYear(true);
  }

  function stopWalk() {
    if (!walkTimer) return;
    clearInterval(walkTimer);
    walkTimer = null;
    var b = $('tgl-walk');
    b.classList.remove('is-on');
    b.setAttribute('aria-pressed', 'false');
    b.textContent = 'Walk';
  }

  /* Draw, then draw once more if the first pass changed the available width —
     a vertical scrollbar appearing on the first render would otherwise leave
     the viewBox a few pixels wider than the box it is rendered into. The
     comparison is against `availW`, the frame; `mapW` may deliberately exceed
     it (MIN_MAP_W) and comparing to that would redraw twice, every time. */
  function fit() {
    drawMap();
    drawAxis();
    var w = $('mapscroll').clientWidth;
    if (w && Math.abs(w - availW) > 2) { drawMap(); drawAxis(); }
  }

  // ------------------------------------------------- horizontal follow

  /* On a narrow frame the map is wider than its window, so the year under the
     playhead can be off to the right. The frame follows the cursor and keeps
     it about two-fifths in — far enough left to see where the walk has been,
     far enough right to see what is coming. No smooth-scroll: this fires on
     every walk tick, and an animated scroll would be permanently chasing its
     own tail (which is also what `prefers-reduced-motion` asks us not to do). */
  function followYear(force) {
    var host = $('mapscroll');
    if (!host) return;
    var view = host.clientWidth;
    var max = (host.scrollWidth || 0) - view;
    if (!view || max <= 1) return;                 // the map fits; nothing to follow
    if (followSuspended && !force) return;
    var target = clamp(X(year) - view * 0.4, 0, max);
    if (Math.abs(host.scrollLeft - target) < 1) return;
    programmaticLeft = target;
    host.scrollLeft = target;
    syncAxisScroll();
  }

  function syncAxisScroll() {
    var host = $('mapscroll'), ax = $('axiswrap');
    if (host && ax && ax.scrollLeft !== host.scrollLeft) ax.scrollLeft = host.scrollLeft;
  }

  function wireHScroll() {
    var host = $('mapscroll'), ax = $('axiswrap');
    if (!host || !ax) return;
    host.addEventListener('scroll', function () {
      // a pan the reader did themselves parks the auto-follow until they play
      if (Math.abs(host.scrollLeft - programmaticLeft) > 1) followSuspended = true;
      syncAxisScroll();
    });
    ax.addEventListener('scroll', function () {
      if (host.scrollLeft === ax.scrollLeft) return;
      followSuspended = true;
      host.scrollLeft = ax.scrollLeft;
    });
  }

  function relayout() {
    fit();
    markPins();
    paint();
  }

  /* =====================================================================
     The ask cartouche — in-Atlas inquiry + Calvino story (plan §18.1b)

     Contract with the trunk API (built in parallel, WS0):
       POST <endpoint>  {question, head:"query"|"story", register?, pivot_year?}
       →  HeadResult { text, cited_card_ids[], trace_id,
                       sidecar: { atlas_view, inline_citations:{verified,
                                  unverified}, narrator?, ontological_path? } }

     Three rules this surface holds itself to:
       1. The map answers, not the panel. Every response applies its own
          atlas_view to the live map at once — same constellation machinery a
          deep link uses, no reload.
       2. Nothing is re-run to show provenance. Replay is a rendering of the
          record the response already carries (plan §18.1: "replay is a
          rendering of the existing record, never a re-run").
       3. It degrades honestly. No endpoint, no fixture, a malformed payload —
          each says what happened and what would fix it. It never invents.
     ===================================================================== */

  /* PRD §193–246: each era narrates in the cognitive register that era
     produced. Windows are the PRD's; the last one carries anything later. */
  var NARRATORS = [
    { id: 'wanderer',      name: 'The Wanderer',      from: 1000, to: 1500, note: 'traveler-chronicle' },
    { id: 'chronicler',    name: 'The Chronicler',    from: 1500, to: 1800, note: 'encyclopedic, observational' },
    { id: 'historian',     name: 'The Historian',     from: 1800, to: 2000, note: 'narrative-synthetic' },
    { id: 'documentarian', name: 'The Documentarian', from: 2000, to: 2100, note: 'embedded, political' },
    { id: 'cartographer',  name: 'The Cartographer',  from: 2100, to: 2276, note: 'temporal-geographic synthesist' }
  ];

  var askOpen = false;
  var askMode = 'query';        // 'query' | 'story'
  var askBusy = false;
  var askResult = null;         // the HeadResult currently rendered
  var replay = null;            // { stations, i, timer, playing, grammar, bannerWas }

  function narratorById(id) {
    for (var i = 0; i < NARRATORS.length; i++) if (NARRATORS[i].id === id) return NARRATORS[i];
    return null;
  }

  function narratorForYear(y) {
    var pick = NARRATORS[0];
    for (var i = 0; i < NARRATORS.length; i++) if (y >= NARRATORS[i].from) pick = NARRATORS[i];
    return pick;
  }

  function askIsMock() {
    return new URLSearchParams(location.search).get('mockask') === '1';
  }

  /* Same-origin first. The 8642 dev server serves these static files while the
     Worker runs separately on 8787, so that one pairing — and only that one —
     gets a second candidate. Anywhere else, a single endpoint and an honest
     failure is better than probing hosts nobody asked us to probe. */
  function askEndpoints() {
    var urls = ['/api/ask'];
    var h = location.hostname, p = location.port;
    if ((h === 'localhost' || h === '127.0.0.1') && p === '8642') {
      urls.push('http://127.0.0.1:8787/api/ask');
    }
    return urls;
  }

  function askEndpointLabel() {
    if (askIsMock()) return 'mock';
    var u = askEndpoints();
    return u.length > 1 ? u[0] + ' → :8787' : u[0];
  }

  // ---------------------------------------------------------- ask: chrome

  function setAskOpen(on) {
    askOpen = !!on;
    var host = $('ask');
    if (host) host.hidden = !askOpen;
    $('stage').classList.toggle('has-ask', askOpen);
    setToggleBtn('tgl-ask', askOpen);
    if (!askOpen) replayStop();
    relayout();
    scheduleURLUpdate();
    if (askOpen) {
      var q = $('ask-q');
      if (q && !q.value) q.focus();
    }
  }

  function setAskMode(mode) {
    askMode = (mode === 'story') ? 'story' : 'query';
    var isStory = askMode === 'story';
    var mq = $('ask-mode-query'), ms = $('ask-mode-story');
    if (mq) { mq.classList.toggle('is-on', !isStory); mq.setAttribute('aria-pressed', String(!isStory)); }
    if (ms) { ms.classList.toggle('is-on', isStory); ms.setAttribute('aria-pressed', String(isStory)); }
    var nw = $('ask-narrator-wrap');
    if (nw) nw.hidden = !isStory;
    var send = $('ask-send');
    if (send) send.textContent = isStory ? 'Tell the story' : 'Ask the map';
    var q = $('ask-q');
    if (q) {
      q.placeholder = isStory
        ? 'Tell the story of a place that learned standing is portable.'
        : 'What holds up the machines that print leading-edge logic?';
    }
    var lab = $('ask-q-lab');
    if (lab) lab.textContent = isStory ? 'what to tell' : 'question';
    renderNarratorNote();
    renderAskContext();
    renderPrefill();
  }

  function renderAskContext() {
    var el = $('ask-ctx');
    if (!el) return;
    el.textContent = askMode + ' head · pivot ' + Math.round(year) + ' · ' + askEndpointLabel();
  }

  function renderNarratorNote() {
    var sel = $('ask-narrator'), note = $('ask-narrator-note');
    if (!sel || !note) return;
    var chosen = sel.value ? narratorById(sel.value) : null;
    if (chosen) {
      note.innerHTML = '<b>' + esc(chosen.name) + '</b> · ' + esc(chosen.note) +
        ' · ' + chosen.from + '–' + chosen.to;
    } else {
      var auto = narratorForYear(Math.round(year));
      note.innerHTML = Math.round(year) + ' → <b>' + esc(auto.name) + '</b> · ' + esc(auto.note);
    }
  }

  function currentNarrator() {
    var sel = $('ask-narrator');
    var chosen = (sel && sel.value) ? narratorById(sel.value) : null;
    return chosen || narratorForYear(Math.round(year));
  }

  // -------------------------------------------------------- ask: prefill

  /* A selection is a question waiting to be asked. Prefill only — it fills the
     box and hands focus back; it never sends on your behalf. */
  function renderPrefill() {
    var host = $('ask-prefill');
    if (!host) return;
    clear(host);

    var cand = candidateOf(selected);
    if (cand) {
      host.hidden = false;
      var cb = document.createElement('button');
      cb.type = 'button';
      cb.className = 'pfill';
      cb.innerHTML = 'ask what arms this' +
        '<span class="pfill__for">' + esc(truncate(candLabel(cand), 30)) + ' · ' + esc(cand.year) + '</span>';
      cb.addEventListener('click', function () {
        setAskMode('query');
        var qq = $('ask-q');
        if (qq) { qq.value = candidateQuestion(cand); qq.focus(); }
        syncSendState();
      });
      host.appendChild(cb);
      return;
    }

    var m = selected ? byId[selected] : null;
    if (!m) { host.hidden = true; return; }
    host.hidden = false;
    var isPlace = !!m.place;
    var defs = [
      { mode: 'query', label: isPlace ? 'explain this place' : 'explain this machine' },
      { mode: 'story', label: isPlace ? "tell this place's story" : "tell this machine's story" }
    ];
    defs.forEach(function (d) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'pfill';
      b.innerHTML = esc(d.label) +
        '<span class="pfill__for">' + esc(truncate(m.name || m.id, 30)) + ' · ' + Math.round(year) + '</span>';
      b.addEventListener('click', function () {
        setAskMode(d.mode);
        var q = $('ask-q');
        if (q) { q.value = prefillText(d.mode, m); q.focus(); }
        syncSendState();
      });
      host.appendChild(b);
    });
  }

  function prefillText(mode, m) {
    var name = m.name || m.id;
    var y = Math.round(year);
    var kind = m.place ? 'place' : 'machine';
    if (mode === 'story') {
      return 'Tell the story of ' + name + ' in ' + y +
        ' — from inside it, constrained to what this ' + kind + ' had made thinkable by then.';
    }
    return 'Explain ' + name + ' as it stood in ' + y +
      ' — what it does, what it is coupled to, and what strains it.';
  }

  // ------------------------------------------------------------ ask: send

  function syncSendState() {
    var send = $('ask-send'), q = $('ask-q');
    if (!send || !q) return;
    send.disabled = askBusy || !q.value.trim();
  }

  function askStatus(text, working) {
    var el = $('ask-status');
    if (!el) return;
    el.textContent = text || '';
    el.classList.toggle('is-work', !!working);
  }

  function doAsk() {
    var q = $('ask-q');
    if (!q || askBusy) return;
    var question = q.value.trim();
    if (!question) return;

    var body = { question: question, head: askMode, pivot_year: Math.round(year) };
    if (askMode === 'story') body.register = currentNarrator().id;

    askBusy = true;
    syncSendState();
    replayStop();
    askStatus(askMode === 'story' ? 'Composing…' : 'Reading the corpus…', true);
    clear($('ask-out'));

    postAsk(body).then(function (res) {
      askBusy = false;
      syncSendState();
      if (!res || typeof res.text !== 'string') {
        throw new Error('the answer service replied without a text field');
      }
      renderAnswer(res, body);
      // the live region does the announcing; the answer itself is below it
      askStatus(replay && replay.stations.length
        ? 'Answered — the map is showing the path, ' + replay.stations.length + ' stations.'
        : 'Answered.');
    }).catch(function (e) {
      askBusy = false;
      syncSendState();
      askStatus('');
      renderAskFailure(e, body);
    });
  }

  function postAsk(body) {
    if (askIsMock()) return mockAsk(body);
    var urls = askEndpoints();
    var i = 0, lastErr = null;
    function attempt() {
      if (i >= urls.length) {
        return Promise.reject(lastErr || new Error('no answer service reachable'));
      }
      var url = urls[i++];
      return fetch(url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      }).then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status + ' from ' + url);
        return r.json();
      }).catch(function (e) {
        lastErr = new Error(String(e && e.message ? e.message : e) + ' (' + url + ')');
        return attempt();
      });
    }
    return attempt();
  }

  function mockAsk(body) {
    return fetch('./fixture/ask_responses.json', { cache: 'no-store' })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status + ' for fixture/ask_responses.json');
        return r.json();
      })
      .then(function (j) {
        var rec = j && j.responses && j.responses[body.head];
        if (!rec) throw new Error('fixture/ask_responses.json carries no canned ' + body.head + ' response');
        var d = num(j.delay_ms, 250);
        return new Promise(function (res) { setTimeout(function () { res(rec); }, d); });
      });
  }

  function renderAskFailure(e, body) {
    var host = $('ask-out');
    replay = null;                       // the traverse it belonged to is gone
    if (!host) return;
    var msg = String(e && e.message ? e.message : e);
    var where = askIsMock() ? 'fixture/ask_responses.json' : askEndpoints().join(' then ');
    host.innerHTML = '<div class="absent">' +
      '<b>No answer.</b> The Atlas asked ' + esc(where) + ' for a ' + esc(body.head) +
      ' response and got: ' + esc(msg) + '.<br><br>' +
      (askIsMock()
        ? 'Serve the site over HTTP and confirm the fixture file parses.'
        : 'Start the trunk API on this host, or reopen this page with <b>?mockask=1</b> to work ' +
          'from the canned responses in <b>fixture/ask_responses.json</b>.') +
      '<br><br>The map is untouched — nothing below it depends on the answer service.' +
      '</div>';
  }

  // -------------------------------------------------- ask: reading a result

  /* Where the path lives, in order of authority: an explicit §16 ontological
     path; else the nodes the atlas_view itself names; else citation order,
     which is a reading order and is labelled as one, not as a path. */
  function pathOf(res) {
    var sc = (res && res.sidecar) || {};
    var op = sc.ontological_path;
    var ids = null, grammar = null;

    if (op && typeof op === 'object') {
      grammar = op.grammar || op.id || null;
      var raw = op.nodes || op.bound_nodes;
      if (Array.isArray(raw) && raw.length) {
        ids = raw.map(function (n) {
          return (typeof n === 'string') ? n : ((n && (n.id || n.card_id)) || '');
        }).filter(Boolean);
        if (ids.length) return { grammar: grammar || 'ontological path', nodes: ids, source: 'path' };
      }
    }

    if (sc.atlas_view) {
      var u = safeURL(sc.atlas_view);
      if (u) {
        var np = u.searchParams.get('nodes');
        var g = u.searchParams.get('grammar');
        if (np) {
          ids = np.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
          if (ids.length) return { grammar: g || grammar || 'bound nodes', nodes: ids, source: 'atlas_view' };
        }
      }
    }

    if (Array.isArray(res && res.cited_card_ids) && res.cited_card_ids.length) {
      return { grammar: 'citation order', nodes: res.cited_card_ids.slice(), source: 'citations' };
    }
    return { grammar: null, nodes: [], source: 'none' };
  }

  function safeURL(v) {
    try { return new URL(v, location.href); } catch (e) { return null; }
  }

  /* Citation entries are normalised rather than assumed: the head contract is
     still being written next door, so a bare id string and a {card_id, claim}
     object are both accepted and both render. */
  function citationEntries(list) {
    if (!Array.isArray(list)) return [];
    return list.map(function (c) {
      if (typeof c === 'string') return { id: c, claim: '', reason: '', note: '' };
      if (!c || typeof c !== 'object') return null;
      return {
        id: c.card_id || c.id || c.card || '',
        claim: c.claim || c.quote || c.snippet || c.text || '',
        reason: c.reason || c.why || '',
        note: c.note || ''
      };
    }).filter(function (c) { return c && (c.id || c.claim); });
  }

  function paras(text) {
    return String(text || '').split(/\n\s*\n/).map(function (p) { return p.trim(); })
      .filter(Boolean).map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') ||
      '<p class="muted">The answer came back empty.</p>';
  }

  function narratorOf(res) {
    var n = res && res.sidecar && res.sidecar.narrator;
    if (!n) return null;
    if (typeof n === 'string') return narratorById(n) || { id: n, name: n, note: '', from: null, to: null };
    var known = narratorById(n.id);
    return {
      id: n.id || (known && known.id) || '',
      name: n.name || (known && known.name) || n.id || 'narrator',
      note: n.register || n.note || (known && known.note) || '',
      from: (Array.isArray(n.window) ? n.window[0] : null) || (known && known.from) || null,
      to: (Array.isArray(n.window) ? n.window[1] : null) || (known && known.to) || null
    };
  }

  // ------------------------------------------------- ask: render an answer

  function renderAnswer(res, body) {
    var host = $('ask-out');
    if (!host) return;
    askResult = res;

    var sc = res.sidecar || {};
    var path = pathOf(res);
    var narr = narratorOf(res);
    var isStory = body.head === 'story';
    var cits = sc.inline_citations || {};
    var verified = citationEntries(cits.verified);
    var unverified = citationEntries(cits.unverified);

    var h = '<div class="ans' + (isStory ? ' ans--story' : '') + '" id="ans">';

    // ---- level 0: the pronouncement
    h += '<div class="ans__badges">';
    h += '<span class="ans__head">' + esc(body.head) + '</span>';
    if (askIsMock()) h += '<span class="ans__flag" title="served from fixture/ask_responses.json">canned</span>';
    if (isStory && narr && body.register && narr.id && narr.id !== body.register) {
      h += '<span class="ans__flag">narrator fixed at ' + esc(narr.id) + '</span>';
    }
    if (res.trace_id) h += '<span class="ans__trace">' + esc(res.trace_id) + '</span>';
    h += '</div>';

    if (isStory && narr) {
      h += '<div class="ans__narr"><span class="ans__narrname">' + esc(narr.name) + '</span>' +
        (narr.note ? '<span class="ans__narrwin">' + esc(narr.note) + '</span>' : '') +
        (narr.from ? '<span class="ans__narrwin">' + narr.from + '–' + narr.to + '</span>' : '') +
        '</div>';
    }

    h += '<div class="ans__text">' + paras(res.text) + '</div>';

    // ---- level 1: the path
    h += '<details class="step" open><summary>The path <span class="step__n">' +
      (path.nodes.length ? path.nodes.length + (path.nodes.length === 1 ? ' station' : ' stations') : 'none recorded') +
      '</span><span class="step__lvl">level 1</span></summary><div>';

    h += '<p class="ans__q">' + esc(body.question) + '</p>';

    if (path.nodes.length) {
      h += '<p class="ans__grammar">' +
        (path.source === 'citations'
          ? '<em>no ontological path recorded — stepping the citations in the order they were made</em>'
          : 'walked as <b>' + esc(path.grammar) + '</b>' +
            (path.source === 'atlas_view' ? ' <em>(from the view, not a declared path)</em>' : '')) +
        '</p>';
      h += '<ol class="traverse" id="ask-traverse">';
      path.nodes.forEach(function (id, i) {
        var m = byId[id];
        var known = !!bars[id];
        h += '<li class="tv' + (known ? '' : ' tv--absent') + '" data-i="' + i + '"' +
          ' tabindex="0" role="button" aria-label="Go to station ' + (i + 1) + ', ' +
          esc(m ? (m.name || m.id) : shortName(id)) + '">' +
          '<span class="tv__n">' + (i + 1) + '</span>' +
          '<span class="tv__name">' + esc(m ? (m.name || m.id) : shortName(id)) + '</span>' +
          '<span class="tv__meta">' +
          (m ? '<i class="d-era d-era--' + esc(m.era || 'XX') + '">' + esc(m.era || '??') + '</i>' + esc(windowText(m))
             : 'not in this corpus') +
          '</span></li>';
      });
      h += '</ol>';

      h += '<div class="replay">' +
        '<div class="replay__ctl">' +
        '<button type="button" class="rbtn" id="ask-replay-play">▶ Replay the path</button>' +
        '<button type="button" class="rbtn rbtn--step" id="ask-replay-prev" aria-label="Previous station">‹</button>' +
        '<button type="button" class="rbtn rbtn--step" id="ask-replay-next" aria-label="Next station">›</button>' +
        '<span class="replay__count" id="ask-replay-count"></span>' +
        '</div>' +
        '<p class="replay__cap" id="ask-replay-cap" aria-live="polite"></p>' +
        '</div>';
    } else {
      h += '<p class="muted">This answer records no path and cites no cards, so there is ' +
        'nothing to walk. The map is unchanged.</p>';
    }

    if (sc.atlas_view) {
      h += '<div class="ans__links">' +
        '<button type="button" class="linkbtn" id="ask-copy-view" ' +
        'title="The view this answer was arrived at, exactly as the answer recorded it">' +
        '<span class="linkbtn__glyph" aria-hidden="true">◈</span>' +
        '<span id="ask-copy-view-lab">Copy prophecy link</span></button>' +
        '<a class="ans__open" href="' + esc(sc.atlas_view) + '" target="_blank" rel="noopener">open in a new tab ↗</a>' +
        '</div>';
    }
    h += '</div></details>';

    // ---- level 2: the material
    var nCit = verified.length + unverified.length;
    h += '<details class="step"><summary>The material <span class="step__n">' +
      (nCit ? verified.length + ' verified, ' + unverified.length + ' not' : 'no citations') +
      '</span><span class="step__lvl">level 2</span></summary><div>';
    if (!nCit) {
      h += '<p class="muted">This answer carries no inline citations. Treat every claim in it ' +
        'as ungrounded.</p>';
    } else {
      if (verified.length) {
        h += '<p class="cit__group">verified against the corpus</p>';
        h += verified.map(function (c) {
          var known = !!bars[c.id];
          return '<div class="cit">' +
            (c.id
              ? (known
                  ? '<button type="button" class="cit__id" data-goto="' + esc(c.id) + '">' + esc(shortName(c.id)) + '</button>'
                  : '<span class="cit__name">' + esc(shortName(c.id)) + '</span>')
              : '') +
            (c.claim ? '<p class="cit__claim">' + esc(c.claim) + '</p>' : '') +
            (c.note ? '<p class="cit__why">' + esc(c.note) + '</p>' : '') +
            '</div>';
        }).join('');
      }
      if (unverified.length) {
        h += '<p class="cit__group">claimed, not grounded</p>';
        h += unverified.map(function (c) {
          return '<div class="cit cit--un">' +
            (c.id ? '<span class="cit__name">' + esc(shortName(c.id)) + '</span>' : '') +
            (c.claim ? '<p class="cit__claim">' + esc(c.claim) + '</p>' : '') +
            (c.reason ? '<p class="cit__why">' + esc(c.reason) + '</p>' : '') +
            '</div>';
        }).join('');
      }
    }
    h += '</div></details>';

    // ---- level 3: the raw record, same idiom as the Selection pane
    h += '<details class="step"><summary>Raw response <span class="step__lvl">level 3</span></summary>' +
      '<pre class="raw">' + esc(JSON.stringify(res, null, 1)) + '</pre></details>';

    h += '</div>';
    host.innerHTML = h;

    // ---- the map answers: apply this response's own view, live, right now
    if (sc.atlas_view) applyAtlasView(sc.atlas_view);

    // ---- arm the replay over the same path the map is now showing
    armReplay(path);

    Array.prototype.forEach.call(host.querySelectorAll('[data-goto]'), function (el) {
      el.addEventListener('click', function (ev) {
        ev.preventDefault();
        select(el.getAttribute('data-goto'), true);
      });
    });
    var tv = $('ask-traverse');
    if (tv) {
      var jump = function (li) {
        if (!li) return;
        replayStop();
        replayGoto(parseInt(li.getAttribute('data-i'), 10));
      };
      tv.addEventListener('click', function (ev) {
        jump(ev.target.closest ? ev.target.closest('.tv') : null);
      });
      tv.addEventListener('keydown', function (ev) {
        if (ev.key !== 'Enter' && ev.key !== ' ') return;
        var li = ev.target.closest ? ev.target.closest('.tv') : null;
        if (li) { ev.preventDefault(); jump(li); }
      });
    }
    var cv = $('ask-copy-view');
    if (cv) cv.addEventListener('click', function () {
      var u = safeURL(sc.atlas_view);
      copyWithFeedback(u ? u.href : String(sc.atlas_view), cv, $('ask-copy-view-lab'));
    });
    var pb = $('ask-replay-play');
    if (pb) pb.addEventListener('click', function () {
      if (replay && replay.playing) replayStop(); else replayPlay();
    });
    var pv = $('ask-replay-prev');
    if (pv) pv.addEventListener('click', function () { replayStop(); replayGoto((replay ? replay.i : 0) - 1); });
    var nx = $('ask-replay-next');
    if (nx) nx.addEventListener('click', function () { replayStop(); replayGoto((replay ? replay.i : -1) + 1); });
  }

  /* Apply an atlas_view in place — year, selection, constellation — with no
     reload. Layer toggles in the link are deliberately ignored: which layers
     you have on is your setting, and an answer has no business reaching in and
     switching them off. */
  function applyAtlasView(v) {
    var u = safeURL(v);
    if (!u) return false;
    var p = u.searchParams;

    stopWalk();

    var qy = parseInt(p.get('y'), 10);
    if (!isFinite(qy)) qy = parseInt(p.get('year'), 10);
    if (isFinite(qy)) year = clamp(qy, YMIN, YMAX);

    var grammar = p.get('grammar');
    var nodesParam = p.get('nodes');
    if (grammar && nodesParam) {
      var ids = nodesParam.split(',').map(function (s) { return s.trim(); }).filter(Boolean);
      if (ids.length) {
        constellation = { grammar: grammar, nodes: ids };
        constellationDismissed = false;
      }
    }

    var sel = p.get('sel');
    if (sel && bars[sel]) selected = sel;

    renderDetail();
    renderPrefill();
    applyConstellationUI();
    paint();
    if (selected) scrollBarIntoView(selected);
    scheduleURLUpdate();
    return true;
  }

  function copyWithFeedback(text, btn, labEl) {
    if (!btn || !labEl) return;
    var base = labEl.getAttribute('data-base') || labEl.textContent;
    labEl.setAttribute('data-base', base);
    var report = function (ok) {
      labEl.textContent = ok ? 'Copied!' : 'Copy failed';
      btn.classList.toggle('linkbtn--ok', ok);
      setTimeout(function () {
        labEl.textContent = base;
        btn.classList.remove('linkbtn--ok');
      }, 1600);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { report(true); },
        function () { fallbackCopy(text, report); });
    } else {
      fallbackCopy(text, report);
    }
  }

  // ----------------------------------------------------------- ask: replay

  /* Replay v0 (plan §18.1c). The stations are the response's own path; playing
     it simply re-serves the constellation one node longer each tick, so the
     glow, the arcs and the dimming are the exact machinery a deep link uses.
     No fetches, no recomputation — the record is the animation. */
  function armReplay(path) {
    replayStop();
    if (!path || !path.nodes.length) { replay = null; syncReplayUI(); return; }
    replay = {
      grammar: path.grammar || 'bound nodes',
      stations: path.nodes.map(function (id) {
        return { id: id, known: !!bars[id], m: byId[id] || null };
      }),
      i: path.nodes.length - 1,          // the answer lands on the full path
      timer: null,
      playing: false,
      /* While a replay is stepping, the caption narrates and the banner would
         only say the same thing with a smaller number, so it is suppressed.
         `bannerWas` remembers the reader's own choice, captured once on the
         way in — re-reading it mid-replay would latch the suppressed value
         and the banner would never come back. */
      suppressing: false,
      bannerWas: constellationDismissed
    };
    renderCaption(null);
    syncReplayUI();
  }

  function replayStop() {
    if (!replay) return;
    if (replay.timer) { clearInterval(replay.timer); replay.timer = null; }
    replay.playing = false;
    syncReplayUI();
  }

  function replayPlay() {
    if (!replay || !replay.stations.length) return;
    stopWalk();
    if (replay.i >= replay.stations.length - 1) replay.i = -1;
    replay.playing = true;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var everyMs = reduce ? 1500 : 950;
    replayGoto(replay.i + 1);
    replay.timer = setInterval(function () {
      if (!replay) return;
      if (replay.i >= replay.stations.length - 1) { replayFinish(); return; }
      replayGoto(replay.i + 1);
    }, everyMs);
    syncReplayUI();
  }

  function replayGoto(i) {
    if (!replay || !replay.stations.length) return;
    replay.i = clamp(i, 0, replay.stations.length - 1);
    var upto = replay.stations.slice(0, replay.i + 1).map(function (s) { return s.id; });
    constellation = { grammar: replay.grammar, nodes: upto };
    if (!replay.suppressing) {
      replay.bannerWas = constellationDismissed;
      replay.suppressing = true;
    }
    constellationDismissed = true;
    applyConstellationUI();
    paint();
    var st = replay.stations[replay.i];
    if (st.known) scrollBarIntoView(st.id);
    renderCaption(st);
    syncReplayUI();
    var ans = $('ans');
    if (ans) ans.classList.remove('ans--landed');
  }

  function replayFinish() {
    if (!replay) return;
    if (replay.timer) { clearInterval(replay.timer); replay.timer = null; }
    replay.playing = false;
    replay.i = replay.stations.length - 1;
    constellation = { grammar: replay.grammar, nodes: replay.stations.map(function (s) { return s.id; }) };
    if (replay.suppressing) {
      constellationDismissed = replay.bannerWas;
      replay.suppressing = false;
    }
    applyConstellationUI();
    paint();
    scheduleURLUpdate();
    var cap = $('ask-replay-cap');
    if (cap) {
      cap.className = 'replay__cap replay__cap--done';
      cap.textContent = 'traverse complete — the pronouncement stands on ' +
        replay.stations.length + ' station' + (replay.stations.length === 1 ? '' : 's') + '.';
    }
    // it finishes on the pronouncement — bring it back into view
    var ans = $('ans');
    var scroller = $('ask');
    if (ans) ans.classList.add('ans--landed');
    if (ans && scroller && ans.offsetTop) {
      scroller.scrollTop = Math.max(0, ans.offsetTop - 12);
    }
    syncReplayUI();
  }

  function renderCaption(st) {
    var cap = $('ask-replay-cap');
    if (!cap) return;
    cap.className = 'replay__cap';
    clear(cap);
    if (!st) {
      cap.appendChild(document.createTextNode(
        'The map is showing the whole path. Replay walks it station by station.'));
      return;
    }
    if (!st.m) {
      var b0 = document.createElement('b');
      b0.textContent = shortName(st.id);
      cap.appendChild(b0);
      var w0 = document.createElement('span');
      w0.className = 'rc-win';
      w0.textContent = 'not in this corpus';
      cap.appendChild(w0);
      return;
    }
    var b = document.createElement('b');
    b.textContent = st.m.name || st.m.id;
    cap.appendChild(b);
    var era = document.createElement('i');
    era.className = 'd-era d-era--' + (st.m.era || 'XX');
    era.textContent = st.m.era || '??';
    cap.appendChild(era);
    var w = document.createElement('span');
    w.className = 'rc-win';
    w.textContent = windowText(st.m);
    cap.appendChild(w);
  }

  function syncReplayUI() {
    var play = $('ask-replay-play');
    var prev = $('ask-replay-prev');
    var next = $('ask-replay-next');
    var count = $('ask-replay-count');
    var n = replay ? replay.stations.length : 0;
    if (play) {
      play.textContent = (replay && replay.playing)
        ? '⏸ Pause'
        : ((replay && replay.i >= n - 1) ? '↻ Replay the path' : '▶ Replay the path');
      play.disabled = !n;
    }
    if (prev) prev.disabled = !n || (replay.i <= 0);
    if (next) next.disabled = !n || (replay.i >= n - 1);
    if (count) count.textContent = n ? ('station ' + (replay.i + 1) + ' / ' + n) : '';
    var tv = $('ask-traverse');
    if (tv) {
      Array.prototype.forEach.call(tv.querySelectorAll('.tv'), function (li) {
        var i = parseInt(li.getAttribute('data-i'), 10);
        li.classList.toggle('is-now', !!replay && i === replay.i);
        li.classList.toggle('is-past', !!replay && i < replay.i);
      });
    }
  }

  // ------------------------------------------------------------- ask: wire

  function initAsk() {
    var sel = $('ask-narrator');
    if (sel) {
      var opts = '<option value="">by year — the era\'s own voice</option>';
      NARRATORS.forEach(function (n) {
        opts += '<option value="' + esc(n.id) + '">' + esc(n.name) + ' · ' + n.from + '–' + n.to + '</option>';
      });
      sel.innerHTML = opts;
    }
    setAskMode('query');
    setToggleBtn('tgl-ask', askOpen);
    $('stage').classList.toggle('has-ask', askOpen);
    var host = $('ask');
    if (host) host.hidden = !askOpen;
    renderPrefill();
    syncSendState();
  }

  function wireAsk() {
    var t = $('tgl-ask');
    if (t) t.addEventListener('click', function () { setAskOpen(!askOpen); });
    var c = $('ask-close');
    if (c) c.addEventListener('click', function () { setAskOpen(false); });
    var mq = $('ask-mode-query');
    if (mq) mq.addEventListener('click', function () { setAskMode('query'); });
    var ms = $('ask-mode-story');
    if (ms) ms.addEventListener('click', function () { setAskMode('story'); });
    var nar = $('ask-narrator');
    if (nar) nar.addEventListener('change', renderNarratorNote);
    var send = $('ask-send');
    if (send) send.addEventListener('click', doAsk);
    var q = $('ask-q');
    if (q) {
      q.addEventListener('input', syncSendState);
      // Enter makes a paragraph; ⌘/Ctrl+Enter sends. This is a form for a
      // question, not a chat box, and it should not behave like one.
      q.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); doAsk(); }
      });
    }
  }

  // ------------------------------------------------------------------ boot

  function boot() {
    buildScale();
    loadAll().then(function () {
      renderLayerStatus();
      $('year-input').min = YMIN;
      $('year-input').max = YMAX;
      syncToggleUI();               // apply `layers` param before measure() sees the layout
      initLegend();                 // …and the legend's own fold, same reason
      fit();
      if (pendingSelect && bars[pendingSelect]) selected = pendingSelect;
      renderTopography();
      renderBriefs();
      renderDetail();
      initAsk();                    // ask cartouche: narrator menu, mode, prefill
      paint();
      applyConstellationUI();       // banner for `grammar` + `nodes`, if present
      wire();
      if (selected) scrollSelectedIntoView();
      followYear(true);             // open on the year asked for, not on 1200
    }).catch(function (e) {
      banner('The Atlas failed to start: <code>' + esc(e && e.message ? e.message : e) + '</code>');
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
