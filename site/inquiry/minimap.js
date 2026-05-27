// Minimap of retrieved cards as a force-directed SVG graph.
//
// Two render targets: the small inline one in the retrieval panel (#minimap),
// and the big modal version (#minimap-big). Both consume the same {nodes, edges}
// payload from /api/graph and reuse the shared simulation.

import * as d3 from "https://cdn.jsdelivr.net/npm/d3@7.9.0/+esm";

const ERA_COLORS = {
    MM:  "#6a3c64",
    DM:  "#355d70",
    LM:  "#4a6741",
    // anything else falls back to ink-mute
};
const BRIDGE_COLOR = "#7a7268";

// Currently displayed graph data — used when modal opens / branching fires.
let currentGraph = null;

// External hooks set via init().
let onNodeClickCb = null;
let attachHoverCb = null;


export function initMinimap({ onNodeClick, attachHover } = {}) {
    onNodeClickCb = onNodeClick || (() => {});
    // attachHover gets called with (DOMElement, cardDatum). The caller is
    // expected to wire whatever hover-tooltip mechanism they already have.
    // We use this (instead of a fire-once onHover) so the minimap doesn't
    // reinvent timer/tooltip logic that lives in app.js.
    attachHoverCb = attachHover || (() => {});
    // Wire small-→-big "click to expand"
    const $small = document.getElementById("minimap");
    $small.addEventListener("click", openModal);
    document.getElementById("minimap-modal-close").addEventListener("click", closeModal);
    document.getElementById("minimap-modal").addEventListener("click", (e) => {
        if (e.target.id === "minimap-modal") closeModal();
    });
}


// Cache of full card metadata keyed by id. Populated by hydrateBridgeNodes()
// so the tooltip for a bridge node can show its description.
const cardMetaCache = new Map();

export function primeCardMeta(card) {
    if (card && card.id) cardMetaCache.set(card.id, card);
}

async function hydrateBridgeNodes(nodes) {
    const missing = nodes
        .filter(n => !cardMetaCache.has(n.id) || !cardMetaCache.get(n.id).description)
        .map(n => n.id);
    if (!missing.length) return;
    try {
        const r = await fetch(`/api/cards?ids=${encodeURIComponent(missing.join(","))}`);
        if (!r.ok) return;
        const j = await r.json();
        for (const c of (j.cards || [])) cardMetaCache.set(c.id, c);
    } catch {}
}

export async function loadAndRenderMinimap(cardIds) {
    if (!cardIds || !cardIds.length) {
        renderEmpty();
        return;
    }
    const url = `/api/graph?ids=${encodeURIComponent(cardIds.join(","))}&bridges=1`;
    let data;
    try {
        const r = await fetch(url);
        if (!r.ok) throw new Error(`${r.status}`);
        data = await r.json();
    } catch (e) {
        renderEmpty(`Minimap unavailable (${e.message})`);
        return;
    }
    currentGraph = data;
    // Fetch descriptions for bridge nodes BEFORE rendering, so the very
    // first hover already has the rich tooltip — no race window where the
    // user sees a name-only popup.
    await hydrateBridgeNodes(data.nodes);

    renderInto(document.getElementById("minimap"), data, { width: 320, height: 220, mini: true });
    const $modal = document.getElementById("minimap-modal");
    if (!$modal.hidden) renderBig();
}

// Returns the best-known card object for a node id, merging cache.
export function lookupCardMeta(id, fallback) {
    return cardMetaCache.get(id) || fallback || null;
}


function renderEmpty(msg = "No retrievals yet.") {
    const $small = document.getElementById("minimap");
    $small.innerHTML = `<p class="poc-muted minimap__empty">${escapeHtml(msg)}</p>`;
}


