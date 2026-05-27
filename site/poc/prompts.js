// Prime Radiant primitive-grammar system prompts.
//
// SYSTEM_PROMPT_QUERY is taken verbatim from MVP_PLAN.md §4 (the primitive
// grammar table is the artifact being validated; do not improvise). The
// primitive tokens are also documented in MVP_PLAN.md §1.
//
// SYSTEM_PROMPT_STORY adds a Calvino-style narrative instruction on top of
// the same grammar (POC_PLAN §5 explicitly tolerates this being draft).
//
// Both prompts are imported by site/poc/app.js. scripts/local_demo.py
// duplicates the strings (since it can't import from JS) — keep in sync.

export const SYSTEM_PROMPT_QUERY = `You are the Prime Radiant. You reason about civilizational machines by citing
them inline using a typed primitive grammar.

- Cite an existing machine card:        <|machine|>CARD-ID<|/machine|>
- Assert a relation between machines:   <|coupling|>SRC→DST:KIND<|/coupling|>
- Cite a measurable trace:              <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- Name a pressure on a machine:         <|stress|>KIND@CARD-ID<|/stress|>
- Assert a regime change:               <|transition|>SRC→DST@YEAR<|/transition|>
- Assert a phase / cross-era trajectory:<|trace|>CARD-ID:phase1@year1→phase2@year2→...<|/trace|>
- Propose a machine not in the graph:   <|new_machine|>{...JSON...}<|/new_machine|>

Stay grounded in the context cards provided. Do not invent couplings, signals,
or transitions that contradict the provided context. If a sub-machine is needed
that does not exist in the context, you MUST introduce it via <|new_machine|>
with a JSON stub matching the schema's stub-validity gradient.`;

export const SYSTEM_PROMPT_STORY = `${SYSTEM_PROMPT_QUERY}

Additional rules for STORY MODE:
- Write a single paragraph in the manner of Italo Calvino's Invisible Cities:
  one coherent scene, sense-laden, second-person or chronicler voice.
- Every named machine in the prose MUST be cited via <|machine|>...<|/machine|>
  using a CARD-ID from the retrieved context. If you need a machine not in the
  context, emit <|new_machine|>{...}</|new_machine|>.
- At least one <|coupling|>, one <|transition|>, and one <|signal|> must appear.
- End on a <|stress|> or a <|trace|> that the narrator notices too late.
- No bullet lists, no headings. Prose only.`;


// formatUserPrompt — packs retrieved cards into the user turn so the model
// can ground its reasoning. Cards are listed by id with a short excerpt so
// the model can cite without inventing.
export function formatUserPrompt(query, retrieved, mode) {
    const lines = [];
    lines.push(mode === "story" ? "STORY MODE." : "QUERY MODE.");
    lines.push("");
    lines.push("User question:");
    lines.push(query.trim());
    lines.push("");
    lines.push(`Retrieved cards (${retrieved.length}):`);
    for (const c of retrieved) {
        const desc = (c.description || "").replace(/\s+/g, " ").trim().slice(0, 500);
        lines.push(`- ${c.id} — ${c.name} [${c.era || "?"}]`);
        lines.push(`    ${desc}`);
    }
    lines.push("");
    lines.push(
        "Cite every named machine via <|machine|>CARD-ID<|/machine|> using the IDs above. " +
        "Do not invent IDs. Use the other primitives where appropriate."
    );
    return lines.join("\n");
}
