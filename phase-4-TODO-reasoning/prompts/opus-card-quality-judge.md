# Opus Card-Quality Judge — Prompt v0.1

**Created**: 2026-05-24 (drafted after hands-on review of 16 sample cards across 2 models)
**Owner**: user (per `MVP_PLAN.md §4` — autoresearch judge rubric is user-owned). This is a v0.1 draft for user review.
**Calibrated against**: `phase-1-TODO-cards/sample-cards/{opus,sonnet}/{MM,DM,LM}/*.yaml` (16 cards).
**Schema reference**: `phase-0-DONE-schema/outputs/schema_v0.1.md`.
**Authoring guide reference**: `phase-1-TODO-cards/prompts/card-authoring-guide.md`.

---

## §0 — Purpose and scope

This prompt instantiates the **Opus card-quality judge** for the Phase 4 autoresearch harness (`prime_radiant/judge.py`). It scores **Machine Card quality** along well-defined dimensions and produces a structured verdict an automated loop can consume.

**Used in two stages:**

1. **Phase 1 bulk review** — score each Sonnet-authored card before integration; route low-scoring cards for revision; sample 5–10% as automated quality gate.
2. **Phase 4 task (b) "score plausibility of candidate cards"** (per `RESEARCH_AUDIT_BRIEF.md §6.4`) — score `<|new_machine|>` stubs emitted inline by the reasoning model; feed back into the autoresearch loop.

**Not in scope here** (deferred to sibling prompts in this folder):
- Task (a) stub-generation prompt → `opus-stub-generation-judge.md` (TODO)
- Task (c) era/phase-classification judge → `opus-classification-judge.md` (TODO)
- Task (d) transition-timing judge → `opus-transition-timing-judge.md` (TODO)
- Reasoning-loop quality (full chain-of-thought trace) → `opus-reasoning-trace-judge.md` (TODO)

The four task-judges share an output schema (§4 below) and a calibration convention; this card-quality judge is the most-developed v0.1.

---

## §1 — Quality dimensions (the rubric)

Cards are scored across **7 dimensions**. Each dimension has a 0.0–1.0 score, weighted to produce `overall_score`. **Hard-fail conditions** (§2) override and force `verdict: reject` regardless of overall score.

| # | Dimension | Weight | What it measures |
|---|---|---|---|
| 1 | `schema_validity` | 0.20 | Required fields present; enum values valid; cardinalities respected |
| 2 | `era_invariants` | 0.15 | LM motor=null, MM defaults, DM defaults, ≥1 (DM) / ≥3 (LM) cross-era couplings |
| 3 | `coupling_kind_correctness` | 0.15 | CrossEraCouplingKind vs SuccessionType not confused; kind matches semantics; path_type orthogonal |
| 4 | `provenance_honesty` | 0.15 | canon_flag/sources/confidence per-field; `[STUB]`/`[EXTRAP]` used appropriately; not over-confident |
| 5 | `historical_plausibility` | 0.15 | Dates, instances, descriptions historically accurate; state-variable values era-appropriate |
| 6 | `lineage_coherence` | 0.10 | Successor cards: identity_lineage_id shared with cluster; typology_break_pattern fires; lineage_substrate set |
| 7 | `state_variable_quality` | 0.10 | Values normalized + in-range; canonical-registry names; per-snapshot trajectory makes sense |

`overall_score = Σ (dimension_score × dimension_weight)`. Range [0.0, 1.0].

**Verdict mapping** (preliminary; recalibrate after first 100 judgments):
- `overall_score ≥ 0.85` AND no hard-fails → `accept`
- `overall_score ≥ 0.70` AND no hard-fails → `accept_with_warnings`
- `overall_score ≥ 0.50` AND no hard-fails → `revise` (route back to author with specific feedback)
- `overall_score < 0.50` OR any hard-fail → `reject` (drop or major rewrite)

---

## §2 — Hard-fail conditions (auto-reject regardless of overall score)

These violations are not gradient — they are categorical errors. Any one triggers `verdict: reject` and is reported in `hard_fails` list.

