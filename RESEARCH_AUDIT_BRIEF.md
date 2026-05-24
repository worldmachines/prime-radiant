# Research Audit Brief — Prime Radiant project reframe

**Date**: 2026-05-23
**Audience**: research-audit agent (and any future session evaluating research coverage)
**Purpose**: `MVP_PLAN.md` and `research/SYNTHESIS.md` were written under a narrower spec than the project's actual scope. Use this brief to identify research gaps against the broader spec before any redispatch decisions.

---

## Context: this brief contains a spec reframe you have not seen

When you (and the 23 research-phase agents whose findings are merged to main) were dispatched, the project was scoped as a **Venice 1500→1600 backward-simulation MVP**. Since your dispatch, the human user has expanded the project's scope to:

1. **Cross-era prediction** as the primary capability (MM cards → predict DM emergences; DM → predict LM), not Venice backward-replay.
2. **Phase-overlap modeling** — MM-Dusk persists into LM-Dawn; cards must encode cross-era interactions, not be era-local.
3. **Phase-indexed snapshot trajectories + cross-Machine lineage links** instead of one snapshot per Machine.
4. **Multi-view embeddings** (semantic + state-fingerprint + graph-topological), not a single text embedding per card.
5. **A new `<|trace|>` primitive** for transition reasoning, extending the 6-tag primitive grammar.
6. **An autoresearch-style optimization loop** for Phase 4 system prompts with an Opus judge.
7. **Time and budget caps dropped**. Scope is allowed to expand to fit the right design.

**None of the 23 merged findings know about any of this.** They were written against the original spec. Your audit evaluates research coverage against the *expanded* spec in §1–§6 below, not against the original MVP. Treat §1 ("What stands and what changes") as the diff you're reasoning about.

This brief itself is the only place where the reframe is documented; `MVP_PLAN.md` is *partially* updated (the user has edited Phase 4 to gesture toward the autoresearch loop) but is otherwise still under the old spec. `research/SYNTHESIS.md` is fully under the old spec.

---

## 0. TL;DR

The 23 research briefs in `research/` were dispatched with **Venice 1500→1600 as the spike anchor**. The project's actual purpose is **cross-era prediction with phase-overlap and multi-view embeddings**, not Venice backward-replay. Your job: read the existing findings against the broader spec below, flag missing coverage, and recommend whether new briefs are needed or existing ones extended.

You are **auditing**, not re-doing research. Cap your response at 2000 words.

---

## 1. What stands and what changes

| Aspect | Original spec (MVP_PLAN + SYNTHESIS) | Actual spec |
|---|---|---|
| Primary validation | Venice 1500→1600 backward simulation | Cross-era prediction: MM cards → predict DM emergences; DM → predict LM |
| Card representation | One snapshot per Machine | Phase-indexed snapshot trajectories within a Machine + cross-Machine lineage links across typology shifts |
| Embedding | Single text embedding per card | Multi-view: semantic + state-fingerprint + graph-topological |
| Train/test split | Era-based (MM vs DM vs LM) | Era × phase × time-window, with explicit overlap (MM-Dusk persists into LM-Dawn) |
| Reasoning primitives (MVP_PLAN §1) | 6 tags: machine, coupling, signal, stress, transition, new_machine | Same 6 + new `<\|trace\|>` for cross-phase / cross-era transition traces |
| Validation scorecard | 10-item backward-sim (SYNTHESIS §5) | Mixed: within-era backward sim + cross-era prediction + cross-phase trace-correctness |
| Schema baseline | SYNTHESIS.md §2 | SYNTHESIS.md §2 **extended**, not replaced |

**What does NOT change**: the schema substrate in SYNTHESIS.md §2 (Bryant Machine/Place/Path/Throughput/StateVariable + 13 enums), the 23 canonical Wave 0 state variables, the per-step Brander pipeline in SYNTHESIS.md §4, and the existing 23 findings' core content. We are *extending* the spec, not invalidating findings.

---

## 2. The cross-era + cross-phase reality

Machines from earlier eras persist into later ones, often in modified form. While Liveness is in Dawn (~2000–2300 [EXTRAP]), Modernity is in Dusk (~2000–2150). A 1602 MM machine may still operate in 2026, adapted or zombified.

This means:

