// Logbook page — browse, export, import, delete saved inquiries.
// All data lives in localStorage["prime-radiant-logbook"]; never touches a server.

import { marked } from "https://cdn.jsdelivr.net/npm/marked@12.0.2/+esm";

const STORAGE_KEY = "prime-radiant-logbook";
const $list = document.getElementById("lb-list");
const $status = document.getElementById("lb-status");
const $counts = document.getElementById("lb-counts");
const $exportAll = document.getElementById("lb-export-all");
const $clearAll = document.getElementById("lb-clear-all");
const $import = document.getElementById("lb-import");


function loadAll() {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]"); }
    catch { return []; }
}
function saveAll(arr) {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(arr));
}

function escapeHtml(s) {
    return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
}

function formatTime(iso) {
    try {
        const d = new Date(iso);
        return d.toLocaleString(undefined, {
            year: "numeric", month: "short", day: "numeric",
            hour: "2-digit", minute: "2-digit",
        });
    } catch { return iso; }
}

function slugify(s) {
    return String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40);
}


// --- Markdown serialization ----------------------------------------------

const MD_HEADER = "<!-- prime-radiant-inquiry -->";

function inquiryToMarkdown(inq) {
    const lines = [];
    const firstUser = inq.messages.find(m => m.role === "user");
    const title = firstUser ? firstUser.content.replace(/\s+/g, " ").slice(0, 80) : "(empty)";
    lines.push(MD_HEADER);
    lines.push(`<!-- id: ${inq.id} -->`);
    lines.push(`<!-- started: ${inq.started_at} -->`);
    lines.push(`<!-- updated: ${inq.updated_at} -->`);
    lines.push("");
    lines.push(`# Prime Radiant Inquiry — ${formatTime(inq.started_at)}`);
    lines.push("");
    lines.push(`> *${title}…*`);
    lines.push("");

    for (let i = 0; i < inq.messages.length; i++) {
        const m = inq.messages[i];
        if (m.role === "user") {
            lines.push(`## You — turn ${countUserTurnsUpTo(inq.messages, i)}`);
            lines.push("");
            lines.push(m.content);
            lines.push("");
        } else if (m.role === "assistant") {
            const iters = typeof m.iters === "number" ? ` · ${m.iters} agentic retrieval${m.iters === 1 ? "" : "s"}` : "";
            const mode = m.mode ? ` · mode: ${m.mode}` : "";
            lines.push(`## Prime Radiant${mode}${iters}`);
            lines.push("");
            lines.push(m.content);
            lines.push("");
            if (m.retrievalSteps && m.retrievalSteps.length) {
                lines.push("<details><summary>Retrieval steps</summary>");
                lines.push("");
                for (const s of m.retrievalSteps) {
                    const label = s.is_initial ? "Initial retrieval" : `Follow-up #${s.iter}`;
                    lines.push(`**${label}** — \`${s.query}\``);
                    if (s.card_ids && s.card_ids.length) {
                        for (const id of s.card_ids) lines.push(`  - \`${id}\``);
                    }
                    lines.push("");
                }
                lines.push("</details>");
                lines.push("");
            }
        }
    }
    return lines.join("\n");
}

function countUserTurnsUpTo(messages, idx) {
    let n = 0;
    for (let i = 0; i <= idx; i++) if (messages[i].role === "user") n++;
    return n;
}