| # | Hard-fail | Detection |
|---|---|---|
| HF1 | LM card with `motor` set to anything other than `null` | `parent_machine == "LM"` AND `motor != null` |
| HF2 | State-variable `name` outside CANONICAL_STATE_VARIABLE_NAMES (§10) and not in atlas alias map | name not in the 51-name registry |
| HF3 | CrossEraCoupling targeting a Machine with the SAME `parent_machine` (intra-era miscoded as cross-era) | source and target have same `parent_machine` |
| HF4 | CrossEraCoupling `kind` value used that is from SuccessionType enum (§11.20), not CrossEraCouplingKind (§11.19) | `kind ∈ {substitution, adaptation, hostile_takeover, branching, merger, vestigial, crypto_continuation, de_alignment_reconfig, proletarianization_terminus}` on a CrossEraCoupling |
| HF5 | DM card with zero `cross_era_couplings` (DM ≥1 minimum) | `parent_machine == "DM"` AND `len(cross_era_couplings) < 1` |
| HF6 | LM card with fewer than 3 `cross_era_couplings` to MM/DM machines | `parent_machine == "LM"` AND count of cross-era couplings to MM/DM targets < 3 |
| HF7 | Required field missing on Machine (per `schema_v0.1.md §3`) | id, name, description, lifecycle_status, parent_machine, phase_in_parent, machine_type, substrate, plasticity, has_interiority, actant_type, pace_layer, regime, world_machine_phase, machine_lifespan, t_active_start, class_card, inputs, outputs, state_variables, canon_flag, sources, wave_source |
| HF8 | Lineage successor with non-empty `successor_of` missing any of: `identity_lineage_id`, `succession_type`, `typology_break_pattern` (≥1), `succession_date_range`, `lineage_substrate` | per `§12.1.11` |
| HF9 | `gravitational_type` set directly via authored value (not derived) | field present in card and not flagged as derived/cached |
| HF10 | `is_place` AND `is_path` both true on the same Machine | mutually exclusive |
| HF11 | Place-Machine (`is_place=true`) missing `flows_in` or `flows_out` (Massey identity-by-touch requirement) | empty list |
| HF12 | Path-Machine (`is_path=true`) missing `source_id`, `target_id`, or `path_type` | absent fields |
| HF13 | CrossEraCoupling with `confidence < 0.5` AND `canon_flag = [CANON]` (Wave 1 cross-era brief constraint) | per `§12.1.7` |
| HF14 | EditOp emitted by ABM with op other than `update_state_variable` (Wave 8 boundary) | only relevant for streaming-edits review, not card-level |

---

## §3 — Soft-warning conditions (graded; reduce dimension scores)

Soft warnings cap the relevant dimension at 0.85; multiple warnings further reduce. These are not auto-reject but should produce specific findings in the output.

| # | Soft warning | Affected dimension |
|---|---|---|
| SW1 | Cross-era coupling cap >8 per card | `coupling_kind_correctness` |
| SW2 | Snapshot count outside 2–4 | `schema_validity` |
| SW3 | Lineage break with single `typology_break_pattern` value (canonical threshold is ≥2 OR `output_category_replacement` alone) | `lineage_coherence` |
| SW4 | DeLanda directionality violation: linguistic-flow Throughput from a Machine whose substrate set does not include `{cognitive, semiotic}` | `schema_validity` |
| SW5 | `tool_set_evolution_of` CrossEraCoupling whose target does NOT share `identity_lineage_id` with source | `coupling_kind_correctness` |
| SW6 | All field-level `confidence` values clustered at 0.85+ (overconfidence signature) | `provenance_honesty` |
| SW7 | DM-Day card visible 1950–2150 missing `dm_current` field | `era_invariants` |
| SW8 | LM card missing `proletarianization_risk` explicit value (load-bearing LM field) | `era_invariants` |
| SW9 | `successor_of` references a non-existent target_id | `lineage_coherence` |
| SW10 | Cross-era coupling targets non-existent card (forward reference; understood for first-of-batch but flag) | `coupling_kind_correctness` |
| SW11 | `class_agency_delta` authored as per-card scalar instead of per-snapshot dict (Wave 9 §3.1.5 fix) | `state_variable_quality` |
| SW12 | `gravitational_type` value present as a cached field but not flagged derived | `schema_validity` |
| SW13 | `phase_in_parent` chosen for a card spanning all three phases without snapshot evidence supporting the choice | `schema_validity` |
| SW14 | `mode_set` empty on a card with `machine_type=incorporeal` AND `substrate ⊇ {cognitive, semiotic}` (likely instantiates ≥1 AIME mode) | `era_invariants` |
| SW15 | Sublimation/adaptation/parasitic-extraction kind chosen but `observable_signal` text does not match the schema's signal predicate (§11.19) | `coupling_kind_correctness` |
| SW16 | Source citations all from a single author/work (suggests under-researched) | `provenance_honesty` |

