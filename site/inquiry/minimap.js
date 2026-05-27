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
let onNodeHoverCb = null;


export function initMinimap({ onNodeClick, onNodeHover } = {}) {
    onNodeClickCb = onNodeClick || (() => {});
    onNodeHoverCb = onNodeHover || (() => {});
    // Wire small-→-big "click to expand"
    const $small = document.getElementById("minimap");
    $small.addEventListener("click", openModal);
    document.getElementById("minimap-modal-close").addEventListener("click", closeModal);
    document.getElementById("minimap-modal").addEventListener("click", (e) => {
        if (e.target.id === "minimap-modal") closeModal();
    });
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
    renderInto(document.getElementById("minimap"), data, { width: 320, height: 220, mini: true });
    // If the modal is open, re-render it too.
    const $modal = document.getElementById("minimap-modal");
    if (!$modal.hidden) renderBig();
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

    // Edge group
    const link = svg.append("g")
        .attr("class", "minimap__edges")
        .selectAll("line")
        .data(links)
        .join("line")
        .attr("class", d => "minimap__edge" + (d.bridge ? " minimap__edge--bridge" : ""))
        .attr("stroke-width", d => Math.min(3, 0.8 + Math.log2(1 + (d.shared || 1))));

    // Node group
    const node = svg.append("g")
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
    node.on("mouseenter", (event, d) => onNodeHoverCb({ event, card: d, scope: container }))
        .on("mouseleave", () => onNodeHoverCb(null))
        .on("click", (event, d) => {
            event.stopPropagation();
            // Mini: defer to clicking-the-minimap (opens modal). Big: branch.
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
        for (let i = 0; i < 180; i++) sim.tick();
        sim.stop();
        // Apply final positions.
        link.attr("x1", d => d.source.x).attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x).attr("y2", d => d.target.y);
        node.attr("transform", d => `translate(${d.x}, ${d.y})`);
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