- **Every LM card must have couplings to still-active MM (and DM) machines.** Symmetrically: most DM cards couple back to MM substrate.
- **Coupling type must encode era/phase relation**, not just functional kind. Proposed enum:
  - `zombie_dependency` — newer Machine relies on a Machine that no longer reproduces its conditions (Arrighi zombie-hegemony pattern)
  - `adapted_inheritance` — older Machine modified to serve in newer era
  - `hostile_inheritance` — older Machine actively opposes newer era's logic
  - `parasitic_extraction` — newer Machine extracts from older Machine without sustaining it
  - `substrate_provision` — older Machine provides infrastructure the newer Machine takes for granted
- A given calendar year contains machines in different phases simultaneously. In 2026: most MM machines in Dusk, DM machines in Day (some entering Dusk), LM machines in Dawn (or pre-Dawn / niche).

**Research implication**: any finding that treats eras as sequential and non-overlapping is incomplete. The cross-era *interaction* mechanisms (how a Dusk machine enables/inhibits a Dawn machine in a different era) are load-bearing and may be under-covered.

---

## 3. Phase-evolution: snapshots vs lineage (discrimination rule)

Machines evolve in two qualitatively different ways:

### 3.1 Quantitative evolution (snapshots within a stable Machine)

Within a stable typology, state variables shift, inputs/outputs scale, gravitational_type drifts, regime moves from `complicated` to `complex`. The typed schema *categories* (input types, output types, substrate set, coupling typology) remain identifiable across the trajectory.

→ Represent as **multiple phase-snapshots within a single Machine card**: `phase_snapshots: dict[(era, phase, year_range), MachineState]` where MachineState carries per-phase state variables, throughputs (with quantities), coupling-strength values, regime, gravitational_type.

### 3.2 Structural evolution (lineage across distinct Machines)

