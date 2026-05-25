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
   (batch-1/2/3), cumulative card count on disk (the "/<target>" number), what was last committed.
3. `phase-1-TODO-cards/STATUS.md` — find which Batch-N checkboxes are unticked. Determine
   which cards remain in the current batch's TODO list.
4. `phase-1-TODO-cards/outputs/batch-<N>-plan.md` — the canonical seed list for batch N
   (card ids + atlas/Wave-6 source). Pick the next 5-10 cards not yet on disk.
5. `prime_radiant/schema.py` (§12.1 invariants ~L1232-1360; CrossEraCouplingKind line 194;
   SuccessionType line 207; P29 validators).
6. `phase-1-TODO-cards/prompts/card-authoring-guide.md` — the system prompt for sub-subagents
   (pass verbatim citation in each dispatch).
7. `data/cards/` — list of cards already on disk. Don't redispatch what's there.

# Mission for this session

Author the next 5-10 cards from the current batch's plan via Sonnet sub-subagents (Agent tool,
`model: sonnet`). Each dispatch prompt:
- Names the card id + output file path + bucket.
- References 3-5 reading-list items (card-authoring-guide + schema + 1-2 closest exemplars
  on disk + atlas/Wave-6 seed line range).
- Carries the embedded constraints block (lineage-vs-cross-era §12.1.6 reminder per
  Batch-1 v0.2-surfaces.md; emergence_subtype workaround; Commodity-null workaround).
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

## Wrapper sketch (supacode pattern — NOT `claude --print`)

**Why supacode-tab not `claude --print`**: `claude --print` is headless mode and bills differently from interactive `claude`. Supacode runs interactive `claude` inside a supacode-managed terminal tab — same billing as a human-driven session. The user's auto-memory documents this preference (`feedback_supacode_interactive_agents.md`).

**Concurrency model**: SEQUENTIAL sessions on main, not parallel worktrees. Reason: cross-card consistency requires that session N+1 see all cards session N committed. Each Opus-supervisor session works directly on the main repo, commits to main, then exits. Next session starts after the prior one commits.

```bash
#!/bin/bash
# meta-supervisor.sh — loops sequential Opus-supervisor sessions until target reached.
#
# Each iteration:
#   1. Check current card count + git HEAD
#   2. Open a supacode tab with interactive `claude` in the main repo
#   3. Paste the meta-supervisor prompt
#   4. Wait for the session to commit a new SHA + close its tab (or hit 1hr timeout)
#   5. Loop until target

PROMPT_FILE=/Users/aneeshsathe/Code/prime-radiant/phase-1-TODO-cards/prompts/meta-supervisor-prompt.md
REPO=/Users/aneeshsathe/Code/prime-radiant
TARGET=360          # Phase 1 target per MVP_PLAN.md §3
MAX_ITERATIONS=80
SESSION_TIMEOUT=3600  # 1hr per session

cd "$REPO" || exit 1

for i in $(seq 1 $MAX_ITERATIONS); do
  count=$(ls data/cards/*.yaml 2>/dev/null | wc -l | tr -d ' ')
  sha_before=$(git rev-parse HEAD)
  echo "=== Iteration $i — $count/$TARGET cards ==="

  if [ "$count" -ge "$TARGET" ]; then
    echo "Target $TARGET reached. Exiting."
    break
  fi

  # Launch supacode tab with interactive claude in the main repo cwd.
  # Per feedback_supacode_direct_command: invoke `supacode tab new -i` directly,
  # not wrapped in another script.
  tab_id=$(supacode tab new -i \
    --cwd "$REPO" \
    --command "claude --model claude-opus-4-7" \
    --send-stdin "$(cat "$PROMPT_FILE")" \
    --return-id)

  echo "Launched session in supacode tab $tab_id. Polling for commit..."

  # Poll filesystem: wait for git HEAD to advance OR for tab to close OR timeout
  start=$(date +%s)
  while true; do
    sha_now=$(git rev-parse HEAD)
    tab_alive=$(supacode tab status "$tab_id" 2>/dev/null | grep -c alive)
    elapsed=$(($(date +%s) - start))

    if [ "$sha_now" != "$sha_before" ]; then
      echo "Iteration $i committed new SHA $sha_now. Cards: $count → $(ls data/cards/*.yaml | wc -l | tr -d ' ')."
      break
    fi

    if [ "$tab_alive" = "0" ]; then
      echo "WARN: tab $tab_id died without committing. Cards unchanged at $count."
      break
    fi

    if [ "$elapsed" -ge "$SESSION_TIMEOUT" ]; then
      echo "WARN: iteration $i hit ${SESSION_TIMEOUT}s timeout. Closing tab."
      supacode tab close "$tab_id"
      break
    fi

    sleep 30
  done

  sleep 30  # brief pause between sessions
done

echo "Loop complete. Final count: $(ls data/cards/*.yaml | wc -l | tr -d ' ')/$TARGET."
```

## Python wrapper (more robust polling)

```python
#!/usr/bin/env python3
"""meta-supervisor.py — sequential Opus-supervisor sessions via supacode tabs."""
import subprocess, time, sys
from pathlib import Path

REPO = Path("/Users/aneeshsathe/Code/prime-radiant")
PROMPT = (REPO / "phase-1-TODO-cards/prompts/meta-supervisor-prompt.md").read_text()
TARGET = 360
MAX_ITERS = 80
SESSION_TIMEOUT = 3600  # 1hr per session

def card_count():
    return len(list((REPO / "data/cards").glob("*.yaml")))

def head_sha():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO).decode().strip()

def tab_alive(tab_id):
    r = subprocess.run(["supacode", "tab", "status", tab_id],
                       capture_output=True, text=True)
    return "alive" in r.stdout

for i in range(1, MAX_ITERS + 1):
    count = card_count()
    sha_before = head_sha()
    print(f"=== Iteration {i} — {count}/{TARGET} cards ===")
    if count >= TARGET:
        print("Target reached.")
        sys.exit(0)

    # Launch supacode tab with interactive Opus claude.
    # `supacode tab new -i` returns the tab id on stdout per docs.
    launch = subprocess.run(
        ["supacode", "tab", "new", "-i",
         "--cwd", str(REPO),
         "--command", "claude --model claude-opus-4-7",
         "--send-stdin", PROMPT,
         "--return-id"],
        capture_output=True, text=True,
    )
    tab_id = launch.stdout.strip()
    print(f"Launched session in supacode tab {tab_id}. Polling...")

    # Poll: wait for HEAD to advance OR tab dies OR timeout
    start = time.time()
    while True:
        if head_sha() != sha_before:
            print(f"Iteration {i} committed. Cards: {count} → {card_count()}")
            break
        if not tab_alive(tab_id):
            print(f"WARN: tab {tab_id} died without committing. Cards unchanged.")
            break
        if time.time() - start >= SESSION_TIMEOUT:
            print(f"WARN: iteration {i} hit {SESSION_TIMEOUT}s timeout. Closing tab.")
            subprocess.run(["supacode", "tab", "close", tab_id])
            break
        time.sleep(30)

    time.sleep(30)

print(f"Loop complete. Final count: {card_count()}/{TARGET}.")
```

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