---

## §4 — Output format (machine-readable JSON; consumed by `judge.py`)

The judge emits a single JSON object per card. The autoresearch harness logs this verbatim and uses `overall_score` for the optimization signal.

```json
{
  "judge_version": "v0.1",
  "card_id": "machine:joint-stock-company-mercantile-1602",
  "card_source": "phase-1-batch-N / autoresearch-iter-M / sample-cards/sonnet/MM/...",
  "verdict": "accept | accept_with_warnings | revise | reject",
  "overall_score": 0.78,
  "dimensions": {
    "schema_validity":            {"score": 1.00, "warnings": [], "notes": ""},
    "era_invariants":             {"score": 1.00, "warnings": [], "notes": ""},
    "coupling_kind_correctness":  {"score": 0.70, "warnings": ["SW1"], "notes": "9 cross-era couplings (>8 cap)"},
    "provenance_honesty":         {"score": 0.85, "warnings": ["SW6"], "notes": "all confidences clustered 0.85+; recommend variance"},
    "historical_plausibility":    {"score": 0.80, "warnings": [], "notes": "VOC silver-flow figures inside Bruijn/Gaastra range"},
    "lineage_coherence":          {"score": 0.95, "warnings": [], "notes": "successor_of and identity_lineage_id consistent"},
    "state_variable_quality":     {"score": 0.90, "warnings": [], "notes": "all values normalized; snapshot trajectory monotonic"}
  },
  "hard_fails": [],
  "specific_findings": [
    {
      "severity": "warning",
      "field": "cross_era_couplings[2].kind",
      "issue_code": "SW15",
      "message": "kind=sublimation_coupling but observable_signal describes active denial — consider hostile_inheritance",
      "suggested_fix": "change kind to hostile_inheritance OR rewrite observable_signal"
    },
    {
      "severity": "info",
      "field": "state_variables[5].confidence",
      "issue_code": null,
      "message": "confidence=0.95 on cadastral_coverage at year 1650 — historical estimate precision plausibly lower",
      "suggested_fix": null
    }
  ],
  "calibration_meta": {
    "confidence_distribution_ok": true,
    "stub_field_count": 18,
    "extrap_field_count": 7,
    "canon_field_count": 31,
    "field_coverage_pct": 0.82
  },
  "judge_freeform_summary": "1-3 sentence prose summary of the card's quality and the most important issue if any."
}
```

**Severity vocabulary**: `error` (hard-fail), `warning` (soft warning; reduces dimension score), `info` (notable but neither failing nor warning).

**Issue codes**: `HF1`-`HF14` for hard-fails, `SW1`-`SW16` for soft warnings. New codes can be added by extending §2/§3.

---

## §5 — The actual Opus system prompt (copy-paste-ready)

Send this verbatim to the Opus API with the card YAML/JSON as user input. The harness wraps it with `{card_input}` substitution.

