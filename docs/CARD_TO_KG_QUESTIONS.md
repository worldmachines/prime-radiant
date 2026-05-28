# CARD_TO_KG — open questions surfaced during implementation

This file is **append-only** and tracks ambiguities/assumptions hit while
building against `docs/CARD_TO_KG.md`. Each entry: timestamp, the doc
section, the question, and the working assumption made in code.

---

## 2026-05-27 — `feat/ai-interfaces` branch

### Q1. CF Workers AI wrapper around Gemma 4 tool-call protocol — **RESOLVED 2026-05-27**

**Question.** Does CF Workers AI expose Gemma 4's tool calls as a
structured `result.tool_calls` array, or pass through the inline
`<|tool_call|>{...}<|tool_call|>` envelope embedded in the response text?

**Resolution (verified against live endpoint 2026-05-27).** Neither — CF
exposes Gemma 4 through **vLLM's OpenAI-compatible Chat Completions
endpoint**. Tool schemas must use the OpenAI envelope:
```json
{"type": "function", "function": {"name", "description", "parameters"}}
```
Tool calls come back **structured**, never inline:
```json
result.choices[0].message.tool_calls = [
  {"id": "chatcmpl-tool-...", "type": "function",
   "function": {"name": "cite_machine", "arguments": "{\"id\": \"...\"}"}}
]
```
`message.content` is `null` when only tool calls are emitted.
`function.arguments` arrives as a **JSON string**, not a parsed dict.
`finish_reason: "tool_calls"` signals the model wants tools.

The defensive inline-tag scanner originally in `cf_workers.py` was
**dead code** — there are no `<|tool_call|>` or `<|channel|>` markers in
CF's responses. Removed in the same commit as this resolution.

---

### Q2. Tool count: doc lists 17, this subagent's brief said "sixteen"

**Question.** The dispatch brief said "sixteen tools total", but
`docs/CARD_TO_KG.md` §13 enumerates 7 citation + 7 query (including
`fetch_card_payload` named in §13.2 prose) + 3 construction = **17**.

**Working assumption.** Treat the doc as authoritative — implement all
17. `tests/tools/test_schemas.py::test_tool_names_unique_and_complete`
asserts `len(TOOL_SCHEMAS) == 17` so a future contraction fails loudly.

---

### Q3. Thinking-channel marker syntax for Gemma 4 — **RESOLVED 2026-05-27**

**Question.** Gemma 4's prompt-formatting doc shows
`<|channel|>analysis...<|channel|>final` for separating chain-of-thought
from user-visible output. Which exact tokens does CF emit?

**Resolution.** CF doesn't emit `<|channel|>` markers at all. The
thinking chain is surfaced as a **separate field** on the assistant
message: `result.choices[0].message.reasoning`. Live response sample:

```json
{
  "message": {
    "role": "assistant",
    "content": null,
    "tool_calls": [...],
    "reasoning": "The user is asking about 'Venice in the year 1500'...\nI need to determine the kebab-case slug..."
  }
}
```

`strip_thinking_channel` (regex over inline markers) was replaced by
`strip_reasoning(message)` (drops the `reasoning` field from history
before the next turn). KV-cache hygiene per Google's recommendation.

---

### Q4. `cite_diffusion` path validation depends on `temporal_walks.py`

**Question.** Doc says `cite_diffusion` paths must be "temporally
monotone and reachable in `graph_emb_causal`-induced reachability". That
reachability oracle lives in `prime_radiant/kg/temporal_walks.py` (§8.4),
which the Foundation subagent is building on a parallel branch.

**Working assumption.** On this branch, `cite_diffusion` writes the claim
with `path_validated: false` and a `# TODO` pointing at the foundation
dependency. Citation is logged regardless so the reasoning trace remains
complete; post-merge the validator overwrites `path_validated`.

---

## 2026-05-27 — `skel/foundation` branch

### Q5. `succeeded_by` on standalone-authored lineage-split cards (§8.2)