When new input/output categories appear (network-effect data didn't exist before ~2000), substrate changes (manual → cognitive → digital), or operations stop being recognizable as continuations of the prior shape, the typology has broken.

→ Represent as **a new Machine card with `identity_lineage_id` pointing back** and `succession_type ∈ {evolution | substitution | adaptation | hostile_takeover}` on the lineage edge.

### 3.3 Discrimination rule

> Same Machine across snapshots **if and only if** the typed schema fields (input/output categories, substrate set, machine_type, coupling typology) remain identifiable through human reading across the entire trajectory. Once the structural typing breaks, spawn a new card with a lineage link.

### 3.4 Worked example — Joint-stock company

- **JSC-Mercantile** (1602–1850, MM-Dawn→Day; single card, multiple snapshots)
  - substrate: `corporeal + social`; inputs: state charter, private capital, ship-building expertise; outputs: monopoly trade rights, dividends, geopolitical projection
- → `succeeded_by` (substitution) **JSC-Industrial** (1850–1980, MM-Day→Dusk; single card, multiple snapshots)
  - substrate: `corporeal + social + cognitive`; inputs: public capital via exchange, limited liability statute, industrial labor; outputs: infrastructure, working-class wages, share-price returns
- → `succeeded_by` (substitution + substrate-jump) **JSC-Platform** (1980–present, MM-Dusk→DM-Day; single card, multiple snapshots)
  - substrate: `incorporeal + cognitive + semiotic`; inputs: network-effect data, equity-as-compensation; outputs: market dominance, data extraction, shareholder value

The Machine identity persists *legally and conceptually* across all three cards via lineage; operationally each is a distinct Machine.

**Research implication**: existing findings (Bryant `plasticity`, Geels `transition_pathway`, Perez `tep_phase`) cover within-Machine evolution moderately well. **The Machine-substitution lineage mechanism is likely under-specified**: what triggers a structural typology shift vs an in-place adaptation? Are there canonical typology-shift patterns (substrate addition vs substrate replacement, input-set expansion vs replacement, etc.)?

---

## 4. Multi-embedding architecture

Each Machine card (or possibly each phase-snapshot) carries three vector representations:

| Embedding | Dim | What it captures | How computed |
|---|---|---|---|
| `semantic_emb` | 768 | Description content | gemma3-embedding over `description` field |
| `state_emb` | ~50 | Phase-state operational fingerprint | normalize + concatenate 23 Wave 0 state variables + phase one-hot + (optionally) substrate one-hot |
| `graph_emb` | ~64 | Topological position in coupling graph | node2vec or LINE over the populated coupling graph, recomputed periodically |

The `state_emb` is the load-bearing novel piece — it makes machine trajectories measurable as paths through state space. A transition trace becomes literally a sequence of `state_emb` points across phases; the cross-era prediction task is partly a question about *extrapolating these trajectories* into the next era's state space.

**Research implication**: the 23 Wave 0 state variables were typed for **describing eras**, not necessarily for **embedding-vector use**. Audit:

- Are they sufficiently orthogonal? (Risk: variables that always co-move add noise rather than signal.)
- Are normalization ranges defined per variable? (Some need explicit [0,1] mapping; others are counts; others are signed deltas.)
- Are there *missing* variables that would matter for cross-era distance measurement — e.g., a "structural inheritance index" capturing how much of an MM machine's typology survives into DM, or an "operational compatibility score" measuring how well two machines from different eras can couple?

---

## 5. Transition trace primitive (Phase 4)

A new reasoning primitive extends MVP_PLAN §1's grammar:

```
<|trace|>CARD-ID:phase1@year1→phase2@year2→...→PREDICTED@year_n<|/trace|>
```

Each segment of a trace is a `state_emb` point at a (phase, year). The LLM emits traces as part of reasoning; the system can validate intermediate points against actual snapshots (where available) and score predicted endpoints against held-out reality.

Cross-era prediction tasks:

1. **MM-Dusk → DM-Dawn within-Machine extension**: continue a snapshot trajectory across the era boundary.
2. **MM-Dusk → DM-Dawn substitution prediction**: predict that an MM machine will be succeeded-by a new DM machine, and characterize the successor's typology shift.
3. **DM-Dawn enumeration from MM-Day state**: given MM cards at year T, list likely DM emergences by year T+ΔT.

**Research implication**: cross-era *transition patterns* need to be enumerable. How does Wave 4 Geels's `transition_pathway` enum (transformation / reconfiguration / technological_substitution / de_alignment_re_alignment) extend across eras? Are there cross-era pathway types that don't appear in single-era Geels — e.g., a "substrate jump" pathway when a Machine migrates from corporeal to incorporeal substrate during an era transition?

---

## 6. Clarification axes — recommended answers (treat as working spec; push back if research contradicts)

You raised four clarification axes against the original spec. The reframed spec resolves them as follows. Test these against research findings; flag any unsupported by evidence.

### 6.1 Card granularity — classes-first, with named instances when load-bearing

Cards are **classes by default** ("joint-stock company," "crowd-edited reference works," "central bank"), because cross-era prediction operates at the class level — we want the model to ask "what's the DM-era analogue of class X?" rather than "what's the successor to specific instance Y?" Named instances ("VOC," "Wikipedia," "Federal Reserve") attach to a class card via `notable_instances: list[InstanceRef]` UNLESS the instance is singularly load-bearing for an era's identity (e.g., Wikipedia plausibly warrants its own card because it IS the DM Dawn template for crowd-edited reference works in a way no other instance is).

**Implication for card count**: the 360 number in MVP_PLAN.md was a rough estimate. The right number falls out of the right granularity — likely 200–500 cards. We are not committed to 360.

### 6.2 Card-adaptation convention — snapshots within stable typology + lineage across typology breaks

See §3 of this brief in full. Short form: **one card with phase-snapshots when typed schema categories remain identifiable; spawn a new card with `identity_lineage_id` when typology breaks** (new substrate, new input/output categories, structurally different operations). Joint-stock company → three cards (Mercantile / Industrial / Platform) linked by lineage; each card carries its own snapshot trajectory.

**Implication for training set**: cross-phase prediction within a card (next snapshot given previous) and cross-card prediction across lineage (successor card given predecessor) are *different prediction modes* the model must learn. Both are training signal.

### 6.3 Cross-WM coupling representation — cards declare structure; simulator handles dynamics

**Both layers carry information**:
- **Cards declare cross-era couplings explicitly**, with the 5-element era/phase coupling typology from §2 (`zombie_dependency | adapted_inheritance | hostile_inheritance | parasitic_extraction | substrate_provision`) plus a `temporal_window: (year_from, year_to)`. This is structural fact; it must be in the data so the model can learn it as training signal.
- **The simulator at each tick** evaluates which cards are active given their snapshot trajectories, which couplings are live, which influences flow. Brander's 7-stage per-tick procedure (SYNTHESIS §4) is the dynamics layer; it does not invent structural facts.

Cards are **NOT era-local**. Every LM card must declare its couplings to still-active MM (and DM) machines. Symmetrically, MM-Dusk cards declare adaptation/inheritance relationships toward newer-era successors.

### 6.4 What "predict" means — four task modes; one primary, three sub-evals

The simulator's headline capability is **task (a): generate new card stubs**. The other three task types are sub-evals validating prerequisites for (a):

| Task | Mode | Purpose | Eval rubric |
|---|---|---|---|
| (a) Generate stubs | Primary | Given MM cards as context, emit `<\|new_machine\|>` stubs for likely DM emergences | Plausibility (Opus judge); coverage of held-out real DM cards by name / function / structural signature |
| (b) Score plausibility | Primary eval | Given a candidate (human- or model-proposed) card, score 0–1 for plausibility against context | Calibration against held-out real cards (high) vs adversarial / anachronistic candidates (low) |
| (c) Classify era/phase | Sub-eval | Given an unlabeled card with state variables, predict its era/phase | Accuracy on held-out cards; prerequisite for (a), (b) |
| (d) Predict transition timing | Sub-eval | Given an MM-Day machine, predict when it enters Dusk and what DM successor (if any) appears | Calendar-year MAE against historical record; transition-pathway classification accuracy |

The autoresearch loop (MVP_PLAN.md Phase 4, post-edit) optimizes system-prompt variants against a weighted aggregate of (a)–(d), with (a) and (b) as headline weights and (c)/(d) as competence-floor gates.

### 6.5 Other axes the audit should consider

Surfacing axes the user's original list did not include:

- **Card confidence and provenance** — every field on every card needs `confidence: float ∈ [0,1]` and `source: list[str]`; for `[EXTRAP]` fields, the extrapolation chain must be traceable. SYNTHESIS §2 partially covers this (`canon_flag`, `confidence`) but it's not enforced at field granularity.
- **Counterfactual / adversarial cards** — for held-out validation, do we generate "alternate-history" cards (e.g., "what would JSC-Industrial have looked like in a France-dominant 1800?") and use them as adversarial negatives for task (b)? Open design question; flag if research touches this.
- **Stub-validity gradient** — when LLM emits `<|new_machine|>` mid-reasoning, the stub will be partially specified. Schema needs a stub-vs-full validity gradient: **minimum-required fields for a valid stub** (probably: id, name, parent_machine, phase_in_parent, ≥1 coupling to existing card, ≥1 state_variable), with everything else optional + `[STUB]` flag and a lifecycle (proposed → reviewed → integrated). Not in SYNTHESIS §2.
- **Place's role under classes-first granularity** — if cards are classes, where do place-specific instantiations live? Massey's `local_time_rate` suggests Place still matters operationally even when Machine is a class. Implication for the schema's Place-Machine containment.

If your audit surfaces additional axes the reframe didn't address, flag them in your §5 reply ("what you'd flag against this brief itself").

---

## 7. Research gap hypotheses (rank and recommend)

For each, assess: **sufficient** as-is / **extend** existing brief / **new** brief needed. Provide one-sentence rationale.

| # | Gap hypothesis | Why this matters | Likely existing coverage |
|---|---|---|---|
| 1 | Cross-era coupling typology under-specified | LM cards must couple to MM machines; the 5-element typology in §2 of this brief isn't enumerated anywhere | Bryant (Path types) closest; Castells (Flow sub-class) touches; nothing explicit on era-spanning |
| 2 | Machine-substitution lineage mechanism thin | The §3.3 discrimination rule needs canonical philosophical support; what *triggers* typology breaks? | Geels `transition_pathway` partial; Bryant `plasticity` partial; DeLanda assemblage may apply but isn't pinned for this |
| 3 | Cross-era prediction examples (not just within-era backward sim) | Validation scorecard needs MM→DM and DM→LM prediction items; SYNTHESIS §5 items 1–5 are Venice-only within-era | Perez 6 turning-point alignments + Turchin secular cycles touch transitions; no brief gives a forward-prediction worked example |
| 4 | Phase overlap formal treatment | The fact that MM-Dusk and LM-Dawn are simultaneous calendar-time needs explicit treatment in schema and findings | Wave 0 frames eras as overlapping but no brief operationalizes the cross-era interaction mechanics |
| 5 | State-variable orthogonality / embedding-readiness | 23 Wave 0 variables were typed for description, not vector embedding; may be redundant or missing axes | Wave 0 itself; no brief evaluates the variable set as a vector basis |
| 6 | DM atlas coverage thin | Hand-curated seed list in MVP_PLAN Phase 1 is not research-derived; for cross-era prediction we need rich DM coverage as ground truth | No brief explicitly maps DM machine space; Castells/Sassen/Perez touch DM features but not enumeration |
| 7 | Identity-preserving vs identity-breaking transitions | When does a Machine's identity survive a substrate shift? Is there a Bryant axiom for this? | Bryant `plasticity` (rigid/plastic) closest; DeLanda assemblage may have machinery; needs explicit handle |
| 8 | "Substrate jump" as cross-era pathway type | Corporeal → incorporeal Machine migrations are distinctively cross-era; Geels's MLP enum may not cover them | Geels Wave 4 enum (4 pathways); Castells incorporeal/network logic touches; not formalized as a pathway type |

### Surface any additional gaps you find

You are explicitly invited to flag gaps **this brief** missed. The audit's value is partly in catching what we didn't think to ask.

---

## 8. Output format

Reply with:

1. **Per-gap-hypothesis verdict** — for each of the 8 above and any new ones: sufficient / extend / new + one-sentence rationale.
2. **Specific quoted weaknesses** — where existing findings are silent or wrong against the broader spec, quote the relevant sentence (with file path) and explain the gap.
3. **Recommended dispatch list** — if (b) or (c), which briefs to extend or freshly dispatch, with a one-line prompt sketch each.
4. **Stable findings** — explicitly list findings that need NO modification under the broader spec, so we don't waste effort there.
5. **What you'd flag against this brief itself** — meta-gaps: what's underspecified or wrong in this document.

Cap: 2000 words. Tables and bullets, not flowing prose.

---

## Appendix A — Reading order for the audit

1. This brief.
2. `MVP_PLAN.md` — original plan; the spec you're auditing against. Note: now under-specified per §1 of this brief.
3. `research/SYNTHESIS.md` — current schema baseline (§2 is being extended, not replaced; §5 scorecard is being expanded).
4. `research/PROGRESS.md` — dispatch log; tells you which briefs were dispatched and merged.
5. `research/00-world-machines-eras/findings.md` — anchor frame; the 23 canonical state variables and `regime`/`pace_layer`/`machine_lifespan` originate here.
6. Spot-check findings most-relevant to each gap hypothesis:
   - Gap 1: Bryant, Castells, Latour (couplings/translations)
   - Gap 2 & 7: Bryant `plasticity`, DeLanda assemblage, Geels `transition_pathway`
   - Gap 3 & 8: Perez, Turchin, Geels, CDWA Arrighi
   - Gap 4: Wave 0, Braudel longue durée, Geels MLP
   - Gap 5: Wave 0 (the variable definitions themselves)
   - Gap 6: Castells, Sassen, Perez (DM-relevant findings)

## Appendix B — Glossary (for disambiguation across findings)

- **MM / DM / LM** = Modernity Machine / Divergence Machine / Liveness Machine (Rao's three world-machine eras)
- **Phase** = dawn / day / dusk lifecycle within an era
- **Snapshot** = state of a single Machine at a single (era, phase, year-range) tuple
- **Lineage** = directed link between two distinct Machines that share legal/conceptual identity across a typology break
- **Typology** = the *typed-schema-category-set* of a Machine (input/output categories, substrate set, machine_type, coupling typology); the discrimination axis for snapshot-vs-lineage
- **Trace** = a sequence of phase-snapshots (within a Machine) or lineage-linked Machines (across structural shifts), forming a path through state-embedding space
- **state_emb** = vector embedding derived from the typed state variables at a specific phase-snapshot; the load-bearing novel embedding in §4
