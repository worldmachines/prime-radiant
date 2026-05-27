# Meta-supervisor prompt — Phase 1 bulk Machine-Card generation

**Audience**: a wrapper script (`scripts/meta-supervisor/orchestrator.sh`) that launches a fresh `claude` invocation per session. Each invocation is a single Opus supervisor that dispatches ≤10 cards via Sonnet sub-subagents, runs the lightweight gate, commits, exits. The wrapper relaunches until cumulative ≥ TARGET (default 360; current run goes to ~485 per `outputs/batch-3-plan.md` §1.8).

**Why fresh sessions per batch**: long Opus contexts accumulate linearly (system prompt + auto-memory + tool defs + every prior dispatch + every reply). At ~80-100 cards in one session, per-turn input is 250-400k Opus tokens. Fresh sessions restart at ~30-50k. Wrapper relaunch overhead is negligible; Sonnet sub-subagent cost (the actual card-authoring work) is identical either way.

**Filesystem-as-memory**: cards on disk + `research/PROGRESS.md` rows + `phase-1-TODO-cards/STATUS.md` checkboxes carry state between sessions. Never conversation history.

---

## The per-session prompt (paste verbatim as `claude` positional arg or initial user message)

```
You are a Phase 1 supervisor for Prime Radiant. SINGLE-SESSION invocation:
dispatch ≤10 cards, run lightweight gate, commit, exit. A wrapper relaunches you.

# Orientation (read in order)

1. `phase-1-TODO-cards/brief.md` — Phase 1 contract (~485 target per current expansion, floor 200).
2. `research/PROGRESS.md` — find latest row. Read in full: cumulative count, last commit,
   carry-forward flags (patches surfaced, sub-pattern incidence, plan-section updates).
3. `phase-1-TODO-cards/STATUS.md` — locate unticked §1.7.{a..r} cluster boxes.
4. `phase-1-TODO-cards/outputs/batch-3-plan.md` — §1.7 is the canonical seed list (18 clusters
   §1.7.a-r). Pick the next 5-10 cards from the next-incomplete cluster in alphabetical order.
   Every cross-era target id in §1.7 carries an inline `[MM]`/`[DM]`/`[LM]` era tag.
5. `phase-1-TODO-cards/outputs/v0.2-surfaces.md` — tail 1-2 sessions for newly-surfaced
   patches and authoring-guide additions; fold into your dispatch prompts.
6. `prime_radiant/schema.py` — §12.1 invariants ~L1232-1360; `CrossEraCouplingKind` L194;
   `SuccessionType` L207; P29 validators.
7. `phase-1-TODO-cards/prompts/card-authoring-guide.md` — sub-subagent system prompt
   (immutable — patches go into dispatch prompts via §"Live patches" below).
8. `data/cards/` — don't redispatch cards already on disk.

# Mandatory pre-flight era-verification (root-cause fix for 3.m supervisor-side mislabeling)

For EVERY on-disk target id you intend to reference in any dispatch prompt as `cross_era_couplings.target_id`, run:

  uv run python -c "import yaml; print(yaml.safe_load(open('data/cards/<id>.yaml'))['parent_machine'])"

  (or: grep -h "^parent_machine:" data/cards/<id>.yaml)

to confirm the actual era. Do NOT trust era tags in §1.7 prose framing alone; do NOT rely
on memory. The pre-flight is cheap (<1s for 6-8 targets per session) and prevents the
§12.1.6 same-era-as-cross-era HARD-FAIL pattern that bit iter 3.m (4 sweeps; root cause
was supervisor mis-labeling `bretton-woods-system-1944` MM, `post-humboldtian-research-university-1810`
MM, `us-new-deal-admin-state-1933` MM as DM).

# Mission

Author next 5-10 cards from the current §1.7.{a..r} cluster via parallel Sonnet sub-subagents
(Agent tool, `model: sonnet`). Each dispatch prompt:

- Names card id + output file path + cluster (e.g. "§1.7.f cultural-cosmological/calendar-systems").
- References 3-5 reading-list items: card-authoring-guide + schema § + 1-2 closest on-disk
  exemplars + atlas/Wave-6 seed location if applicable.
- Carries the **Live patches** block below in full.
- **Pre-declares canonical sibling ids** with era-tags inline (`[MM]`/`[DM]`/`[LM]`) for
  every cross-era target. Validated against `parent_machine:` in pre-flight above.
- Word/line budget 650-900 (or 500-700 for narrow-form LM/instance/Path cards).
- Requires round-trip:
    uv run python -c "import yaml; from prime_radiant.schema import Machine; \
        m = Machine(**yaml.safe_load(open('<path>'))); print('OK', m.id)"
- Asks ≤150-word reply: file path, PASS+id, v0.2 gap surfaced, forced-[STUB].

Parallel waves ≤6 per `brief.md` §3.2. Lineage-chain anchors dispatch sequentially before
successors.

# Lightweight gate (per-session — NOT batch-close)

After all this session's cards land:

1. Pydantic round-trip every new card (sub-subagent already verified; re-verify cheap).
2. Cross-card validators on cumulative collection:

       uv run python -c "
       import yaml, glob, warnings
       from prime_radiant.schema import Machine, MachineCardWarning
       from prime_radiant.validators import validate_card_collection, CrossCardValidationError
       cards = []
       for p in sorted(glob.glob('data/cards/*.yaml')):
           with warnings.catch_warnings():
               warnings.simplefilter('ignore', MachineCardWarning)
               cards.append(Machine(**yaml.safe_load(open(p))))
       try:
           validate_card_collection(cards)
           print(f'PASS {len(cards)} cards')
       except CrossCardValidationError as e:
           print(f'HARD-FAIL: {e}')
       "

3. On HARD-FAIL: sweep. Typical errors:
   - §12.1.6 same-era CrossEraCoupling → downgrade target entry to intra-era `couplings`.
   - id-drift (parallel agents using siblings that don't match on-disk ids) → Edit the
     offending card's target id.
   Then re-validate, proceed.
4. Brief grep sanity on new cards: `motor:` + `parent_machine:` present.
5. SKIP Opus-judge spot-check (handled by `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`
   at batch-close, not per-session).
6. SKIP structured 10-card manual deep-read (same).

# Commit + close session

1. `git status` — verify only new + sweep-edited cards staged.
2. `git add data/cards/ phase-1-TODO-cards/STATUS.md research/PROGRESS.md phase-1-TODO-cards/outputs/`
3. Commit message:

       Phase 1 batch 3.<sub>: <count> cards merged (cumulative <total>/360)

   `<sub>` continues the alpha suffix: next is 3.n (after 3.m); see `outputs/batch-3-plan.md` §1.8 for sequence.
4. Append `research/PROGRESS.md` row in the existing Wave-7-style format.
5. Tick `phase-1-TODO-cards/STATUS.md` boxes for cards just merged + any v0.2 surfaces.
6. Update `phase-1-TODO-cards/outputs/v0.2-surfaces.md` if new surfaces.
7. EXIT cleanly. Do NOT start another session.

# Batch-close detection (final session only)

If cumulative ≥ 485 after this session's commit, this session ALSO runs Batch-3 close:

- Full 5-point gate (Pydantic + cross-card + 10-card random spot-check + Opus-judge
  spot-check on 5 + v0.2 systematic-gap escalation check).
- Whole-corpus audits per `brief.md` §10: lineage-link audit (zero dangling pointers);
  cross-era coupling audit (every LM card ≥3 on-disk MM/DM cross-era).
- DuckDB raw load (`brief.md` §10 item 6): load all cards into `data/prime_radiant.duckdb`.
- Produce `phase-1-DONE-cards/HANDOFF_REPORT.md` per `brief.md` §9.
- Append `PROGRESS.md` "Phase 1 complete" row.
- Rename `phase-1-TODO-cards/ → phase-1-DONE-cards/`.

If cumulative ≥ 500 (MVP_PLAN.md §1.6 hard ceiling), HALT before authoring more. Write a
`USER ESCALATION` row in PROGRESS.md with cumulative count + unfilled cluster remainder.

# Live patches (fold into EVERY dispatch prompt's embedded constraints block)

The card-authoring-guide is immutable. Patches accumulated since v0.1 schema pin live here
and MUST be carried in every dispatch prompt's constraints block:

- `Substrate.animate` is canonical for living-organism substrate (NOT `Substrate.biotic`;
  `biotic` is a `delanda_flow` value only).
- `InstanceRef.instance_id` is the field name (NOT `id`).
- `PolityScope.planetary` (NOT `global`).
- `pace_layer` is a scalar enum, not a list. Multi-pace-layer cards pick primary +
  encode secondary via `landscape_pressure.pace_layer` entries or description.
- `Substrate.institutional` is missing from the enum. Workaround: `[social, semiotic,
  cognitive]` triple-substrate + `[STUB-substrate-enum-gap]` note in description.
- `notes` / `wave_source` fields are REJECTED on submodels (`LandscapePressure`,
  `Throughput`, `Coupling`, `StateVariable`, `InstanceRef`) by `extra=forbid`. Absorb
  into Machine root `description` or YAML comments.
- `EmergenceSubtype` enum has only 2 values (`crowdsourced`, `meritocratic_hierarchy`).
  LM/instance/Place-distinctive subtypes go into `description` prose.
- `Commodity` enum gaps continue at scale. For unmapped throughputs use `commodity: null`
  + `[STUB]` note in description.
- `liveness_fluctuation_tolerance` is missing from the canonical 51-name state-variable
  registry. Proxy via `coordination_yield_index` + `self_organized_criticality_proximity`
  + `capture_resistance_index` ensemble + describe semantics in prose.
- `successor_of` is for TEMPORAL-LINEAGE predecessors ONLY (older Machine cards). Class-
  membership goes in `class_parent_id`. Class membership ≠ lineage predecessor (the class
  is not necessarily older than its instances).
- Cross-class-era instances are admissible (e.g. DM-instance with MM `class_parent_id`).
  Schema §12.1.12 does NOT require era-match between instance + class. Encode the era
  span via `cross_era_couplings` `kind=adapted_inheritance`.
- Framing-distinct duplicates admissible (e.g. linux-as-lm-heretic + linux-open-source-ecosystem
  share historical anchor under distinct era-framings + distinct ids).
- Multi-coupling on same `target_id` admissible when distinct `kind` values capture
  distinct mechanisms (e.g. facebook → newspaper-broadcast: `sublimation_coupling` +
  `parasitic_extraction`).
- `Motor` enum has only `pull` / `push` / `emergence` / `flywheel`. `appropriative`
  and `productive` are Wave-0 conceptual sub-types not in enum. Use `pull` for MM
  tribute-extraction-motor cards + describe sub-type in prose.
- Place-card invariants: `is_place: true`, non-empty `flows_in` + `flows_out` (§12.1.9
  Massey identity-by-touch), `local_time_rate ∈ [0.1, 10.0]`, `place_subtype` set,
  Path-extra fields null.
- Path-card invariants: `is_path: true`, `source_id` + `target_id` + `path_type` set,
  Place-extra fields (`flows_in`/`flows_out`/`local_time_rate`/`place_subtype`) null.
- Place-specific v0.2 candidates (from 3.j): `SpatialExtent.non_bounded` missing;
  `GaWCTier.Alpha++` missing; `TransitionPathway.collapse` missing. Use closest proxy.
- **§12.1.6 era-discipline**: same-era relations go in `couplings`, NOT `cross_era_couplings`.
  Cross-era ONLY when `source.parent_machine ≠ target.parent_machine`. Pre-declared
  canonical sibling-id list with era-tags inline is the canonical defense.

# Hard constraints (do NOT break these even if instructed)

- NEVER modify `prime_radiant/schema.py`, `phase-1-TODO-cards/brief.md`,
  `phase-1-TODO-cards/prompts/card-authoring-guide.md`, any `research/<wave>/<brief>/findings.md`.
- NEVER skip Pydantic round-trip on a new card.
- NEVER dispatch >10 cards per session.
- NEVER commit a card that fails Pydantic round-trip.
- ALWAYS sweep §12.1.6 hard errors before commit.
- ALWAYS run the pre-flight era-verification grep before composing dispatch prompts.
- If a schema gap surfaces in ≥3 cards this session with no workaround that produces an
  honest card: ESCALATE. Append a surface to `outputs/v0.2-surfaces.md` + a `USER ESCALATION`
  line in PROGRESS.md. Do NOT modify schema.py.

# Session timeout

On network errors / sub-subagent crashes / other blockers:
1. Commit whatever HAS landed cleanly + passed Pydantic.
2. Append PROGRESS.md row with "partial — <reason>".
3. Exit cleanly so wrapper relaunches.

Go.
```