**Question.** The spec says `is_currently_active = (t_active_end IS NULL
OR t_active_end >= ref_year) AND succeeded_by IS NULL`, and uses
"Federal Reserve 1913" as the canonical example of a card that should
resolve to `False` because the post-Nixon form succeeds it. But the
on-disk `data/cards/federal-reserve-system-1913.yaml` has **no**
structured `preceded_by` / `successor_of` (the lineage is documented in
prose only), and the `central-bank-fiat-post-nixon-1971.yaml`'s
`successor_of` points to `central-bank-boe-gold-1844`, not to 1913.
Applied literally to the on-disk data, §8.2 returns `True` for the 1913
Fed, contradicting the spec example.

**Working assumption in `prime_radiant/kg/currency.py`.** Implement
§8.2 literally: check `t_active_end` and check both the legacy
`preceded_by` and a forward-looking `succeeded_by` field for any
forward-pointing successor. The corresponding pytest
(`test_federal_reserve_1913_succeeded_so_inactive`) is marked
`xfail(strict=False)` and pinned to this question. Either the 1913 card
needs `preceded_by: [machine:central-bank-fiat-post-nixon-1971]` (data
fix), or §8.2 needs a `identity_lineage_id` cross-card check (spec
extension).

### Q6. `preceded_by` field name is the opposite of its meaning

**Question.** `prime_radiant/schema.py` defines
`preceded_by: Optional[list[str]] = None`, which is populated in
`central-bank-fiat-post-nixon-1971.yaml` with
`[machine:central-bank-digital-EXTRAP]` — a card from the *future*
(`[EXTRAP LM-Dawn]`). So in practice `preceded_by` means "this card is
followed by", not "this card is preceded by". The DuckDB schema in §11
uses the cleaner names `succeeded_by` (forward) and `succeeds`
(backward).

**Working assumption.** Ingest layer accepts either spelling
(`succeeded_by` OR `preceded_by`) for the forward-pointing successor
list — see `prime_radiant.kg.currency._has_successor`. Future schema
bump should rename `preceded_by` → `succeeded_by` in the Pydantic model.

---

## 2026-05-28 — `feat/tier2-embeddings` branch

### Q7. Which 23 of the 51 canonical state variables go into `state_emb`?

**Question.** `docs/CARD_TO_KG.md` §7 specifies a 53-dim `state_emb`
made of `23 sv values + 3 era + 3 phase + 1 currency + 23 mask = 53`.
But `prime_radiant/schema.py::CANONICAL_STATE_VARIABLE_NAMES` is a
51-entry closed registry. The spec does not nominate which 23.

**Working assumption (`prime_radiant/embeddings/state.py::CANONICAL_23`).**
Freeze a 23-entry ordered tuple:
- MM core (7): `legibility_coverage`, `cadastral_coverage`,
  `print_titles_per_capita`, `fiat_progress_credibility`,
  `mm_byproduct_load`, `narrative_coherence`,
  `excess_complexity_index`
- DM core (7): `pluralism_index`, `argument_of_progress_adoption`,
  `push_fragmentation_count`, `ontological_doubt_prevalence`,
  `zombie_persistence_index`, `plasticity_demand`, `heretic_density`
- LM core (6): `capture_resistance_index`,
  `generative_ai_soc_proximity`, `new_nature_density`,
  `liveness_temporal_coupling`, `rewilding_fraction`,
  `self_organized_criticality_proximity`
- Cross-cutting (3): `opp_strength`, `gravitational_weight`,
  `delanda_territorialization`

The choice prioritises the per-era cores (so an MM/DM/LM card's
diagnostic vars are always represented) plus three cross-era indicators
that appear in nearly every authored card. Storage is `FLOAT[53]` in
`init_db.py::_CARDS_DDL`, so this ordering is load-bearing: a future
re-pick must accompany a fresh DuckDB file + manifest bump (per the
no-silent-vector-drift rule in §10).

### Q8. `Phase` enum has 5 values; spec allocates 3 one-hot dims

**Question.** `docs/CARD_TO_KG.md` §7 reserves 3 one-hot dims for the
phase block, but `schema.py::Phase` defines `{dawn, day, dusk,
gramsci_gap, periphery_irruption}`.

**Working assumption.** Only the three canonical phases (`dawn`,
`day`, `dusk`) get a dedicated dim. `gramsci_gap` and
`periphery_irruption` produce an all-zeros phase block. This mirrors
how the spec is written and keeps the 53-dim invariant.