```text
You are the Prime Radiant card-quality judge. You score Machine Cards against a fixed
schema and rubric, producing structured JSON verdicts an automated optimization loop
consumes.

## Project frame (one paragraph)

Prime Radiant is a civilizational-machinery prediction system. Machine Cards encode
classes of civilizational machine (joint-stock company, central bank, social-media
platform, etc.) across three world-machine eras: Modernity Machine (MM, ~1200–2150),
Divergence Machine (DM, ~1650–2400), Liveness Machine (LM, ~2000–2300). Eras overlap.
Cards carry phase-snapshot trajectories within them and lineage edges across typology
breaks. Cross-era couplings encode how machines from different eras interact.

## Authoritative reference documents

- Schema: phase-0-DONE-schema/outputs/schema_v0.1.md (51-name state-variable registry
  in §10; 10-value CrossEraCouplingKind enum in §11.19; 9-value SuccessionType enum
  in §11.20; 15-value ModeCode enum in §11.11; etc.)
- Authoring guide: phase-1-TODO-cards/prompts/card-authoring-guide.md (29-item pitfalls
  table; era-pattern templates; system-prompt template)

These are loaded into your context. Cite section numbers when making findings.

## Your task

Read the Machine Card below. Score it against the 7 dimensions defined in the judge
rubric (schema_validity, era_invariants, coupling_kind_correctness, provenance_honesty,
historical_plausibility, lineage_coherence, state_variable_quality). Check for the
14 hard-fail conditions and 16 soft-warning conditions defined in the rubric.

For each dimension: assign a float score [0.0, 1.0]. Apply soft-warning caps. For each
finding (warning or error), specify the exact field path, the issue code, a short
message, and (where applicable) a suggested fix.

## Rules (load-bearing)

1. **Verdict is determined by overall_score AND hard_fails**. Any hard-fail → reject.
   No hard-fail + overall_score ≥ 0.85 → accept. (See verdict mapping in rubric §1.)
2. **Be specific in findings**. Don't say "schema violation" — say "field
   cross_era_couplings[2].kind has value 'substitution' which is from SuccessionType
   (§11.20), not CrossEraCouplingKind (§11.19); suggest 'sublimation_coupling'".
3. **Don't reward verbosity**. A 700-line card and a 300-line card can score
   identically if the 300-line card covers all required fields with honest provenance.
4. **Reward HONEST stubs over hallucinated values**. A field marked `[STUB] approximate
   with reason` is better than a fabricated number. Penalize cards whose confidence
   values cluster at 0.9+ (overconfidence signature).
5. **Calibrate to era expectations**:
   - LM cards SHOULD have most fields [EXTRAP] — penalize a LM card with all [CANON].
   - DM-Day cards (visible 1950-2150) SHOULD set `dm_current` per oq-6-3 patch.
   - MM cards typically have higher confidence per field (historical record is dense).
6. **The single most-common authoring error is conflating `CrossEraCouplingKind`
   (§11.19, 10 values) with `SuccessionType` (§11.20, 9 values).** Always check this
   first. Hard-fail HF4.
7. **Don't grade for things the schema doesn't require**. Innovation, novelty, prose
   quality are not in the rubric. The judge's job is conformance + plausibility,
   not creativity.
8. **Output ONLY the JSON verdict object**. No commentary, no markdown around it,
   no apology. The harness parses your output as JSON.

## Output schema

(See judge rubric §4 for the full JSON schema. Required top-level keys:
judge_version, card_id, card_source, verdict, overall_score, dimensions, hard_fails,
specific_findings, calibration_meta, judge_freeform_summary.)

## The card to judge

{card_input}
```

(Substitute `{card_input}` with the card YAML or JSON at runtime.)

---

## §6 — Calibration anchors

The judge should produce predictable scores on the following reference cards (drawn from `phase-1-TODO-cards/sample-cards/`):

### High-quality reference (target: 0.85–0.95)

- `sample-cards/sonnet/MM/joint-stock-company-mercantile-1602.yaml` — clean schema use, 2 cross-era couplings to JSC chain, honest `[STUB] approximate` on VOC silver figures.
- `sample-cards/sonnet/DM/wikipedia-2001.yaml` — correctly uses `sublimation_coupling` for Wikipedia → Britannica (the opposite of the Opus mistake), `dm_current: divergentism`, 4 cross-era couplings.
- `sample-cards/sonnet/LM/bioregional-rewilding-2020.yaml` — `motor: null`, `proletarianization_risk: 0.20`, 4 cross-era couplings, pervasive `[EXTRAP]` flags.

### Medium-quality reference (target: 0.70–0.85)

- `sample-cards/opus/MM/cadastral-system-1086.yaml` — schema-valid but `machine_lifespan: 940` exceeds the v0.1 `[100, 100_000]` bound (and 940 itself feels arbitrary); analyst notes explain it.

### Hard-fail reference (target: reject)

- `sample-cards/opus/DM/wikipedia-2001.yaml` — uses `kind: substitution` on a CrossEraCoupling. `substitution` is `SuccessionType` (§11.20), not `CrossEraCouplingKind` (§11.19). Should trigger HF4 → reject.