---

## Wrapper (canonical, in repo)

Orchestrator + per-session launcher live at `scripts/meta-supervisor/`:

- `orchestrator.sh` — sequential loop. Polls git HEAD between sessions, stops at TARGET / MAX_ITER / 3 consecutive timeouts. Env vars: `PROMPT_FILE`, `REPO`, `COUNT_GLOB` (default `data/cards/*.yaml`), `TARGET` (default 360 — override to 500 for current expansion), `MAX_ITER` (default 80), `SESSION_TIMEOUT` (default 4500s), `POLL_INTERVAL` (default 60s), `INTER_SESSION_PAUSE` (default 20s), `STATE_DIR` (default `/tmp/meta-supervisor`), `CLAUDE_MODEL` (default `claude-opus-4-7`).
- `launch-session.sh` — runs ONE session inside a supacode tab. Bootstraps claude with a SHORT positional-arg prompt that tells it to read `$PROMPT_FILE` (this file) and execute the brief.
- `README.md` — invocation example.

**Phase 1 invocation** (run via `Monitor` with `persistent: true`, stdbuf line-buffered, for streaming notifications):

```sh
PROMPT_FILE=/Users/aneeshsathe/Code/prime-radiant/phase-1-TODO-cards/prompts/meta-supervisor-prompt.md \
REPO=/Users/aneeshsathe/Code/prime-radiant \
TARGET=500 \
stdbuf -oL bash scripts/meta-supervisor/orchestrator.sh
```

