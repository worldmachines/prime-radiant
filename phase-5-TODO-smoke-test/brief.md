# Phase 5 — Cross-era smoke test

**MVP phase**: 5 (per `MVP_PLAN.md` §2 "Phase 5 — Cross-era smoke test")
**Position in plan**: BLOCKED on Phase 4 (reasoning loop must work).
**Status**: TODO (skeleton; rename to `phase-5-DONE-smoke-test/` when complete)
**Created**: 2026-05-24

---

## 1. Authoritative spec

`MVP_PLAN.md` §2 "Phase 5" is authoritative. Replaces the original Venice/Delhi smoke pair; demoted Venice 1500→1600 to schema-instantiation only.

## 2. Three scripted runs

1. **`predict_emergences`** — `--from-set "MM-industrial+DM Day stubs" --target-era LM --target-year 2050 --k 5`
   - Pass: 5 `<|new_machine|>` stubs, each with `class_or_instance="class"`, `stub_flag=True`, ≥1 `cross_era_coupling` back to source set, ≥1 state_variable, `<|trace|>` justification.
   - Quality: 3/5 stubs score ≥0.5 plausibility (Opus judge — task (b) per `RESEARCH_AUDIT_BRIEF.md` §6.4). Calibrate against Wave 7 `cross-era-validation-scorecard`.

2. **`classify_artifact`** — `--card-ids <list-of-10>`
   - Pass: each classified `live | energetic_zombie | intelligent_ghost | ennervated_necromancy` with `<|trace|>`-backed rationale.
   - Quality: ≥7/10 match human-labeled ground truth.

3. **`story`** — `--era=divergence --year=2026 --pov=chronicler` (Calvino-layer demo)
   - Pass: story constrained by retrieved subgraph (3+ machine-states reflected); ≤1 unresolvable `<|machine|>` per response.

## 3. Fail criteria (any of)

- Hallucination rate >25% (unresolvable card refs)
- Generation latency >60s per response (local stack)
- Test 1: <2/5 stubs pass plausibility gate
- Test 2: <5/10 classification accuracy

## 4. Failure routes

- Model upgrade (Gemma 4B → 12B)
- Retrieval-mode change (blended vs staged in Phase 3)
- Stub-generation prompt iteration (autoresearch loop in Phase 4)

## 5. Deliverables

- `prime_radiant/predict_emergences.py`
- `prime_radiant/classify_artifact.py`
- `prime_radiant/story.py`
- Smoke-test results report

## 6. Phase 4.5 promotion gate

Per `MVP_PLAN.md` §4: if Phase 5 plausibility scores cluster around chance, promote ROLAND-style snapshot GNN training to Phase 4.5 (currently deferred).

## 7. Boundaries

- Per `MVP_PLAN.md` §7.
- Venice schema-instantiation test stays as a one-off `<|trace|>` test, not validation of cross-era prediction.