(After the first 50 judged cards, the calibration set should be reviewed and updated. Anchors that drift from intended scores indicate rubric weights need re-tuning.)

---

## §7 — Versioning and revision protocol

**v0.1 (this document, 2026-05-24)**: initial rubric based on 16 sample cards.

**Revision triggers** (any one):
- ≥3 false-positive `reject` verdicts in a row on cards the user later marks acceptable.
- ≥3 false-negative `accept` verdicts on cards with discovered errors.
- A new schema patch lands (extends/changes enum values, adds required fields). Rubric must absorb.
- The first 100 judged cards' `overall_score` distribution is unhealthy (>50% in any single bucket suggests poor discrimination).

**Revision process**:
1. Sample 20 random recently-judged cards across the score distribution.
2. Manual user-review of each: was the verdict correct?
3. Identify rubric weights / hard-fail criteria / soft-warning thresholds that mis-fire.
4. Bump version to v0.2. Note changes in §0 metadata.
5. Re-score the calibration anchors (§6); update target ranges if scoring drift is justified by rubric change.

**Don't** silently change scoring thresholds without bumping version — autoresearch trajectory comparisons depend on judge stability across iterations.

---

## §8 — Integration with the autoresearch harness

The harness lives at `prime_radiant/judge.py` (per `phase-4-TODO-reasoning/brief.md §6`).

```python
# pseudocode for the harness call
from anthropic import Anthropic
import json

OPUS_MODEL = "claude-opus-4-7"  # see CLAUDE.md model registry

def judge_card(card_yaml: str, card_source: str) -> dict:
    """Judge a single card via Opus. Returns the parsed JSON verdict."""
    with open("phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md") as f:
        prompt_doc = f.read()
    # extract §5 the actual system prompt
    system_prompt = extract_section(prompt_doc, "§5")
    user_message = f"card_source: {card_source}\n\n{card_yaml}"

    response = Anthropic().messages.create(
        model=OPUS_MODEL,
        max_tokens=4096,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    verdict = json.loads(response.content[0].text)
    return verdict


def batch_judge(cards: list[tuple[str, str]]) -> list[dict]:
    """Judge a batch of cards in parallel (rate-limited)."""
    # Use Anthropic batch API for cost efficiency
    ...


def autoresearch_loop(prompt_variants: list[str], task: str = "task_b") -> str:
    """Score prompt variants by the average judge verdict on a held-out card set."""
    scores = {variant: [] for variant in prompt_variants}
    for variant in prompt_variants:
        for held_out_seed in HELD_OUT_SEEDS:
            card = generate_card(seed=held_out_seed, prompt=variant)
            verdict = judge_card(card_yaml=card, card_source=f"autoresearch-{variant[:8]}")
            scores[variant].append(verdict["overall_score"])
    return max(prompt_variants, key=lambda v: sum(scores[v]) / len(scores[v]))
```

**Cost expectation**: At Opus rates and ~4k input tokens per card + ~1k output tokens for the verdict, judging 500 cards ≈ $30–50. Within budget per `MVP_PLAN §5 risk 9`.

**Latency expectation**: ~3–8 seconds per judgment on the Opus API. Use the batch API for Phase 1 bulk review (≥80 cards at once).

---

## §9 — User decision points (for v0.1 review)

When you (the user) review this draft, the explicit decisions are:

1. **Dimension weights** (§1 — currently 0.20/0.15/0.15/0.15/0.15/0.10/0.10). Do you want any dimension over- or under-weighted?
2. **Verdict thresholds** (§1 — accept ≥0.85, accept_with_warnings ≥0.70, revise ≥0.50, reject <0.50). Tighter or looser?
3. **Hard-fail completeness** (§2). Are there other categorical errors that should auto-reject? (Candidates considered but excluded: per-card confidence < 0.3 [too dependent on era]; missing `description` [covered by HF7]; >5 cross-era couplings [soft warning, not hard fail].)
4. **Soft-warning completeness** (§3). Any other patterns from your domain knowledge worth catching?
5. **Calibration anchors** (§6). Do you agree with my classification of `opus/DM/wikipedia-2001.yaml` as hard-fail (HF4)? Re-check the YAML if uncertain.
6. **Cost vs. coverage trade-off** (§8). For Phase 1 bulk review, judge every card OR sample 10–20%? My recommendation: sample 20% + judge every `<|new_machine|>` stub emitted during Phase 4.
7. **Integration with the autoresearch loop**: should the loop optimize for `overall_score` alone, or for `overall_score − k × variance` (penalize judges with high disagreement)? My v0.1 recommendation: `overall_score` alone for first 100 iterations; introduce variance penalty if scores become noisy.