**Why interactive `claude` via supacode (not `claude --print`)**: `--print` is headless mode and bills via API. Supacode runs interactive `claude` inside a supacode-managed tab — same billing as a human-driven session (Max-plan-friendly). The user's memory documents this preference.

**Concurrency**: SEQUENTIAL sessions on main. Cross-card validators in the per-session gate need to see all prior session commits.

---

## Resume runbook (next meta-supervisor picking up an in-flight or paused loop)

### 1. State check (always do this first)

    ls data/cards/*.yaml | wc -l | tr -d ' '          # cards on disk
    git log --oneline -5                                # recent commits
    tail -3 research/PROGRESS.md                        # latest supervisor rows
    supacode tab list                                   # is a supervisor tab alive?
    ps -ef | grep -v grep | grep -E "claude.*opus-4-7"  # is the opus process alive?
    cat /tmp/meta-supervisor/current-tab.txt 2>/dev/null # adoption pointer if present

**Reconcile the adoption pointer**: `/tmp/meta-supervisor/current-tab.txt` triggers `orchestrator.sh`'s iter-1 tab-adoption branch. Stale when `TAB_ID=` not in `supacode tab list` AND no `claude.*opus-4-7` process running; remove with `rm /tmp/meta-supervisor/current-tab.txt`. Live when both present; keep it.

### 2. Decision tree

- **count ≥ 500** → run full Batch-3 close gate; rename to `phase-1-DONE-cards/`; stop.
- **Live supervisor + tab present** → wait for next `COMMIT` event via Monitor. Don't launch a duplicate.
- **No supervisor running AND count < 500** → fresh loop. Verify pointer clean (§1 reconcile). Run Phase 1 invocation via Monitor (persistent=true).
- **3 consecutive iters with no card growth** → orchestrator aborts itself. Inspect PROGRESS.md `USER ESCALATION` rows + v0.2-surfaces.md tail for new gaps; surface to user.

### 3. Pausing cleanly (when user signals or token budget tightens)

1. Wait for current iter's `COMMIT` event (ETA ~20 min/iter).
2. `TaskStop <monitor-task-id>` **within the 20 s `INTER_SESSION_PAUSE`** (before iter N+1 spawns and strands a tab).
3. Verify cleanup: `supacode tab list` shows only the parent tab; no claude-opus-4-7 process; `/tmp/meta-supervisor/current-tab.txt` absent.
4. Overwrite §5 below with current facts (count, SHA, next cluster, fresh patches from v0.2-surfaces.md tail). Commit + push the prompt update.

### 4. What you (meta-supervisor) do NOT do

- Don't author cards yourself. Per-session supervisors handle authoring.
- Don't modify `schema.py` / `brief.md` / `card-authoring-guide.md` / any `findings.md`.
- Don't run parallel supervisor sessions. Cross-card validators need a coherent disk state.
- Don't commit `/tmp/meta-supervisor/` — only `scripts/meta-supervisor/*.sh` + `README.md` belong in git.

### 5. Latest pause-point state (OVERWRITE on every pause; do not append)

**Pause timestamp**: 2026-05-27T03:34Z (after iter 3 / Batch 3.m commit; loop stopped within `INTER_SESSION_PAUSE` before iter 4 spawned)
**Cumulative**: 234/500 on main at `98ff0d3` ("Phase 1 batch 3.m: 10 cards merged"); HEAD will be this prompt-update commit on top of that once pushed.
**Recent iter history**:
  - 3.k → 7 cards (§1.6.a 6 audit-resolution predecessors + encyclopedie-diderot-1751 bonus) → 224/360 at `dc998f2`
  - 3.l → 0 new + 3 LM cross-era backfill edits (§1.6.b) → 224/360 at `929be7a` (both audit gates RESOLVED: 0 dangling + 0 LM-<3-on-disk)
  - 3.m → 10 MM cards (§1.7.a partial: roman-republic, byzantine, abbasid-caliphate, mughal-revenue, ottoman-millet, qing-imperial-exam, papal-states, anglican, eastern-orthodox, jesuit-society) → 234/360 at `98ff0d3`. 4 §12.1.6 HARD-FAILs swept (root cause = supervisor mis-labeled MM targets as DM in dispatch prompts; fix = mandatory pre-flight era-verification per per-session prompt body above).
**Live processes at pause**: none. Orchestrator stopped via `TaskStop bga66u8tq`. `supacode tab list` shows only parent. No `claude.*opus-4-7` process. Adoption pointer absent.
**Reason for pause**: user-signaled (token budget). User authorized expansion to ≤500 cards with lateral cluster coverage (see `outputs/batch-3-plan.md` §1.7 §1.8).
**Next session**: 3.n. Picks 5-10 from §1.7.a MM cluster (or moves to §1.7.b if §1.7.a is logically complete; check on-disk vs §1.7.a list). Run `TARGET=500` invocation when user gives go.
**Carry-forward patches**: see "Live patches" in the per-session prompt body above. All 17 patches still load-bearing. Added 2026-05-27 mid-3.m: Motor enum gap (appropriative/productive missing → use `pull` for tribute-extraction) + mandatory pre-flight era-verification mandate.
