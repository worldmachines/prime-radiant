# CARD_TO_KG — open questions surfaced during implementation

This file is **append-only** and tracks ambiguities/assumptions hit while
building against `docs/CARD_TO_KG.md`. Each entry: timestamp, the doc
section, the question, and the working assumption made in code.

---

## 2026-05-27 — `feat/ai-interfaces` branch

### Q1. CF Workers AI wrapper around Gemma 4 tool-call protocol (§17 open item)

**Question.** Does CF Workers AI expose Gemma 4's tool calls as a
structured `result.tool_calls` array, or pass through the inline
`<|tool_call|>{...}<|tool_call|>` envelope embedded in the response text?

**Working assumption in `prime_radiant/cf_workers.py`.** Parse both shapes
defensively on every turn. If `result.tool_calls` is present in the CF
response, use it; otherwise scan `result.response` for inline
`<|tool_call|>` markers and parse the JSON between them. Structured wins
on conflict, and inline blocks are stripped from the visible-text portion
that ends up in conversation history.

**To verify.** Issue a single CF call with a trivial tool schema (e.g.
the `cite_machine` schema only) and a system prompt that nudges a tool
call, then record whichever shape comes back here. Update §17 of
`docs/CARD_TO_KG.md` to lock the contract once observed.

---

### Q2. Tool count: doc lists 17, this subagent's brief said "sixteen"

**Question.** The dispatch brief said "sixteen tools total", but
`docs/CARD_TO_KG.md` §13 enumerates 7 citation + 7 query (including
`fetch_card_payload` named in §13.2 prose) + 3 construction = **17**.

**Working assumption.** Treat the doc as authoritative — implement all
17. `tests/tools/test_schemas.py::test_tool_names_unique_and_complete`
asserts `len(TOOL_SCHEMAS) == 17` so a future contraction fails loudly.

---

### Q3. Thinking-channel marker syntax for Gemma 4

**Question.** Gemma 4's prompt-formatting doc shows
`<|channel|>analysis...<|channel|>final` for separating chain-of-thought
from user-visible output. The brief uses the form
`<|channel|>thought...<|channel|>`. Which exact tokens does CF emit?

**Working assumption in `strip_thinking_channel`.** Regex matches any of
`analysis | thought | thinking` between `<|channel|>` markers,
case-insensitive, terminated by the next `<|channel|>` or end-of-string.
Final-channel marker is also stripped so the assistant content is plain
prose when handed back to the next turn.

**To verify.** Capture one real Gemma 4 multi-turn response from CF and
inspect the markers. Tighten the regex once observed.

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