// Parse a Markdown export back into an inquiry record. Tolerates manual edits.
function markdownToInquiry(md) {
    if (!md.includes(MD_HEADER)) return null;
    const idMatch = md.match(/<!--\s*id:\s*([^\s>-][^>]*?)\s*-->/);
    const startedMatch = md.match(/<!--\s*started:\s*([^\s>][^>]*?)\s*-->/);
    const updatedMatch = md.match(/<!--\s*updated:\s*([^\s>][^>]*?)\s*-->/);

    // Split on ## headings and walk through.
    const parts = md.split(/^##\s+/m).slice(1);
    const messages = [];
    for (const part of parts) {
        const headLine = part.split("\n", 1)[0];
        const body = part.slice(headLine.length + 1).trimEnd();
        if (/^You\b/i.test(headLine)) {
            // Strip leading blank lines.
            messages.push({ role: "user", content: body.replace(/^\s*\n/, "").trim() });
        } else if (/^Prime Radiant/i.test(headLine)) {
            // Drop the <details> retrieval block at the end if present.
            const split = body.split(/<details><summary>/);
            const content = split[0].replace(/^\s*\n/, "").trim();
            messages.push({ role: "assistant", content, mode: "query", iters: 0, retrievalSteps: [] });
        }
    }

    return {
        id: idMatch ? idMatch[1] : "imp-" + Date.now(),
        started_at: startedMatch ? startedMatch[1] : new Date().toISOString(),
        updated_at: updatedMatch ? updatedMatch[1] : new Date().toISOString(),
        messages,
    };
}

function downloadFile(filename, content, mime = "text/markdown") {
    const blob = new Blob([content], { type: `${mime};charset=utf-8` });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
}


// --- Rendering -----------------------------------------------------------

function renderResponseHtml(text) {
    // Markdown render — strip primitive tags to plain bracketed text for readability.
    const stripped = text.replace(
        /<\|(machine|coupling|signal|stress|transition|trace|new_machine)\|>([\s\S]*?)<\|\/\1\|>/g,
        (_m, _kind, body) => `\`${body.trim()}\``,
    );
    try { return marked.parse(stripped, { breaks: false, gfm: true }); }
    catch { return `<p>${escapeHtml(stripped)}</p>`; }
}

function render() {
    const all = loadAll();
    const sorted = [...all].sort((a, b) => String(b.updated_at).localeCompare(String(a.updated_at)));
    const turnsTotal = all.reduce((n, c) => n + c.messages.filter(m => m.role === "user").length, 0);
    $counts.textContent = `${all.length} inquiries · ${turnsTotal} total turns`;
    $exportAll.disabled = all.length === 0;
    $clearAll.disabled = all.length === 0;

    if (!all.length) {
        $list.innerHTML = `<li class="poc-muted">No inquiries yet — head back to the <a href="./">Inquiry page</a> to start one.</li>`;
        $status.textContent = "Empty logbook.";
        return;
    }

    $status.textContent = "Stored in your browser only.";
    $list.innerHTML = "";
    for (const inq of sorted) {
        const li = document.createElement("li");
        li.className = "logbook-entry";
        const firstUser = inq.messages.find(m => m.role === "user");
        const previewQ = firstUser ? firstUser.content.replace(/\s+/g, " ").slice(0, 120) : "(empty inquiry)";
        const turns = inq.messages.filter(m => m.role === "user").length;

        const head = document.createElement("header");
        head.className = "logbook-entry__head";
        head.innerHTML = `
            <div class="logbook-entry__meta">
                <span class="logbook-entry__time">${escapeHtml(formatTime(inq.updated_at))}</span>
                <span class="logbook-entry__turns">${turns} turn${turns === 1 ? "" : "s"}</span>
            </div>
            <div class="logbook-entry__actions"></div>
        `;

        const downloadBtn = document.createElement("button");
        downloadBtn.type = "button";
        downloadBtn.className = "btn btn--mini";
        downloadBtn.textContent = "Download";
        downloadBtn.addEventListener("click", () => {
            const md = inquiryToMarkdown(inq);
            const name = `prime-radiant-${slugify(previewQ) || inq.id}.md`;
            downloadFile(name, md);
        });
        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "btn btn--mini btn--danger";
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", () => {
            if (!confirm("Delete this inquiry? This cannot be undone.")) return;
            const filtered = loadAll().filter(c => c.id !== inq.id);
            saveAll(filtered);
            render();
        });
        head.querySelector(".logbook-entry__actions").appendChild(downloadBtn);
        head.querySelector(".logbook-entry__actions").appendChild(deleteBtn);

        const titleEl = document.createElement("h2");
        titleEl.className = "logbook-entry__title";
        titleEl.textContent = previewQ + (previewQ.length >= 120 ? "…" : "");

        const det = document.createElement("details");
        det.className = "logbook-entry__details";
        const sum = document.createElement("summary");
        sum.textContent = "Show full inquiry";
        det.appendChild(sum);

        for (const m of inq.messages) {
            const block = document.createElement("div");
            block.className = m.role === "user" ? "lb-msg lb-msg--user" : "lb-msg lb-msg--assistant";
            const role = document.createElement("div");
            role.className = "lb-msg__role";
            role.textContent = m.role === "user" ? "you" : "prime radiant";
            const body = document.createElement("div");
            body.className = "lb-msg__body";
            if (m.role === "assistant") {
                body.innerHTML = renderResponseHtml(m.content);
            } else {
                body.textContent = m.content;
            }
            block.appendChild(role);
            block.appendChild(body);
            det.appendChild(block);
        }

        li.appendChild(head);
        li.appendChild(titleEl);
        li.appendChild(det);
        $list.appendChild(li);
    }
}


// --- Toolbar actions -----------------------------------------------------

$exportAll.addEventListener("click", () => {
    const all = loadAll();
    if (!all.length) return;
    const parts = [
        `<!-- prime-radiant-logbook-export -->`,
        `<!-- exported: ${new Date().toISOString()} -->`,
        `<!-- inquiries: ${all.length} -->`,
        "",
        `# Prime Radiant Logbook Export`,
        "",
        `${all.length} inquiries exported on ${formatTime(new Date().toISOString())}.`,
        "",
        "---",
        "",
    ];
    for (const inq of all) {
        parts.push(inquiryToMarkdown(inq));
        parts.push("", "---", "");
    }
    downloadFile(`prime-radiant-logbook-${new Date().toISOString().slice(0, 10)}.md`, parts.join("\n"));
});

$clearAll.addEventListener("click", () => {
    if (!confirm("Delete ALL inquiries from this browser? This cannot be undone.")) return;
    localStorage.removeItem(STORAGE_KEY);
    render();
});

$import.addEventListener("change", async () => {
    const f = $import.files?.[0];
    if (!f) return;
    const text = await f.text();
    // Allow either a single-inquiry .md or a multi-inquiry export (split on the header marker).
    const blocks = text.split(MD_HEADER).filter(b => b.trim());
    let imported = 0;
    const all = loadAll();
    for (const b of blocks) {
        const inq = markdownToInquiry(MD_HEADER + b);
        if (!inq) continue;
        if (!all.find(x => x.id === inq.id)) all.push(inq);
        imported += 1;
    }
    if (imported) {
        saveAll(all);
        render();
        alert(`Imported ${imported} inquir${imported === 1 ? "y" : "ies"}.`);
    } else {
        alert("No inquiries found in that file.");
    }
    $import.value = "";
});


render();