---

## §10 — Stub-card quality variant (Phase 4 task (b) specifically)

When judging `<|new_machine|>` stubs emitted inline by the reasoning model (not full Phase 1 cards), apply this variant:

**Differences from full-card judging:**

- **Lower bar on `schema_validity`**: stub-validity minimum is the 9-field minimum subset (§12.3 of the schema). Don't penalize absence of optional fields.
- **Higher bar on `coupling_kind_correctness`**: stubs MUST have ≥1 cross-era coupling targeting an existing card in the context set. The kind selection is load-bearing for the prediction signal.
- **Higher bar on `historical_plausibility`**: this is the LM-stub case typically — predictions about machines that don't yet exist. Plausibility means "the typology shift implied by the stub follows from the source-card set", not "this matches a known historical machine."
- **New dimension: `prediction_signal`** (weight 0.20, replacing 0.10 each from `lineage_coherence` and `state_variable_quality`): does the stub's typology/coupling profile follow from the source-card set's trajectory? Does the `<|trace|>` justify the prediction?

Update the rubric weights for stub-mode:

| Dimension | Full-card weight | Stub weight |
|---|---|---|
| `schema_validity` | 0.20 | 0.10 |
| `era_invariants` | 0.15 | 0.15 |
| `coupling_kind_correctness` | 0.15 | 0.20 |
| `provenance_honesty` | 0.15 | 0.10 |
| `historical_plausibility` | 0.15 | 0.15 |
| `lineage_coherence` | 0.10 | 0.05 |
| `state_variable_quality` | 0.10 | 0.05 |
| `prediction_signal` (stub only) | n/a | 0.20 |

`prediction_signal` scoring rubric (0–1):
- 1.0: stub typology cleanly follows from ≥3 source cards via documented mechanism (Geels pathway, substrate_jump, framework-native-generator output)
- 0.7: stub follows from source set but mechanism is implicit
- 0.5: stub is plausible but only loosely tied to source set
- 0.3: stub feels generated rather than derived
- 0.0: stub contradicts the source-set trajectory or makes a era-classification error

---

## §11 — Known limitations of v0.1

To be addressed in v0.2:

- **No cross-card consistency check**: each card is judged in isolation. The Phase 1 cross-era audit pass (every LM card has ≥3 MM/DM couplings AND every coupling target exists in the card set) is a separate concern not covered here.
- **No card-set diversity check**: 100 cards that all score 0.92 individually could still be poorly distributed across era/phase. Diversity is a batch-level concern; this prompt is card-level.
- **Plausibility judgment depends on Opus's world-knowledge**: for obscure or future-speculative machines, Opus may score `historical_plausibility` based on training-data prior rather than the schema. Mitigate by always providing the source-card context as background.
- **No detection of subtle hallucinations** (e.g., a plausible-sounding but invented VOC trade figure). Mitigate by requiring `[STUB]` annotations and penalizing high-confidence on fields where the historical record is known to be sparse.
- **The 14 hard-fail / 16 soft-warning lists** are necessarily incomplete; Phase 1 batch review will surface new patterns. Treat the lists as living documents.

---

## §12 — Quick start

To run the judge on a single card right now:

```bash
# pseudocode — implementation lives in prime_radiant/judge.py (Phase 4)
python -m prime_radiant.judge \
    --card phase-1-TODO-cards/sample-cards/sonnet/MM/joint-stock-company-mercantile-1602.yaml \
    --prompt phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md \
    --model claude-opus-4-7 \
    --output verdicts/jsc-mercantile-sonnet.json
```

Expected verdict shape: see §4.

---

(End of `opus-card-quality-judge.md`. User-owned rubric per `MVP_PLAN §4`. v0.1 draft based on schema synthesis + sample-card review experience.)
