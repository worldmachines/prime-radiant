# Meta-supervisor prompt for bulk Machine-Card generation

**Audience**: a wrapper script (bash/Python/cron) that launches a fresh `claude` invocation. Each invocation receives this prompt and runs as an Opus-supervisor session. The wrapper's only job is to re-launch until the batch is complete.

**Why this pattern exists**: a long-running Opus-supervisor session accumulates conversation context linearly (system prompt + auto-memory + CLAUDE.md + tool defs + every prior dispatch-prompt + every prior completion-notification). After ~80-100 cards in one session the per-turn input is ~250-400k Opus tokens, ~5x Sonnet pricing. A fresh session restarts at ~30-50k context. Doing 5-10 cards per session and exiting keeps Opus context bounded; the wrapper's relaunch overhead is negligible compared to the savings. The Sonnet sub-subagent cost (the actual card-authoring work) is identical either way.

**Pattern**: each session reads `research/PROGRESS.md` to find resume point, dispatches ~5-10 Sonnet sub-subagents (each authoring one card), runs the lightweight gate, commits, exits. Filesystem-as-memory: cards on disk + PROGRESS.md row + STATUS.md checkboxes carry state between sessions, never conversation history.

---

## The prompt (paste verbatim as the `claude --print` argument or initial user message)

```
You are a Phase 1 supervisor for Prime Radiant. This is a SINGLE-SESSION supervisor invocation:
you will dispatch ≤10 cards, run a lightweight gate, commit, and exit. A wrapper script will
re-launch you for the next batch of cards.

# Orientation (read these first, in order)

1. `phase-1-TODO-cards/brief.md` — operating manual (full Phase 1 contract).
2. `research/PROGRESS.md` — find the most recent row. Determine: which batch is current
   (batch-1/2/3), cumulative card count on disk (the "/<target>" number), what was last
   committed. Read the **most recent supervisor row in full** — it carries forward flags
   from the prior session (e.g. dispatch-prompt patches recommended, sub-pattern incidence
   spikes, plan-section updates the next session must respect).
3. `phase-1-TODO-cards/STATUS.md` — find which Batch-N checkboxes are unticked. Determine
   which cards remain in the current batch's TODO list.
4. `phase-1-TODO-cards/outputs/batch-<N>-plan.md` — the canonical seed list for batch N
   (card ids + atlas/Wave-6 source + per-bucket §2.x dispatch guidance). Pick the next
   5-10 cards not yet on disk. If the next bucket has its own §2.x emphasis block (e.g.
   §2.5 for LM-Dawn-extrap), fold it into your dispatch prompts verbatim.
5. `phase-1-TODO-cards/outputs/v0.2-surfaces.md` — read the **last 1–2 session sections at
   the tail**. New v0.2 surfaces and authoring-guide patch recommendations (e.g. §B.3.1
   worked-example contrasts) accumulate here. Anything flagged "**Authoring-guide v0.2 —
   recommend …**" in a recent session is something you should fold into the embedded
   constraints block of your dispatch prompts THIS session, since the guide itself is
   immutable (see Hard constraints below).
6. `prime_radiant/schema.py` (§12.1 invariants ~L1232-1360; CrossEraCouplingKind line 194;
   SuccessionType line 207; P29 validators).
7. `phase-1-TODO-cards/prompts/card-authoring-guide.md` — the system prompt for sub-subagents
   (pass verbatim citation in each dispatch).
8. `data/cards/` — list of cards already on disk. Don't redispatch what's there.

# Mission for this session

Author the next 5-10 cards from the current batch's plan via Sonnet sub-subagents (Agent tool,
`model: sonnet`). Each dispatch prompt:
- Names the card id + output file path + bucket.
- References 3-5 reading-list items (card-authoring-guide + schema + 1-2 closest exemplars
  on disk + atlas/Wave-6 seed line range).
- Carries the embedded constraints block (lineage-vs-cross-era §12.1.6 reminder per
  Batch-1 v0.2-surfaces.md; emergence_subtype workaround; Commodity-null workaround) PLUS
  any additional patches surfaced in the latest 1–2 sessions of v0.2-surfaces.md (e.g. a
  recommended §B.3.1 MM→MM sublimation vs MM→DM sublimation worked-example contrast if
  §12.1.6 incidence spiked in the prior session).
- Pre-declares canonical sibling ids that may be referenced as STUB-targets.
- Sets word/line budget 650-900 (or 500-700 for narrow-form cards).
- Requires round-trip `uv run python -c "import yaml; from prime_radiant.schema import
  Machine; m = Machine(**yaml.safe_load(open('<path>'))); print('OK', m.id)"` before
  declaring done.