function renderInto(container, graph, { width, height, mini }) {
    container.innerHTML = "";  // wipe prior render
    // Clone nodes/edges so d3 can mutate them without polluting state.
    const nodes = graph.nodes.map(n => ({ ...n }));
    const links = graph.edges.map(e => ({ ...e, source: e.source, target: e.target }));

    const svg = d3.select(container)
        .append("svg")
        .attr("class", "minimap__svg" + (mini ? " minimap__svg--mini" : ""))
        .attr("viewBox", `0 0 ${width} ${height}`)
        .attr("preserveAspectRatio", "xMidYMid meet");

    // Wrap drawing in a <g> so we can pan/zoom by setting its transform.
    const viewport = svg.append("g").attr("class", "minimap__viewport");

    // Edge group
    const link = viewport.append("g")
        .attr("class", "minimap__edges")
        .selectAll("line")
        .data(links)
        .join("line")
        .attr("class", d => {
            let cls = "minimap__edge";
            if (d.kind === "bridge" || d.bridge) cls += " minimap__edge--bridge";
            if (d.kind === "semantic") cls += " minimap__edge--semantic";
            return cls;
        })
        .attr("stroke-width", d => {
            if (d.kind === "semantic") return 1;
            return Math.min(3, 0.8 + Math.log2(1 + (d.shared || 1)));
        });

    // Node group
    const node = viewport.append("g")
        .attr("class", "minimap__nodes")
        .selectAll("g")
        .data(nodes, d => d.id)
        .join("g")
        .attr("class", d => "minimap__node"
            + (d.is_retrieved ? " minimap__node--retrieved" : "")
            + (d.is_bridge ? " minimap__node--bridge" : ""))
        .style("cursor", mini ? "pointer" : "default");

    node.append("circle")
        .attr("r", d => d.is_retrieved ? (mini ? 6 : 11) : (mini ? 4 : 8))
        .attr("fill", d => d.is_bridge ? BRIDGE_COLOR : (ERA_COLORS[d.era] || "#7a7268"))
        .attr("fill-opacity", d => d.is_bridge ? 0.5 : 0.95)
        .attr("stroke", d => d.is_bridge ? BRIDGE_COLOR : "#181613")
        .attr("stroke-width", d => d.is_retrieved ? 1.5 : 1)
        .attr("stroke-opacity", d => d.is_bridge ? 0.4 : 0.7);

    // Labels only on the big modal; mini version skips them (too cluttered).
    if (!mini) {
        node.append("text")
            .attr("dx", 14)
            .attr("dy", 4)
            .attr("font-size", 11)
            .attr("font-family", "var(--ff-sans)")
            .attr("fill", d => d.is_bridge ? "var(--ink-mute)" : "var(--ink-soft)")
            .text(d => d.name);
    }

    // Hover + click — wire on each node element.
    // Hover: delegate to the app-provided attachHover. It uses the same
    // proven hover-tooltip wiring that the retrieved-card list uses, so
    // hover behavior is consistent.
    node.each(function (d) {
        attachHoverCb(this, d);
    });
    // Click: open modal on mini, branch on the big graph.
    node.on("click", (event, d) => {
        event.stopPropagation();
        if (mini) { openModal(); return; }
        onNodeClickCb({ card: d });
    });

    // Force simulation — short tick budget so it converges quickly at small size.
    const sim = d3.forceSimulation(nodes)
        .force("charge", d3.forceManyBody().strength(mini ? -80 : -250))
        .force("center", d3.forceCenter(width / 2, height / 2))
        .force("link", d3.forceLink(links).id(d => d.id).distance(mini ? 40 : 110).strength(0.6))
        .force("collide", d3.forceCollide().radius(d => (d.is_retrieved ? (mini ? 8 : 14) : (mini ? 6 : 10))).strength(0.9))
        .on("tick", () => {
            link
                .attr("x1", d => clamp(d.source.x, 0, width))
                .attr("y1", d => clamp(d.source.y, 0, height))
                .attr("x2", d => clamp(d.target.x, 0, width))
                .attr("y2", d => clamp(d.target.y, 0, height));
            node.attr("transform", d => {
                d.x = clamp(d.x, 10, width - 10);
                d.y = clamp(d.y, 10, height - 10);
                return `translate(${d.x}, ${d.y})`;
            });
        });

    // Run a few hundred ticks synchronously so the small minimap doesn't wiggle.
    if (mini) {
        for (let i = 0; i < 220; i++) sim.tick();
        sim.stop();
        // Apply final positions.
        link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
        node.attr("transform", d => `translate(${d.x}, ${d.y})`);
    }

    // Zoom behavior. On modal: free scroll-zoom + drag-pan.
    // On mini: auto fit-to-bbox so all nodes are visible without scrolling.
    const zoom = d3.zoom()
        .scaleExtent(mini ? [0.5, 4] : [0.25, 8])
        .filter((event) => mini ? false : true)  // mini: ignore wheel/drag
        .on("zoom", (event) => {
            viewport.attr("transform", event.transform);
        });
    svg.call(zoom);

    function fitToNodes(pad = 14) {
        if (!nodes.length) return;
        let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
        for (const n of nodes) {
            if (n.x < minX) minX = n.x;
            if (n.y < minY) minY = n.y;
            if (n.x > maxX) maxX = n.x;
            if (n.y > maxY) maxY = n.y;
        }
        const bbW = Math.max(40, maxX - minX);
        const bbH = Math.max(40, maxY - minY);
        const scale = Math.min(
            (width  - pad * 2) / bbW,
            (height - pad * 2) / bbH,
            1.6,   // don't zoom past 1.6x even if graph is tiny
        );
        const tx = (width  - scale * (minX + maxX)) / 2;
        const ty = (height - scale * (minY + maxY)) / 2;
        svg.call(zoom.transform, d3.zoomIdentity.translate(tx, ty).scale(scale));
    }

    if (mini) {
        fitToNodes();
    } else {
        // For the big modal: let the user zoom freely, but start with a
        // fit-all transform so they see the whole graph first.
        sim.on("end", () => fitToNodes(40));
        // sim runs async; queue a fit after enough ticks too.
        setTimeout(() => fitToNodes(40), 400);
    }

    container._sim = sim;  // hold reference so it doesn't GC mid-tick
}


function clamp(v, lo, hi) {
    return Math.max(lo, Math.min(hi, v));
}
function escapeHtml(s) {
    return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}


// --- modal --------------------------------------------------------------

function openModal() {
    if (!currentGraph) return;
    const $m = document.getElementById("minimap-modal");
    $m.hidden = false;
    renderBig();
    // ESC to close
    document.addEventListener("keydown", _escHandler);
}
function closeModal() {
    document.getElementById("minimap-modal").hidden = true;
    document.removeEventListener("keydown", _escHandler);
}
function _escHandler(e) { if (e.key === "Escape") closeModal(); }

function renderBig() {
    if (!currentGraph) return;
    renderInto(document.getElementById("minimap-big"), currentGraph,
               { width: 900, height: 640, mini: false });
}
