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
  var SEGMENTS = [
    [1200, 1500, 0.10],
    [1500, 1700, 0.12],
    [1700, 1850, 0.14],
    [1850, 1950, 0.14],
    [1950, 2000, 0.14],
    [2000, 2050, 0.20],
    [2050, 2400, 0.16]
  ];

  var FILES = ['meta', 'machines', 'couplings', 'tensions', 'movers', 'series', 'briefs', 'ledger'];

  var ERAS = [
    { key: 'MM', name: 'Modernity', sub: 'dusk' },
    { key: 'DM', name: 'Divergence', sub: 'day' },
    { key: 'LM', name: 'Liveness', sub: 'dawn' }
  ];

  var PHASES = ['latent', 'loading', 'rupturing', 'resolved'];

  var ROW_H = 14;         // one packed row of life-bars
  var LANE_TOP = 24;      // room for the lane label
  var LANE_BOT = 12;
  var PAD_R = 18;
  var AXIS_H = 64;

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
  var showTensions = true, showHorizons = true, showPanel = true;
  var walkTimer = null;
  var SCALE = [];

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

  // ------------------------------------------------------------ time scale

  function buildScale() {
    SCALE = [];
    var kept = [], total = 0, i, s, a, b, w;
    for (i = 0; i < SEGMENTS.length; i++) {
      s = SEGMENTS[i];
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
    var useFixture = params.get('fixture') === '1';
    var base = useFixture ? './fixture/' : './data/';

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
      ['machines', 'couplings', 'tensions', 'movers', 'series', 'briefs', 'ledger']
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

      applyURLParams(params);

      chromeLine(useFixture);
    });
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
    }

    pendingSelect = params.get('sel') || null;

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
    setToggleBtn('tgl-panel', showPanel);
    $('stage').classList.toggle('no-panel', !showPanel);
  }

  function serializeState() {
    var sp = new URLSearchParams();
    var cur = new URLSearchParams(location.search);
    if (cur.get('fixture')) sp.set('fixture', cur.get('fixture'));
    sp.set('y', String(Math.round(year)));
    if (selected) sp.set('sel', selected);
    if (!(showTensions && showHorizons && showPanel)) {
      var active = [];
      if (showTensions) active.push('tensions');
      if (showHorizons) active.push('horizons');
      if (showPanel) active.push('panel');
      sp.set('layers', active.join(','));
    }
    if (constellation && constellation.nodes && constellation.nodes.length) {
      sp.set('grammar', constellation.grammar);
      sp.set('nodes', constellation.nodes.join(','));
    }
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

  function chromeLine(useFixture) {
    var bits = [];
    if (D.meta) {
      if (D.meta.corpus_cards !== undefined && D.meta.corpus_cards !== null) bits.push(D.meta.corpus_cards + ' cards');
      if (D.meta.generated) bits.push(D.meta.generated);
    }
    bits.push(YMIN + '–' + YMAX);
    if (useFixture) bits.push('FIXTURE');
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
    mapW = Math.max(360, host.clientWidth || 810);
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

  function tickYears() {
    var out = [];
    for (var i = 0; i < SCALE.length; i++) { out.push(SCALE[i].a); }
    out.push(SCALE[SCALE.length - 1].b);
    var extra = [1300, 1400, 1600, 1750, 1800, 1900, 2100, 2200, 2300];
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

    var total = 0;
    lanes.forEach(function (L) { total += LANE_TOP + L.rows * ROW_H + LANE_BOT; });

    var avail = $('mapscroll').clientHeight || 0;
    var slack = Math.max(0, avail - total - 2);
    var perLane = lanes.length ? slack / lanes.length : 0;

    var y = 0;
    lanes.forEach(function (L) {
      L.y0 = y;
      L.h = LANE_TOP + L.rows * ROW_H + LANE_BOT + perLane;
      y += L.h;
    });
    var H = Math.max(120, y);

    svg.setAttribute('viewBox', '0 0 ' + mapW + ' ' + r2(H));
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
    var gTension = S('g', { id: 'g-tensions' });
    var gCoup = S('g', { id: 'g-couplings' });
    var gConst = S('g', { id: 'g-constellation' });
    var gPlay = S('g', { id: 'g-play' });
    [gLanes, gGrid, gFuture, gHorizon, gBars, gTension, gCoup, gConst, gPlay].forEach(function (g) { svg.appendChild(g); });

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
      }, L.key));
      gLanes.appendChild(S('text', { class: 'lane-sub', x: 34, y: r2(L.y0) + 15 }, L.name + ' · ' + L.sub));
      gLanes.appendChild(S('text', { class: 'lane-count', x: 10, y: r2(L.y0) + 27 }, L.list.length + ' cards'));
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
        if (g.open !== null && g.open > g.xe + 1) {
          node.appendChild(S('line', {
            class: 'm-open', x1: r2(g.xe), y1: r2(cy), x2: r2(Math.min(g.open, right)), y2: r2(cy)
          }));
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

        gBars.appendChild(node);
        bars[m.id] = {
          node: node, cy: cy, bh: bh, xs: g.xs, xe: g.xe,
          xRight: g.open !== null ? Math.min(g.open, right) : g.xe,
          era: m.era, m: m
        };
      });
    });

    // --- playhead
    gPlay.appendChild(S('line', { class: 'play-line', id: 'play-line', x1: 0, y1: 0, x2: 0, y2: r2(H) }));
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
      class: 'future-lab halo', x: x0 + 6, y: 12
    }, 'unsurveyed — the prophecy zone'));
  }

  // ------------------------------------------------------------- draw axis

  function drawAxis() {
    var svg = $('axis');
    clear(svg);
    svg.setAttribute('viewBox', '0 0 ' + mapW + ' ' + AXIS_H);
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
    var lastLabel = -1e9;
    tickYears().forEach(function (ty) {
      var x = r2(X(ty)) + 0.5;
      var isMajor = majors.indexOf(ty) >= 0;
      svg.appendChild(S('line', {
        class: 'ax-tick' + (isMajor ? ' ax-tick--major' : ''),
        x1: x, y1: RULE_Y, x2: x, y2: RULE_Y + (isMajor ? 7 : 4)
      }));
      if (x - lastLabel > 34) {
        svg.appendChild(S('text', {
          class: 'ax-lab' + (isMajor ? ' ax-lab--major' : ''),
          x: x, y: RULE_Y + 17, 'text-anchor': 'middle'
        }, String(ty)));
        lastLabel = x;
      }
    });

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

  function paint() {
    var counts = { alive: 0, gestating: 0, dead: 0, unborn: 0 };
    var eraWeight = { MM: 0, DM: 0, LM: 0 };

    var constNodes = null;
    if (constellation && constellation.nodes.length) {
      constNodes = Object.create(null);
      constellation.nodes.forEach(function (id) { constNodes[id] = true; });
    }

    (D.machines || []).forEach(function (m) {
      var st = stateOf(m, year);
      counts[st] = (counts[st] || 0) + 1;
      var rec = bars[m.id];
      if (rec) {
        var cls = 'm m--' + (m.era || 'XX') + ' m--' + st;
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

    drawTensions();
    drawCouplings(selected || hovered);
    drawConstellation();
    paintSparklines();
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

  function scrollSelectedIntoView() {
    if (!selected || !bars[selected]) return;
    var host = $('mapscroll');
    var cy = bars[selected].cy;
    if (cy < host.scrollTop + 20 || cy > host.scrollTop + host.clientHeight - 20) {
      host.scrollTop = Math.max(0, cy - host.clientHeight / 2);
    }
  }

  function select(id, scrollTo) {
    selected = (id && bars[id]) ? id : null;
    renderDetail();
    paint();
    if (selected && scrollTo) scrollSelectedIntoView();
    scheduleURLUpdate();
  }

  function setYear(y) {
    year = clamp(Math.round(y), YMIN, YMAX);
    paint();
    if (selected) renderDetail();
    scheduleURLUpdate();
  }

  // ---------------------------------------------------------------- events

  function wire() {
    var map = $('map');

    map.addEventListener('pointerover', function (e) {
      var g = e.target.closest ? e.target.closest('.m') : null;
      var id = g ? g.getAttribute('data-id') : null;
      if (id !== hovered) { hovered = id; paint(); }
    });
    map.addEventListener('pointerleave', function () {
      if (hovered) { hovered = null; paint(); }
    });
    map.addEventListener('click', function (e) {
      var g = e.target.closest ? e.target.closest('.m') : null;
      select(g ? g.getAttribute('data-id') : null, false);
    });
    map.addEventListener('focusin', function (e) {
      var g = e.target.closest ? e.target.closest('.m') : null;
      var id = g ? g.getAttribute('data-id') : null;
      if (id && id !== hovered) { hovered = id; paint(); }
    });
    map.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      var g = e.target.closest ? e.target.closest('.m') : null;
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

  function startWalk() {
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var stepF = reduce ? 0.002 : 0.0022;
    var everyMs = reduce ? 160 : 60;
    var b = $('tgl-walk');
    b.classList.add('is-on');
    b.setAttribute('aria-pressed', 'true');
    b.textContent = 'Stop';
    walkTimer = setInterval(function () {
      var f = frac(year) + stepF;
      if (f >= 1) { setYear(YMAX); stopWalk(); return; }
      setYear(unfrac(f));
    }, everyMs);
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
     the viewBox a few pixels wider than the box it is rendered into. */
  function fit() {
    drawMap();
    drawAxis();
    var w = $('mapscroll').clientWidth;
    if (w && Math.abs(w - mapW) > 2) { drawMap(); drawAxis(); }
  }

  function relayout() {
    fit();
    markPins();
    paint();
  }

  // ------------------------------------------------------------------ boot

  function boot() {
    buildScale();
    loadAll().then(function () {
      renderLayerStatus();
      $('year-input').min = YMIN;
      $('year-input').max = YMAX;
      syncToggleUI();               // apply `layers` param before measure() sees the layout
      fit();
      if (pendingSelect && bars[pendingSelect]) selected = pendingSelect;
      renderTopography();
      renderBriefs();
      renderDetail();
      paint();
      applyConstellationUI();       // banner for `grammar` + `nodes`, if present
      wire();
      if (selected) scrollSelectedIntoView();
      if (window.innerWidth >= 1100) $('legend').open = true;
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