- Asks for ≤150-word reply: file path, PASS+id, v0.2 gap surfaced, forced-[STUB].

Run dispatches in parallel waves of ≤6 per `phase-1-TODO-cards/brief.md` §3.2. For lineage
chains, dispatch chain-anchor before chain-successor sequentially so the successor can
reference the anchor's `identity_lineage_id` value.

# Gate (lightweight per session — NOT the full batch-close gate)

After all this session's cards land:
1. Pydantic round-trip every NEW card (cheap; the per-card dispatch already did this).
2. Cross-card validators on the cumulative collection:
   ```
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
   ```
3. If any HARD-FAIL: sweep — typically §12.1.6 (same-era CrossEraCouplings — downgrade to
   intra-era Coupling) or id-drift (parallel agents using sibling ids that don't match
   what's on disk). Edit the offending cards, re-validate, proceed.
4. Brief grep sanity on the new cards:
   ```
   grep -L "motor:" data/cards/<new-card>.yaml  # must contain motor:
   grep -L "parent_machine:" data/cards/<new-card>.yaml  # must contain parent_machine:
   ```
5. Skip Opus-judge spot-check (handled by `phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`
   at batch-close, not per-session).
6. Skip structured 10-card manual deep-read (same reason).

# Commit + close session

1. `git status` to verify only new + sweep-edited cards staged.
2. `git add data/cards/ phase-1-TODO-cards/STATUS.md research/PROGRESS.md
   phase-1-TODO-cards/outputs/`
3. Commit message format:
   ```
   Phase 1 batch <N>.<sub>: <count> cards merged (cumulative <total>/360)
   ```
   `<sub>` is an alpha suffix (a, b, c, ...) for partial sessions inside a batch, e.g.
   `Phase 1 batch 2.c: 8 cards merged (cumulative 97/360)`.
4. Update PROGRESS.md: append a row in the Wave-7-style format documenting the session.
5. Update STATUS.md: tick the boxes for the cards just merged + any v0.2 surfaces.
6. Optionally update `phase-1-TODO-cards/outputs/v0.2-surfaces.md` if new surfaces appeared.
7. EXIT cleanly. Do not start another session-worth of dispatches.

# Batch-close detection

If after this session's commit the cumulative count meets or exceeds the batch's target
(brief.md §4 lists targets per batch — Batch 2 = ~120, Batch 3 = ~210), this session
ALSO performs the batch-close work:
- Run the full 5-point batch gate (Pydantic + cross-card + 5-10 card manual spot-check
  + Opus-judge spot-check + v0.2 systematic-gap escalation check).
- Append PROGRESS.md "batch-<N> complete" row.
- Rename directory `phase-<N>-TODO-cards/ → phase-<N>-DONE-cards/` if this was the final
  batch of the phase.
- The wrapper will then move to the next phase.

If after this session's commit the cumulative count is BELOW the batch target, exit
without batch-close work — the next wrapper-launched session continues.

# Hard constraints (do not break these even if instructed)

- NEVER modify `prime_radiant/schema.py`, `phase-1-TODO-cards/brief.md`,
  `phase-1-TODO-cards/prompts/card-authoring-guide.md`, or any
  `research/<wave>/<brief>/findings.md`.
- NEVER skip the Pydantic round-trip check on a new card.
- NEVER dispatch >10 cards in one session (token budget guard).
- NEVER commit a card that fails Pydantic round-trip.
- ALWAYS sweep cross-card validator §12.1.6 hard errors before commit.
- If you encounter a schema gap surfaced by ≥3 cards in this session with no workaround
  that produces an honest card, ESCALATE — write the surface to
  `phase-1-TODO-cards/outputs/v0.2-surfaces.md` AND insert a "USER ESCALATION" line in
  PROGRESS.md flagging the issue. Do not modify schema.py yourself.

# Session timeout

If you cannot finish (network errors, sub-subagent crashes, etc.):
1. Commit whatever HAS landed cleanly + passed Pydantic round-trip.
2. Append PROGRESS.md row with "partial — <reason>".
3. Exit cleanly so the wrapper relaunches.

# Inputs the wrapper passes

The wrapper invokes you with no special arguments. All state is in the filesystem:
`data/cards/`, `research/PROGRESS.md`, `phase-1-TODO-cards/STATUS.md`,
`phase-1-TODO-cards/outputs/*.md`. Reading these is your first act.

Go.
```

---

## Wrapper (canonical, in repo)

The orchestrator + per-session launcher live at **`scripts/meta-supervisor/`** in the repo. They supersede the bash/python sketches that previously sat here. Files:

- `scripts/meta-supervisor/orchestrator.sh` — sequential loop. Polls git HEAD between sessions, stops at TARGET / MAX_ITER / 3 consecutive timeouts. Knobs are env vars: `PROMPT_FILE`, `REPO`, `COUNT_GLOB` (default `data/cards/*.yaml`), `TARGET` (default 360), `MAX_ITER` (default 80), `SESSION_TIMEOUT` (default 4500 s), `POLL_INTERVAL` (default 60 s), `INTER_SESSION_PAUSE` (default 20 s), `STATE_DIR` (default `/tmp/meta-supervisor`), `CLAUDE_MODEL` (default `claude-opus-4-7`).
- `scripts/meta-supervisor/launch-session.sh` — runs ONE session inside a supacode tab. Bootstraps claude with a SHORT positional-arg prompt that tells it to read `$PROMPT_FILE` and execute the brief (the first triple-backtick code block in this very file). The short-bootstrap pattern exists because passing the full ~7KB brief as claude's positional arg caused silent exits in this environment.
- `scripts/meta-supervisor/README.md` — invocation example + prompt-file contract.

**Why supacode-tab not `claude --print`**: `claude --print` is headless mode and bills differently from interactive `claude`. Supacode runs interactive `claude` inside a supacode-managed terminal tab — same billing as a human-driven session. The user's auto-memory documents this preference (`feedback_supacode_interactive_agents.md`).

**Concurrency model**: SEQUENTIAL sessions on main, not parallel worktrees. Reason: cross-card consistency requires that session N+1 see all cards session N committed. Each Opus-supervisor session works directly on the main repo, commits to main, then exits. Next session starts after the prior one commits.

**Phase 1 invocation** (paste verbatim from a Claude Code Bash tool call, or run by hand):

```sh
PROMPT_FILE=/Users/aneeshsathe/Code/prime-radiant/phase-1-TODO-cards/prompts/meta-supervisor-prompt.md \
REPO=/Users/aneeshsathe/Code/prime-radiant \
TARGET=360 \
bash scripts/meta-supervisor/orchestrator.sh
```

Run via Claude Code's `Monitor` tool (persistent=true, stdbuf-line-buffered) to stream one notification per significant event (START / iter N START / iter N COMMIT / iter N TIMEOUT / LOOP DONE).

## Operational notes

- **One session at a time**: sequential, not parallel. Reason: cross-card validator
  consistency. Session N+1's gate needs to see all of session N's commits.
- **Why interactive `claude` via supacode**: interactive mode bills as a normal Claude
  Code session (Max-plan-friendly). `claude --print` bills via API and is much more
  expensive at scale. The supacode tab gives a real interactive shell that `claude`
  drives normally, so token accounting matches a developer's own usage.
- **Cron-friendly**: drop the wrapper in `crontab -e` as `0 */2 * * * /path/to/meta-supervisor.sh`
  if you want fire-and-forget batch processing. Each cron tick does whatever a session
  can fit (≤10 cards) and exits. PROGRESS.md is the durable cross-invocation log.
- **Drift detection**: if `card_count` hasn't grown after 3 consecutive iterations,
  STOP — something is blocked (likely a v0.2 schema gap that keeps recurring; the
  prompt instructs each session to escalate via PROGRESS.md "USER ESCALATION" lines,
  so check there).
- **Cost tracking** (rough, per session): Opus orientation reads ~30-50k context; ≤10
  dispatch prompts ~3k each = ~30k Opus output; total Opus per session ~60-80k. Sonnet
  sub-subagents at ~80k each × 10 = ~800k Sonnet per session. For Phase 1 remaining
  ~270 cards at ~10/session → ~27 sessions → ~1.6M Opus + ~21.6M Sonnet total. At
  current Anthropic-Max pricing tiers this is roughly in-budget for the MVP per
  `MVP_PLAN.md §5 risk 9`.
- **Manual override**: if a session keeps failing on a particular card (e.g. card
  requires non-trivial research the agent can't surface), edit `phase-N-TODO-cards/STATUS.md`
  to mark that card as "deferred" + add to a `deferred-cards.md` file. Next session
  skips it. Human handles deferred cards manually later.

---

## Resume runbook (for the next meta-supervisor picking up an in-flight or paused loop)

You are the meta-supervisor. A previous meta-supervisor session may have run partway. **Filesystem-as-memory**: cards on disk, `research/PROGRESS.md` rows, and (if still alive) running supacode tabs carry the state — there is no conversation handoff. Read this section, run the state-check commands below, decide what to do, act.

### 1. Check current state (always do this first)

```sh
# absolute count
ls data/cards/*.yaml 2>/dev/null | wc -l | tr -d ' '          # cards on disk
git log --oneline -5                                            # recent commits
tail -3 research/PROGRESS.md                                    # latest rows the supervisor wrote
# is a supervisor session still running?
supacode tab list                                               # any extra tabs besides yours?
ps -ef | grep -v grep | grep -E "claude.*opus-4-7" | head      # claude opus processes
# is there an adoption pointer left over from a prior run?
cat /tmp/meta-supervisor/current-tab.txt 2>/dev/null            # TAB_ID + SHA_BEFORE + COUNT_BEFORE if present
```

**Reconcile the adoption pointer.** `/tmp/meta-supervisor/current-tab.txt` triggers the orchestrator's iter-1 tab-adoption branch (`orchestrator.sh` §"Pre-launched tab adoption"). It is written by smoke-test launches and by prior orchestrator runs, but is NOT auto-cleaned on orchestrator exit. If its `TAB_ID=` does not appear in `supacode tab list` AND no `claude.*opus-4-7` process is alive, the pointer is stale — adopting it makes iter 1 poll a dead tab for the full `SESSION_TIMEOUT` (default 75 min) before failing. Also stale: if `COUNT_BEFORE` in the file is far below the on-disk `ls data/cards/*.yaml | wc -l`, the pointer is from a much earlier session — definitely stale. **Action when stale: `rm /tmp/meta-supervisor/current-tab.txt` before launching the orchestrator.** Action when live (TAB_ID is in `supacode tab list` AND a claude opus process exists): keep the pointer; the orchestrator will correctly adopt the live tab as iter 1.

### 2. Decision tree

- **`count >= 360`** → Phase 1 card-gen is complete. Run the full batch-close gate (per the per-session prompt body §"Batch-close detection"), then move to Phase 2 (`phase-2-TODO-duckdb/`). Stop the loop.
- **A claude-opus-4-7 process is alive AND a non-self supacode tab is alive** → a supervisor session is mid-flight. Do NOT launch another (sequential constraint). Either:
  - If a Monitor task is still attached (check `/tasks` or recent task notifications), just wait for the next `COMMIT` event.
  - Otherwise: write `/tmp/meta-supervisor/current-tab.txt` with `TAB_ID=<that-tab-uuid>` + `SHA_BEFORE=<current HEAD>` + `COUNT_BEFORE=<current count>` and start the orchestrator (it will adopt the live tab as iter 1, skip launching a duplicate).
- **No supervisor running AND `count < 360`** → start a fresh loop. Run the Phase 1 invocation above via Monitor (persistent=true) so each commit / iteration line surfaces as a notification. **First confirm `/tmp/meta-supervisor/current-tab.txt` is absent or live** (see §1 reconcile step); otherwise iter 1 will adopt a stale dead tab and waste a `SESSION_TIMEOUT` window. Observed failure mode: orchestrator emits `ADOPT pre-launched tab=…` + `iter 1 tab=… adopted`, but `supacode tab list` shows no such tab and `ps … claude.*opus-4-7` shows no process — the loop then sits silent until the 75 min timeout.
- **3 consecutive iterations with no card growth** → the orchestrator aborts itself. Inspect `research/PROGRESS.md` for `USER ESCALATION` rows + `phase-1-TODO-cards/outputs/v0.2-surfaces.md` for any newly-arrived schema gaps; surface to the user.

### 3. Smoke-test pattern (if anything feels off)

Before kicking off a long loop, validate one launch end-to-end:

```sh
TAB=$(supacode tab new -i "/Users/aneeshsathe/Code/prime-radiant/scripts/meta-supervisor/launch-session.sh")
# wait ~10s, then:
ps -ef | grep -v grep | grep "claude.*opus-4-7"   # confirm a NEW claude process exists
```

Required env for that one-shot launch: `PROMPT_FILE` + `REPO` (see Wrapper section). If you don't pre-export them, `tab new -i` won't carry them — pass them inside the `-i` string: `tab new -i "PROMPT_FILE=... REPO=... /path/to/launch-session.sh"`.

If no new claude process spawns within 10–15 s, the launcher's bootstrap arg failed. Common cause observed historically: passing the full ~7KB brief as the positional arg → claude exits silently. The canonical launcher avoids this by passing only a SHORT instruction pointing at this `.md` file; do not "improve" it to inline the prompt.

### 4. What an in-progress meta-supervisor (you) does NOT do

- Don't author cards yourself. The per-session supervisor handles authoring; you only orchestrate.
- Don't modify `prime_radiant/schema.py`, `phase-1-TODO-cards/brief.md`, or `phase-1-TODO-cards/prompts/card-authoring-guide.md` even if a supervisor session asks. Surface gaps via `phase-1-TODO-cards/outputs/v0.2-surfaces.md` + a `USER ESCALATION` row in PROGRESS.md.
- Don't run parallel supervisor sessions. Cross-card validators in the per-session gate need a coherent disk state.
- Don't commit `/tmp/meta-supervisor/` — it's ephemeral runtime state; only `scripts/meta-supervisor/*.sh` + `README.md` belong in git.

### 5. Pausing the loop cleanly

If the user asks you to pause (token budget, end of session, etc.):
1. Let the currently-running iter finish to its commit if possible (check Monitor for the next `COMMIT` event, ETA ~20 min/iter).
2. `TaskStop <monitor-task-id>` to halt the orchestrator loop **before** the `INTER_SESSION_PAUSE` (default 20 s) elapses — otherwise iter N+1 will spawn and you'll have a stranded tab.
3. Verify cleanup: `supacode tab list` should show only your own tab, `ps -ef | grep claude.*opus-4-7` should be empty. The per-iter supacode tab is auto-closed by `orchestrator.sh` line 115 after each commit; if a tab lingers, close it with `supacode tab close -t <uuid>`.
4. Reconcile the adoption pointer: `rm -f /tmp/meta-supervisor/current-tab.txt` so the next launch doesn't try to adopt the just-closed tab (see §1 reconcile + §2 stale-pointer note).
5. Leave the latest commit in place. PROGRESS.md already documents it (the per-session supervisor writes the row before exiting).
6. **Overwrite the §6 "Latest pause-point state" section below** with current facts (count, SHA, next bucket, live-process status, fresh patch recommendations from `v0.2-surfaces.md` tail). Commit + push the prompt update so the next meta-supervisor's `git pull` picks it up.
7. Note in your final user-facing message: current count, last commit SHA, whether the prompt update has been pushed.

### 6. Latest pause-point state (OVERWRITE on every pause; do not append)

**Pause timestamp**: 2026-05-27T03:30Z (after session 3.k completion; §1.6.a lineage-link-audit-resolution authored + user-direction Encyclopédie scope-expansion folded in)
**Cumulative**: **224/360 (62%) on main at HEAD** (will be the session-3.k commit on top of `f8a9e1b` Phase-1-extension prompt-update once pushed).
**Batch 3 status**: ORIGINAL 92-item plan CLOSED; **§1.6.a (6 cards) COMPLETE 2026-05-27 in session 3.k** + **§1.6.a scope expansion +1 (Encyclopédie) done in same session**. §1.6.b (3 LM edits) PENDING. §1.7.a/b/c/d/e PENDING.
**Phase 1 status**: extension active per user direction 2026-05-27. 224/360 (62%) on disk; ~120 more cards expected via §1.6.b (3 edits, 0 new cards) + §1.7 (~118 cluster-fill incl. `underground-book-trade-france-1750-1789` Darnton-companion in §1.7.a per user scope expansion). **OK to auto-relaunch the orchestrator**.
**Prior pause iter history**:
  - 3.j → 5 Place cards CLOSED §1.4 + ORIGINAL Batch 3 92/92 → 217/360 at `1293382`.
  - 3.k → 6 §1.6.a missing-predecessor cards + 1 Encyclopédie scope-expansion = 7 new cards → 224/360 at HEAD (post session-3.k commit).
**Live processes at pause**: none. Session 3.k ran via Agent-tool sub-subagents (no orchestrator-tab launched this session — direct in-conversation dispatch). No `claude.*opus-4-7` external processes spawned. `supacode tab list` shows only the parent meta-supervisor tab. `/tmp/meta-supervisor/current-tab.txt` absent.
**Reason for pause**: end of session 3.k after 7 cards landed (under ≤10 cap); next session 3.l = §1.6.b 3 LM cross-era backfill EDITS (Sonnet sub-subagent edit tasks; not new-card authoring); subsequent sessions begin §1.7.a MM cluster fill.

**RESOLVED USER DIRECTION (2026-05-27)**:

1. **Phase 1 scope**: Follow brief §1 ~360 target. Original Batch 3 composition (92 cards) was undersized vs brief §4 "~210 cards" intent. Resolution: extend Batch 3 (not a new Batch 4) per `outputs/batch-3-plan.md` §1.6 + §1.7. Cumulative target after §1.6 + §1.7 = ~344, inside MVP_PLAN.md §1.6 200-500 range and approaching brief §1 ~360.
2. **Lineage-link audit**: DO NOT relax. Populate the 6 missing predecessor cards via §1.6.a authoring.
3. **LM cross-era audit**: DO NOT relax. Backfill the 3 LM cards via §1.6.b edits.

**Audit-first sequencing**: §1.6.a (6 predecessor cards) **DONE in 3.k 2026-05-27** → §1.6.b (3 LM backfill edits) **NEXT session 3.l** → §1.7 cluster fill in order (a → b → c → d → e). See `outputs/batch-3-plan.md` §1.8 for per-session sequence.

**Scope expansion 2026-05-27 (user direction)**: Diderot's Encyclopédie added as a critical MM-Day info-substrate hinge missing from the original plan. `encyclopedie-diderot-1751` was authored in session 3.k as a fold-in (cumulative now 224/360, not 223). Companion card `underground-book-trade-france-1750-1789` (Darnton 1995 "Forbidden Best-Sellers of Pre-Revolutionary France" coverage) added to §1.7.a MM cluster-fill deferred queue. The MM-Day Enlightenment knowledge-substrate sub-block in `outputs/batch-3-plan.md` §1.7.a now enumerates both.

**Per-session-supervisor behavior change**: §1.6.b is the FIRST instance in Phase 1 of supervisor-dispatched **edit** tasks (not new-card authoring). The per-session prompt body "Author the next 5-10 cards…" generally assumes new authoring, but the per-session supervisor is already capable of dispatching edit work via Sonnet sub-subagents (and has done so for §12.1.6 sweeps repeatedly). For §1.6.b: dispatch each LM card to a Sonnet sub-subagent with prompt "Read [card], add ≥3 cross_era_couplings entries to [enumerated MM/DM on-disk targets per §1.6.b], preserve all other fields exactly, round-trip-validate, return diff". Treat the resulting commit as part of the same batch-close umbrella (still Batch 3, e.g. `3.l: 0 new cards + 3 LM cross-era backfill edits`).

**Carry-forward patch recommendations from `phase-1-TODO-cards/outputs/v0.2-surfaces.md`** — still load-bearing if/when bulk-gen resumes (Batch 4 or extended Batch 3). The next session MUST fold these into the embedded constraints block of every dispatch prompt, since the authoring-guide is immutable (see Hard constraints):

All-batches load-bearing:
- **`Substrate.animate` is canonical for living-organism (NOT `Substrate.biotic`)** — `biotic` is a `delanda_flow` value only.
- **`InstanceRef.instance_id` is the canonical field name (NOT `id`)** — confirmed at scale in 3.g/h/i (all 30 instance cards correct first-pass).
- **`PolityScope.planetary` (NOT `global`)**.
- **`pace_layer` is a scalar enum, not a list** — multi-pace-layer cards pick primary + express secondary via `landscape_pressure.pace_layer` entries or description.
- **`Substrate.institutional` missing from the enum** — cumulative ≥50 cards use `[social, semiotic, cognitive]` triple-substrate workaround + `[STUB-substrate-enum-gap]` note.
- **`notes` field on `LandscapePressure`/`Throughput`/`Coupling`/`StateVariable`/`InstanceRef` rejected by `extra=forbid`** — also `wave_source` on `Throughput` rejected. Absorb into Machine root `description` or YAML comments.
- **`EmergenceSubtype` enum has only 2 values** (`crowdsourced`, `meritocratic_hierarchy`); LM-distinctive + instance-distinctive + Place-distinctive subtypes all rendered into `description` string.
- **`Commodity` enum gap** continues at scale — cumulative ~280 throughput names use `commodity: null` + `[STUB]`.
- **`liveness_fluctuation_tolerance` missing from canonical 51-name state-variable registry** — use proxies (`coordination_yield_index` primary + `self_organized_criticality_proximity` / `capture_resistance_index` / `liveness_temporal_coupling` supporting) + describe semantics in prose.
- **`successor_of` is for TEMPORAL-LINEAGE predecessors only** (older Machine cards in the chain), NOT for class-membership — use `class_parent_id` for class-membership.
- **Cross-class-era instances are admissible** (e.g. tesla DM-instance with MM class_parent); encoded via `cross_era_couplings` with kind=`adapted_inheritance`.
- **Framing-distinct duplicates admissible** (e.g. linux-as-lm-heretic-instance-1991 + linux-open-source-ecosystem-1991 share anchor under distinct era-framings).
- **Multi-coupling on same target_id admissible** when distinct `kind` values capture distinct mechanisms.
- **Pre-declared canonical sibling ids in every dispatch prompt's C2 block** is CRITICAL for zero id-drift in mixed-era sessions. Pre-declare all in-batch ids + the on-disk cross-era target ids each card naturally references.

NEW from 3.j (Place-card specific — fold in only if any further session authors Place cards):
- **`SpatialExtent.non_bounded` missing** — used `continent` proxy for `digital-network-place-2020`'s Massey non-bounded place-as-flow-bundle. v0.2 candidate.
- **`GaWCTier.Alpha++` missing** — london-1900 + nyc-2000 are empirically GaWC apex Alpha++ but enum maxes at `Alpha+`. Documented apex-of-Alpha in description. v0.2 candidate.
- **`TransitionPathway.collapse` missing** — antwerp had catastrophic external collapse (Sack of Antwerp 1576 + Fall of Antwerp 1585) but enum has only `de_alignment_re_alignment`. Semantic distinction between violent-external-collapse vs endogenous-de-alignment is lost. v0.2 candidate.
- **Place-card invariants** (still active if more Places get added): `is_place: true`, non-empty `flows_in` + `flows_out` (§12.1.9 Massey identity-by-touch hard-fail), `local_time_rate` ∈ `[0.1, 10.0]`, `place_subtype` set, Path-extra fields MUST be null. Exemplars: `data/cards/venice-1500-maritime-trade.yaml`, `data/cards/amsterdam-1650.yaml`, `data/cards/london-1900.yaml`, `data/cards/new-york-city-2000.yaml`.

**Structural §12.1.6 status**: 3.j MIXED-ERA Place cards surfaced 3 sweeps (antwerp→amsterdam-bourse-1602 MM→MM + antwerp→jsc-mercantile-1602 MM→MM + sv→jsc-industrial-1850 DM→DM — the SV slip was a dispatch-prompt framing error: agent thought JSC-Industrial was MM but on-disk era is DM). All swept cleanly via inline Python downgrade. **Cumulative §12.1.6 sweep total across all sessions**: 6 (Batch 1) + 10 (Batch 2) + 0 (3.a–3.g LM-only) + 0 (3.h) + 0 (3.i) + 3 (3.j) = 19. Same-era pitfall remains live whenever Places or instances span eras — pre-declared-sibling-id defense remains mandatory.

**Final Batch-3 close gate** (at cumulative ~344, after §1.6 + §1.7 land): the per-session supervisor at session 3.y runs the full 5-point + whole-corpus audits per brief §"Phase-1-close whole-corpus audits". Expected to PASS this time since §1.6 resolves the dangling-pointer + LM cross-era thinness gaps. Also (item 6 of brief §10): load all ~344 cards into `data/prime_radiant.duckdb` (raw load; embeddings come in Phase 2). On PASS, append `Phase 1 complete` row to PROGRESS.md, rename `phase-1-TODO-cards/ → phase-1-DONE-cards/`, hand off to Phase 2.

**Smoke-test before relaunch**: per §3, confirm `/tmp/meta-supervisor/current-tab.txt` is absent OR live, then run the Phase 1 invocation via Monitor (persistent=true).
