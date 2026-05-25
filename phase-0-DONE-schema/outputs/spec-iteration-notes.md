# Spec-iteration notes — A.3 round-trip findings

**Author**: A.3 validation agent
**Date**: 2026-05-24
**Audience**: supervisor (A.3 review), who may merge spec edits into `schema_v0.1.md` on review.

Per the brief §5: A.3 does NOT edit `schema_v0.1.md` directly. Each gap below is classed **v0.1 fix** (round-trip blocker; supervisor should merge) or **v0.2 candidate** (defer per IC.6).

---

## Surface S1 — `place_subtype` value `city_state` requested by brief but absent from `PlaceSubtype` enum

**Surfaced during**: planning Venice card (Step 4.0).

**Origin**: brief `phase-0-DONE-schema/prompts/validation-agent.md` §4.1 row 1 specifies `place_subtype=city_state` for the Venice card. The schema `schema_v0.1.md §11.41` PlaceSubtype enumerates 4 values: `generic | global_city | polity | region`. The token `city_state` lives in `§11.42 SpatialExtent` (5 values: `city | city_state | region | empire | continent`).

**Pydantic v0.1 (this branch)**: PlaceSubtype kept canonical at 4 values. `city_state` only valid on `spatial_extent`.

**Workaround for Venice card**: Sonnet authors with `place_subtype=polity` (Venice was a republic/polity) AND `spatial_extent=city_state`. The semantic intent ("Venice is a polity-shaped city-state") is preserved across the two orthogonal axes.

**Class**: **v0.1 fix candidate** — the brief asks for it; if the supervisor or user wants brief alignment, add `city_state` as a 5th PlaceSubtype value. Trade-off: PlaceSubtype and SpatialExtent are conceptually orthogonal (subtype = sociological kind; extent = geographic scale), so duplicating `city_state` across both blurs the distinction. v0.1 keeps the orthogonality clean. **Recommend deferring** unless the user disagrees.

---

## Surface S2 — `temporal_window` second element must admit null for ongoing relationships

**Surfaced during**: Step 5 first-pass validation. 4 of 6 cards encoded ongoing Couplings/CrossEraCouplings with `temporal_window: [year, null]` (e.g., Wikipedia → Britannica sublimation started 2001, still active).

**Origin**: `schema_v0.1.md §9.1` (Coupling) and `§9.2` (CrossEraCoupling) declare `temporal_window: tuple[int, int]` — closed on both sides.

**Pydantic v0.1 (this branch)**: relaxed to `tuple[int, Optional[int]]`. Null on the second element = "ongoing as of authoring."

**Class**: **v0.1 fix** — supervisor should update `schema_v0.1.md §9.1` and `§9.2` accordingly. Modeling ongoing relationships is core to the schema; requiring a sentinel year forces authors to invent dates. The fix is one-line per location.

---

## Surface S3 — `SourceCitation.notes` field for inline annotations

**Surfaced during**: Step 5 first-pass validation. JSC-Mercantile card decorated several SourceCitations with inline `notes: '[STUB] approximate'` annotations, mirroring the prior-Opus sample pattern.

**Origin**: `schema_v0.1.md §9.4` SourceCitation lists 7 fields including `notes_path` (file pointer) but NOT `notes` (inline string).

**Pydantic v0.1 (this branch)**: added `notes: Optional[str] = None` to SourceCitation.

**Class**: **v0.1 fix** — supervisor should update `schema_v0.1.md §9.4` to add the field. Per-citation inline annotations (e.g., quality/uncertainty caveats) are useful and admitted by prior sample-card conventions. One-line addition.

---

## Surface S4 — Wikipedia card used `canon_flag: '[STUB] approximate'`

**Surfaced during**: Step 5 first-pass validation. Wikipedia card had 2 Throughputs with `canon_flag: '[STUB] approximate'`.

**Origin**: `[STUB]` is `LifecycleStatus` (§11.30), not `CanonFlag` (§11.31). Author conflated the two enums. This is a **card-authoring error**, not a spec gap.

**Action**: hand-edited the 2 cells to `canon_flag: '[EXTRAP]'` (the relevant claim "foundation donations / server-infra electricity ~approximate" is best classed as extrapolation from imprecise public data). Notes pushed into `SourceCitation.notes` (per Surface S3 fix).

**Class**: **not a spec change** — sub-subagent error, recovered. Per brief §5(b): "Hand-edit the YAML yourself. Faster but loses the Sonnet-fidelity test. Use only for trivial fixes." This is trivial (2 strings, no semantic shift); re-delegation would have re-injected the same Sonnet-vocabulary confusion. Surfacing here so supervisor can review whether a Phase-1 authoring-guide pitfall entry is warranted (cf. P29).

---

## Surface S5 — YAML 1.1 scientific notation rejected by PyYAML safe_load

**Surfaced during**: Step 5 round-trip.

**Origin**: PyYAML defaults to YAML 1.1, which requires explicit sign after `e` in scientific notation (`1.0e+9` parses as float; `1.0e9` parses as string). Three Castells Flow throughputs on the Platform-1980 and Rewilding-2020 cards encoded `volume: 1.0e9` / `1.0e6` — parsed as strings, Pydantic coerced to float on load, breaking round-trip type equality on the second pass.

**Resolution**: hand-edited the 3 cells to `1.0e+9` / `1.0e+6`. Round-trip clean afterwards.

**Class**: **not a spec change** — author convention drift caused by YAML 1.1 vs JavaScript/Python literal-float habits. Surfacing so the supervisor can decide whether the Phase 1 authoring-guide should note "always use `1.0e+N` form, not `1.0eN`" as a pitfall.

---

(Surfaces below appended as A.3 progresses through cards 1–6 + round-trip.)
