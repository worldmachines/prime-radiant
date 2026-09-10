# Meta-supervisor prompt — Phase 1 bulk Machine-Card generation (worktree topology)

**Audience**: the **meta-supervisor** — a single Opus agent (you) running in the primary
working tree on `main`. You do NOT author cards and you do NOT dispatch Sonnet directly.
You orchestrate **per-session supervisor agents**, each launched in its own **supacode
worktree**, and each of those worktree agents dispatches **Sonnet sub-subagents** (Agent
tool) to author the actual cards. You set up worktrees, launch the agents, watch sentinels
with `Monitor`, then merge their branches back to `main`.

## Three-tier topology (read this first)

```
Tier 0  META-SUPERVISOR (you)              — main working tree; orchestrates; merges; never authors
   │  supacode worktree-new + tab new -i 'claude --dangerously-skip-permissions'
   ▼
Tier 1  PER-SESSION SUPERVISOR (worktree)  — one supacode worktree + branch per session;
   │                                          authors ≤10 cards via Sonnet; runs gate;
   │  Agent tool, model: sonnet              commits to its branch; writes sentinel; exits
   ▼
Tier 2  SONNET SUB-SUBAGENT (Agent tool)   — authors ONE card (or a 2–3-card lineage bundle)
```

**Why worktrees** (not tabs in the shared tree, not direct Agent dispatch from one session):
parallel per-session supervisors mutate `data/01_raw/cards/` concurrently. Agents sharing a
working tree clobber each other's branch state via `git checkout` (the 2026-05-27 incident in
`CLAUDE.md`). One worktree + branch per session isolates them; the meta-supervisor rebases/
merges sequentially so the cross-card validator always sees a coherent disk state at merge time.

**Why Sonnet sub-subagents inside each worktree** (not the worktree agent authoring directly):
card authoring is parallel-cheap (cards are 650–900 lines of YAML, no git isolation needed
between cards in one cluster). The worktree agent fans out ≤6 Sonnet sub-subagents via the
`Agent` tool with `model: sonnet`, one card each, then gates + commits the bundle.

---

## ⚠️ PATH FACTS (the repo moved to the Kedro `src/` layout — these are authoritative)

Older docs in this tree say `data/cards/` and `prime_radiant/schema.py`. Those are STALE.
Everywhere in THIS prompt and in every prompt you generate, use:

| Use this | NOT this (stale) |
|---|---|
| `data/01_raw/cards/` | `data/cards/` |
| `src/prime_radiant/schema.py` | `prime_radiant/schema.py` |
| `from prime_radiant.schema import Machine` (works under `uv run`) | `import MachineCard` |
| schema class is **`Machine`** | `MachineCard` (does not exist) |
| `data/08_reporting/prime_radiant.duckdb` | `data/prime_radiant.duckdb` |
| glob `data/01_raw/cards/*.yaml` | `data/cards/*.yaml` |

The round-trip command (canonical form — paste into every dispatch + gate):

```sh
uv run python -c "import yaml; from prime_radiant.schema import Machine; \
    m = Machine(**yaml.safe_load(open('data/01_raw/cards/<id>.yaml'))); print('OK', m.id)"
```

---

## Current state (verify against disk before launching anything)

- **255 cards** on branch **`create-cards`** in `data/01_raw/cards/` (NOT yet on `main`). Target **500** (MVP_PLAN §1.6 ceiling; floor 200 long cleared).
- **Branch / merge model (set 2026-06-02)**: all Phase-0 + Phase-1 work lands on the long-lived integration branch **`create-cards`** (LOCAL, **no push**). Merge to `main` is performed SEPARATELY by another agent on user request — the meta-supervisor does **NOT** merge to main and does **NOT** push. If you use supacode worktrees, base them off and merge them back to `create-cards`, never `main`.
- **Phase 0 §8.1 remediation: COMPLETE (357 → 0)** — done 2026-06-02 (339 mechanical `temporal_window[0]` fixes + 10 judgment couplings + 5 snapshot, across 155 cards; 0 false-positive escalations). Re-check anytime with `uv run kedro run --pipeline=ingest_cards` then count `data/08_reporting/ingest_errors.json`. Do not re-run remediation unless the count regresses.
- Last completed session was **3.n** (21 §1.7.a cards, 2026-06-02). **Next is 3.o.**
- **§1.7.a MM CORE cluster: COMPLETE.** Its non-Western expansion (+20) is **3/20 done** (mali, inca, mongol-yuan); **~17 remain** (songhai, aksum, kongo, zulu, aztec, vijayanagara, khmer-angkor, srivijaya, majapahit, mamluk, safavid, cossack, tibetan-ganden, korean-joseon, mongol-yam-relay, potosi, bantu). Seed list: `phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7.a expansion (lines ~395-416).
- **3.o options**: continue §1.7.a non-Western expansion (~17 left) OR advance to §1.7.b DM cluster fill, then §1.7.c … §1.7.r alphabetically. **Skip any id already on disk** (`ls data/01_raw/cards/`) — 3.n found 3 plan candidates were already-covered duplicates (krupp-thyssen≡krupp-armaments-1811, mm-34-bbc≡broadcast-media-bbc-rca-1922, nyse-1817≡nyse-market-maker-1792).
- **Dispatch pattern that worked (2026-06-02)**: Phase-0 + 3.n were executed by the meta-supervisor dispatching Sonnet sub-subagents **directly via the Agent tool** (`model: sonnet`), one card each, working on `create-cards`, **not** via per-session supacode worktrees. Rationale: Agent-tool subagents run in the meta-supervisor's own cwd (= the `create-cards` worktree), so work lands directly on the integration branch with **one gate + one commit per session**. supacode worktrees were verified to work from here (`worktree-new` + `tab new -i 'claude…'`, teardown needs `git worktree remove -f -f`) if true parallel-session isolation is ever needed — but for a single accumulating branch, direct Agent dispatch was clean (§12.1.6 sweep = 0). Each dispatch reads shared instructions from a `/tmp/pr-author-common.md`-style file + the on-disk `card-authoring-guide.md` rather than pasting the 722-line guide inline.

---

# Phase 0 — Remediate existing arrow-of-time violations (RUN FIRST, before any new cards)

`main` carries **357 §8.1 arrow-of-time violations across 155 of 234 cards** (snapshot as of
2026-06-02 in `data/08_reporting/ingest_errors.json`). 99% are `coupling.t_from < endpoint.t_active_start`
(182 src-side + 170 dst-side); 5 are `snapshot.year_range[1] > t_active_end`. Fix the corpus BEFORE
it grows, otherwise the ~250 new cards add violations at the same ~66% rate.

### Step R1 — Regenerate the authoritative violation list

The committed `ingest_errors.json` may be stale. Regenerate it, then group by card:

```sh
uv run kedro run --pipeline=ingest_cards     # rewrites data/08_reporting/ingest_errors.json
uv run python -c "
import json, collections
errs = json.load(open('data/08_reporting/ingest_errors.json'))
bycard = collections.defaultdict(list)
for e in errs: bycard[e['card_id']].append(e)
print('total violations:', len(errs), 'across', len(bycard), 'cards')
for cid, es in sorted(bycard.items(), key=lambda kv:-len(kv[1])):
    print(f'{len(es):3d}  {cid}')
"
```

### Step R2 — Dispatch remediation worktree sessions (MODE=REMEDIATE)

Same worktree topology as authoring, but the Tier-1 supervisor runs in **MODE=REMEDIATE**: it
dispatches Sonnet sub-subagents to **edit** existing cards (the 3.l edit-task precedent), not author new ones.
Batch ≤10 violating cards per worktree session (`feat/cards-fix-NN`). The per-session prompt (template
below, MODE=REMEDIATE branch) passes each fixer its card's exact violation list (card_id + field_path +
rule + value from Step R1).

The fix per violation:
- `coupling.t_from < endpoint.t_active_start` → look up BOTH endpoints' `t_active_start`
  (`uv run python -c "import yaml; print(yaml.safe_load(open('data/01_raw/cards/<id>.yaml')).get('t_active_start'))"`),
  set `t_from = max(src.t_active_start, dst.t_active_start)`. If that pushes `t_from` past the coupling's
  `t_to`, widen `t_to` to ≥ `t_from` or drop the coupling if it becomes nonsensical (note in description).
- `snapshot.year_range[1] > t_active_end` → clamp `year_range[1]` to `t_active_end`.
- Preserve every other field byte-for-byte; this is a surgical edit, not a re-author.

### Step R3 — Remediation gate (per worktree, before commit)

1. Pydantic round-trip every edited card.
2. Re-run the §8.1 check on the worktree's cards (re-run ingest or the validator) — the edited cards
   must produce **zero** §8.1 violations (or a documented, justified exception in the sentinel body).
3. Cross-card validators still PASS (the edits must not introduce §12.1.6 errors).
4. Commit `Phase 1 fix-NN: <count> cards remediated (§8.1 arrow-of-time)`, write sentinel, exit.

### Step R4 — Meta-supervisor merges + tracks the burn-down

Merge each `feat/cards-fix-NN` branch sequentially (Step 5 of the Tier-0 loop). After each merge,
re-run Step R1's count. **Phase 0 closes when the corpus-wide §8.1 violation count is 0** (or only
documented exceptions remain). Only then advance to §1.7.n new-card authoring.

This is also the moment to settle Q7 if you want: if any violations are genuine spec-too-strict false
positives (a coupling legitimately dated at a shared birth year tripping a strict `<`), surface them to
the user as "loosen §8.1 to `≤`" candidates rather than mangling honest card data. Do NOT modify the
validator yourself — that is a user-owned decision; remediate the data and escalate the spec question.

---

# Tier 0 — Meta-supervisor loop (what YOU do each cycle)

You run a cycle per worktree session. Cycles are **sequential at the merge boundary** (the
cross-card validator must see prior commits), but you MAY have up to **3 worktrees authoring
in parallel** as long as their card-id sets and clusters are **disjoint** (CLAUDE.md
non-overlapping-subtree rule). Merge them one at a time.

### Step 1 — Pick the session's card set + pre-flight era-verification

1. `ls data/01_raw/cards/ | wc -l` and `tail -3 research/PROGRESS.md` to confirm cumulative + last sub-letter.
2. From `batch-3-plan.md` §1.7, choose the next 5–10 card ids from the next-incomplete cluster
   (alphabetical). Confirm none are already on disk.
3. **Mandatory pre-flight**: for every on-disk card you will name as a `cross_era_couplings.target_id`
   in a dispatch prompt, verify its REAL era — do not trust date-suffix heuristics
   (MM-Day-Dusk runs to ~1970; `bretton-woods-1944`, `us-new-deal-1933`, `post-humboldtian-1810`
   are all **MM**):

   ```sh
   uv run python -c "import yaml; print(yaml.safe_load(open('data/01_raw/cards/<id>.yaml'))['parent_machine'])"
   ```

   This is the root-cause fix for the §12.1.6 same-era-as-cross-era HARD-FAILs that bit 3.j and 3.m.
4. Pre-declare the **canonical sibling-id list** with inline era-tags (`[MM]`/`[DM]`/`[LM]`) for every
   cross-era target — this prevents id-drift between the parallel Sonnet sub-subagents the worktree
   agent will spawn.

### Step 2 — Create the worktree + branch

```sh
SUB=3.n                                   # this session's alpha suffix (3.n, 3.o, …)
NAME=cards-$SUB
WT=$(supacode repo worktree-new --branch feat/$NAME --base main --name pr-$NAME)
# capture the worktree id / path that worktree-new prints — you need it for `tab new -w`
```

### Step 3 — Write the per-session prompt to a file, then launch the worktree agent

Render the **Tier 1 per-session prompt** (template below) with this session's cluster, card-id
list, pre-flighted era-tagged sibling list, and the sub-letter. Write it to
`/tmp/pr-$NAME-prompt.txt`. Then launch interactive `claude` inside the worktree:

```sh
supacode tab new -w "$WT" -i 'claude --dangerously-skip-permissions "$(cat /tmp/pr-cards-3.n-prompt.txt)"'
```

Interactive (never `--print`): bills as a Max-plan session, and the user can attach mid-run.
The worktree agent inherits the session's default model (Opus); its Sonnet sub-subagents are
pinned via the Agent tool `model: sonnet`.

### Step 4 — Arm a Monitor sentinel (one per worktree)

The worktree agent writes `DONE feat/cards-<sub>` to `/tmp/pr-cards-<sub>-DONE.txt` on completion.
Supacode-tab agents run outside your harness — without a Monitor you only learn it finished when
the user tells you. Arm this **verbatim** (edit the two `<sub>` placeholders):

```python
Monitor(
    description="cards-<sub> worktree supervisor sentinel",
    persistent=True,
    timeout_ms=3_600_000,
    command="""SENTINEL=/tmp/pr-cards-<sub>-DONE.txt
until [ -f "$SENTINEL" ]; do sleep 30; done
BODY=$(cat "$SENTINEL")
TIP=$(git -C /Users/aneeshsathe/Code/worldmachines-related/prime-radiant log feat/cards-<sub> --oneline -1 2>/dev/null || echo "n/a")
AHEAD=$(git -C /Users/aneeshsathe/Code/worldmachines-related/prime-radiant rev-list --count main..feat/cards-<sub> 2>/dev/null || echo "?")
DIFF=$(git -C /Users/aneeshsathe/Code/worldmachines-related/prime-radiant diff --shortstat main..feat/cards-<sub> 2>/dev/null || echo "n/a")
echo "SENTINEL_FOUND cards-<sub> | body=\\"$BODY\\" | tip=$TIP | ahead=$AHEAD | diff=$DIFF"
""",
)
```

### Step 5 — On notification: validate, merge, clean up

When the Monitor fires:

1. Inspect: `git -C <repo> log main..feat/cards-<sub> --oneline` and `git diff --stat main..feat/cards-<sub>`.
   Confirm only `data/01_raw/cards/` (+ STATUS/PROGRESS/outputs) changed.
2. **Run the full cross-card validator against the would-be-merged state** (fetch the branch's cards):

   ```sh
   git -C <repo> checkout feat/cards-<sub> -- data/01_raw/cards/   # stage branch cards into main tree, OR merge into a temp
   uv run python -c "
   import yaml, glob, warnings
   from prime_radiant.schema import Machine, MachineCardWarning
   from prime_radiant.validators import validate_card_collection, CrossCardValidationError
   cards=[]
   for p in sorted(glob.glob('data/01_raw/cards/*.yaml')):
       with warnings.catch_warnings():
           warnings.simplefilter('ignore', MachineCardWarning)
           cards.append(Machine(**yaml.safe_load(open(p))))
   try:
       validate_card_collection(cards); print(f'PASS {len(cards)} cards')
   except CrossCardValidationError as e:
       print(f'HARD-FAIL: {e}')
   "
   ```

3. On HARD-FAIL (typically §12.1.6 same-era cross-era, or id-drift between parallel worktrees):
   sweep — downgrade same-era `cross_era_couplings` entries to intra-era `couplings`, or `Edit`
   the drifted target id — then re-validate.
4. **Merge to main**: ff-merge if the branch is linear on main (`git merge --ff-only feat/cards-<sub>`);
   otherwise rebase the branch onto main first. With parallel worktrees, merge them **one at a time**,
   re-running the validator after each merge (a [STUB-target] soft warning for a sibling still in another
   unmerged worktree is admissible and resolves when that worktree merges).
5. Push: `git push origin main` (only when the user has asked you to push; otherwise leave on local main).
6. Close the worktree tab: `supacode tab close -t <tab-id>`. Remove the worktree if `worktree-new`
   created a disposable one.
7. `TaskStop` the fired Monitor if it didn't self-exit (the bounded `until` loop exits on its own).

### Step 6 — Loop or stop

- **Cumulative < 500 and clusters remain** → pick the next sub-letter (3.o, 3.p, …) and repeat Step 1.
- **Cumulative ≥ 500** (hard ceiling) → HALT. Run the **Batch-3 close** (below). Do not author more.
- **3 consecutive sessions with no net new cards** → stop and surface to the user (likely a systematic
  authoring error or an exhausted cluster list).

### Batch-3 close (final cycle only, when cumulative ≥ 500 or user calls it)

- Full 5-point gate: Pydantic + cross-card validators + 10-card random manual spot-check +
  Opus-judge spot-check on 5 (`phase-4-TODO-reasoning/prompts/opus-card-quality-judge.md`) +
  v0.2 systematic-gap escalation check.
- Whole-corpus audits (`brief.md` §10): lineage-link (zero dangling `successor_of`/`preceded_by`);
  cross-era (every LM card ≥3 on-disk MM/DM `cross_era_couplings`); Tensions coverage
  (`grep -L '## Tensions' data/01_raw/cards/*.yaml` returns empty — every card on disk carries
  the heading, whether authored with it or batch-augmented by `scripts/augment_tensions.py`).
- Raw-load all cards into `data/08_reporting/prime_radiant.duckdb` (sanity that the schema round-trips
  through the DB) — or run `uv run kedro run --pipeline=ingest_cards`.
- Produce `phase-1-DONE-cards/HANDOFF_REPORT.md` (`brief.md` §9); append a "Phase 1 complete" PROGRESS row;
  rename `phase-1-TODO-cards/ → phase-1-DONE-cards/`.

---

# Tier 1 — Per-session supervisor prompt (TEMPLATE)

**This is what you write to `/tmp/pr-cards-<sub>-prompt.txt` and pass to the worktree `claude`.**
Substitute `<sub>`, `<cluster>`, `<card-id-list>`, and `<era-tagged-sibling-list>` per session.
It is self-contained — the worktree agent has its own fresh context.

```
You are a Phase 1 per-session card supervisor for Prime Radiant, running INSIDE a dedicated
supacode worktree on branch feat/cards-<sub>. Author ≤10 Machine Cards via parallel Sonnet
sub-subagents, run the lightweight gate, COMMIT TO YOUR BRANCH, write a sentinel, and exit.
The meta-supervisor will merge your branch to main — you do NOT touch main, you do NOT push.

# PATHS (authoritative — the repo uses the Kedro src/ layout)
- Cards:   data/01_raw/cards/<id>.yaml          (NOT data/cards/)
- Schema:  src/prime_radiant/schema.py, class `Machine`, import `from prime_radiant.schema import Machine`
- DuckDB:  data/08_reporting/prime_radiant.duckdb
- Round-trip (run for every card before declaring it done):
    uv run python -c "import yaml; from prime_radiant.schema import Machine; \
      m = Machine(**yaml.safe_load(open('data/01_raw/cards/<id>.yaml'))); print('OK', m.id)"

# Orientation (read in order, in THIS worktree)
1. phase-1-TODO-cards/brief.md — Phase 1 contract (target 500, floor 200).
2. phase-1-TODO-cards/prompts/card-authoring-guide.md — the Sonnet sub-subagent SYSTEM PROMPT
   (30-pitfall reference, incl. §B.14 Tensions-heading requirement added 2026-08-08 — every new
   card's `description` must end with a `## Tensions` section). Immutable — patches ride in the
   Live patches block below.
3. src/prime_radiant/schema.py — §12.1 invariants; `CrossEraCouplingKind`; `SuccessionType`;
   P29 (do NOT confuse SuccessionType with TransitionPathway — `substrate_jump` is a TransitionPathway).
4. data/01_raw/cards/ — closest exemplars to imitate (pick by shape: Place / lineage-member /
   classes-first instance / LM motor=null). Don't redispatch ids already on disk.
5. phase-1-TODO-cards/outputs/v0.2-surfaces.md — tail for fresh patches; fold into dispatch prompts.

# MODE (the meta-supervisor sets exactly one)
MODE=<AUTHOR|REMEDIATE>

## If MODE=REMEDIATE — fix existing cards' §8.1 arrow-of-time violations (NO new cards)
Cards to fix (each with its exact violation list):
  <card-id + field_path + rule + value, per violation>
For each violation:
  - `coupling.t_from < endpoint.t_active_start` → look up BOTH endpoints' t_active_start
    (uv run python -c "import yaml; print(yaml.safe_load(open('data/01_raw/cards/<id>.yaml')).get('t_active_start'))"),
    set t_from = max(src.t_active_start, dst.t_active_start). If that exceeds t_to, widen t_to to ≥ t_from,
    or drop the coupling if it becomes nonsensical (note why in description).
  - `snapshot.year_range[1] > t_active_end` → clamp year_range[1] to t_active_end.
  - Preserve EVERY other field byte-for-byte — surgical edit via Sonnet sub-subagent (Agent tool, model: sonnet),
    one card (or small bundle) per agent. Round-trip each edited card.
Gate (REMEDIATE): Pydantic round-trip + re-run §8.1 check (edited cards must show ZERO §8.1 violations) +
  cross-card validators still PASS (no new §12.1.6). Commit "Phase 1 fix-NN: <count> cards remediated
  (§8.1 arrow-of-time)". Then jump to "# Commit to YOUR branch + sentinel" below. Skip the AUTHOR sections.
If a violation looks like a spec-too-strict false positive (coupling honestly dated at a shared birth
year), do NOT mangle the data — note it in your sentinel body as a "loosen §8.1" candidate for the user.

## If MODE=AUTHOR — author new cards (default)
Cluster: <cluster>  (e.g. "§1.7.a MM fill — pre-modern empires + industrial firms")
Cards to author (these ids only; skip any already on disk):
  <card-id-list>
Pre-flighted cross-era sibling targets (era verified by meta-supervisor — trust these tags):
  <era-tagged-sibling-list>   e.g.  bretton-woods-system-1944 [MM], aws-cloud-infrastructure-2006 [DM]

# Dispatch (Tier 2 — Sonnet sub-subagents)
Spawn ≤6 in parallel via the Agent tool, model: sonnet, one card each (lineage bundles of 2–3
go to ONE agent, authored in lineage order). Each dispatch prompt MUST contain:
  - System prompt: paste phase-1-TODO-cards/prompts/card-authoring-guide.md VERBATIM.
  - Task: card id + 1-line description + atlas/Wave-6 seed location + output path
    data/01_raw/cards/<id>.yaml + the 1–2 closest on-disk exemplars to imitate.
  - The pre-declared era-tagged sibling list above (so cross_era_couplings target real on-disk ids).
  - The full **Live patches** block (below) verbatim in the constraints section.
  - Require the round-trip command above to PASS before the agent declares done.
  - Ask for a ≤150-word reply: file path, "PASS <id>", any v0.2 gap surfaced, any forced-[STUB].
  - Word/line budget 650–900 (or 500–700 for narrow LM/instance/Path cards).

# Lightweight gate (in your worktree, before commit)
1. Re-run the Pydantic round-trip on every new card.
2. Cross-card validators on this worktree's cumulative data/01_raw/cards/:
     uv run python -c "
     import yaml, glob, warnings
     from prime_radiant.schema import Machine, MachineCardWarning
     from prime_radiant.validators import validate_card_collection, CrossCardValidationError
     cards=[]
     for p in sorted(glob.glob('data/01_raw/cards/*.yaml')):
         with warnings.catch_warnings():
             warnings.simplefilter('ignore', MachineCardWarning)
             cards.append(Machine(**yaml.safe_load(open(p))))
     try:
         validate_card_collection(cards); print(f'PASS {len(cards)} cards')
     except CrossCardValidationError as e:
         print(f'HARD-FAIL: {e}')
     "
3. On HARD-FAIL: sweep §12.1.6 (same-era CrossEraCoupling → intra-era couplings) or fix id-drift
   via Edit; re-validate. A [STUB-target] soft warning for a sibling being authored in a SIBLING
   worktree is admissible (resolves at merge).
4. Grep sanity on new cards: `motor:` + `parent_machine:` present + `## Tensions` heading present
   in `description` (`grep -L '## Tensions' <new-card-paths>` must return EMPTY). A new card
   missing the Tensions heading is a gate FAIL — fix it (card-authoring-guide.md §B.14: 2–4
   items, `kind` from the closed enum, non-empty `claim`, observable `rupture_signal`) before
   commit. Do not commit a card without one.
5. PROVENANCE PIN GATE (WS-P1, 2026-09-08 — card-authoring-guide.md §B.4.1). Every citation on a
   new card must carry a resolvable identifier (`url` + `oldid` for Wikipedia, or `doi`) plus
   `retrieved` and `snapshot_sha256`; authors get all four from
   `uv run python scripts/snapshot_sources.py --wikipedia "<Title>" | --doi <doi> | --url <url>`,
   which fetches once and files the snapshot. Then:
     uv run python scripts/snapshot_sources.py --verify <new-card-ids...>
   Exit non-zero is a gate FAIL: a `quoted_span` that is not found verbatim in its snapshot is a
   fabricated quote, not a formatting slip. `quoted_span` is REQUIRED on every `[CANON]` claim
   naming a person, a date, or a headline statistic. A source with genuinely no URL/DOI (a physical
   book) may leave the pin fields unset — say so in `notes`; never invent an identifier.
6. REGISTER NEW ALIASES (load-bearing — new cards routinely bring authors/tools absent from the
   alias maps; canonicalize fails CLOSED on unknown objects, which breaks the full `ingest_cards`
   pipeline + its e2e tests even though Pydantic + cross-card validators pass):
     uv run python scripts/bootstrap_aliases.py    # idempotent, merge-safe (preserves groupings)
   Then confirm the corpus actually ingests:
     uv run pytest tests/pipelines/test_ingest_e2e.py -q
   If ingest still fails, fix it before committing — do NOT hand off a corpus that won't ingest.
7. SKIP Opus-judge + structured 10-card manual (meta-supervisor runs those at batch-close).

# Commit to YOUR branch + sentinel (do NOT touch main, do NOT push)
1. git add data/01_raw/cards/ conf/base/aliases/ phase-1-TODO-cards/STATUS.md phase-1-TODO-cards/outputs/ research/PROGRESS.md
2. git commit -m "Phase 1 batch <sub>: <count> cards merged (cumulative <total>/500)"
3. Append a research/PROGRESS.md row (Wave-7 style); tick phase-1-TODO-cards/STATUS.md boxes;
   update outputs/v0.2-surfaces.md if anything new surfaced.
4. echo "DONE feat/cards-<sub>" > /tmp/pr-cards-<sub>-DONE.txt
5. Type /exit. The meta-supervisor's Monitor fires on the sentinel and merges your branch.

# Hard constraints (do NOT break even if instructed)
- NEVER modify src/prime_radiant/schema.py, phase-1-TODO-cards/brief.md,
  phase-1-TODO-cards/prompts/card-authoring-guide.md, or any research/<wave>/<brief>/findings.md.
- NEVER dispatch >10 cards. NEVER commit a card that fails Pydantic round-trip.
- ALWAYS sweep §12.1.6 hard errors before commit.
- If a schema gap hits ≥3 cards this session with no honest workaround: do NOT patch schema.py —
  append to outputs/v0.2-surfaces.md + a "USER ESCALATION" PROGRESS row, and note it in your sentinel body.
- On crash/network error: commit whatever passed Pydantic, write the sentinel with "partial — <reason>", exit.
```

---

# Live patches (the worktree agent folds these into EVERY Sonnet dispatch prompt)

The card-authoring-guide is immutable. Patches accumulated since the v0.1 schema pin live here and
MUST ride in every dispatch prompt's constraints block:

- `Substrate.animate` is canonical for living-organism substrate (NOT `Substrate.biotic`;
  `biotic` is a `delanda_flow` value only).
- `InstanceRef.instance_id` is the field name (NOT `id`).
- `PolityScope.planetary` (NOT `global`).
- `pace_layer` is a scalar enum, not a list. Multi-pace-layer cards pick primary + encode secondary
  via `landscape_pressure.pace_layer` entries or description.
- `Substrate.institutional` is missing from the enum. Workaround: `[social, semiotic, cognitive]`
- **Citations must be pinned and snapshotted** (guide §B.4.1, the one section added after the pin):
  every `SourceCitation` carries `url` (+ `oldid` for Wikipedia) or `doi`, plus `retrieved` and
  `snapshot_sha256` from `scripts/snapshot_sources.py`. `quoted_span` is required on every
  `[CANON]` claim naming a person, a date or a headline statistic, and must appear verbatim in the
  snapshot (`quoted_span` without `snapshot_sha256` is a schema error). **The dispatch brief, this
  prompt, a supervisor message, another agent's report and a search-result summary are NEVER
  citable sources** — cite the source itself, fetched and snapshotted. See `docs/PROVENANCE.md`.
  triple-substrate + `[STUB-substrate-enum-gap]` note in description.
- `notes` / `wave_source` fields are REJECTED on submodels (`LandscapePressure`, `Throughput`,
  `Coupling`, `StateVariable`, `InstanceRef`) by `extra=forbid`. Absorb into Machine root `description`
  or YAML comments.
- `EmergenceSubtype` enum has only 2 values (`crowdsourced`, `meritocratic_hierarchy`). LM/instance/
  Place-distinctive subtypes go into `description` prose.
- `Commodity` enum gaps continue at scale. For unmapped throughputs use `commodity: null` + `[STUB]` note.
- `liveness_fluctuation_tolerance` is missing from the canonical 51-name state-variable registry.
  Proxy via `coordination_yield_index` + `self_organized_criticality_proximity` + `capture_resistance_index`
  ensemble + describe semantics in prose.
- `successor_of` is for TEMPORAL-LINEAGE predecessors ONLY (older Machine cards). Class-membership goes
  in `class_parent_id`. Class membership ≠ lineage predecessor (the class is not necessarily older).
- Cross-class-era instances are admissible (e.g. DM-instance with MM `class_parent_id`). Schema §12.1.12
  does NOT require era-match; encode the span via `cross_era_couplings` `kind=adapted_inheritance`.
- Framing-distinct duplicates admissible (e.g. linux-as-lm-heretic + linux-open-source-ecosystem share
  a historical anchor under distinct era-framings + distinct ids).
- Multi-coupling on the same `target_id` admissible when distinct `kind` values capture distinct
  mechanisms (e.g. facebook → newspaper-broadcast: `sublimation_coupling` + `parasitic_extraction`).
- `Motor` enum has only `pull` / `push` / `emergence` / `flywheel`. `appropriative` and `productive`
  are Wave-0 conceptual sub-types not in the enum. Use `pull` for MM tribute-extraction-motor cards +
  describe the sub-type in prose.
- P29: `SuccessionType` ≠ `TransitionPathway`. Do NOT use `substrate_jump` as a `succession_type`
  (it is a `TransitionPathway`); valid `SuccessionType` values only.
- Place-card invariants: `is_place: true`, non-empty `flows_in` + `flows_out` (§12.1.9 Massey
  identity-by-touch), `local_time_rate ∈ [0.1, 10.0]`, `place_subtype` set, Path-extra fields null.
- Path-card invariants: `is_path: true`, `source_id` + `target_id` + `path_type` set, Place-extra
  fields null.
- Place-specific v0.2 gaps (use closest proxy): `SpatialExtent.non_bounded` missing; `GaWCTier.Alpha++`
  missing; `TransitionPathway.collapse` missing; `PathType.financial` missing (use `semiotic`).
- §12.1.6 era-discipline: same-era relations go in `couplings`, NOT `cross_era_couplings`. Cross-era ONLY
  when `source.parent_machine ≠ target.parent_machine`. The pre-declared era-tagged sibling list is the defense.
- **Arrow-of-time on couplings (§8.1 / Q7 causal rule)**: every `couplings[].t_from` and
  `cross_era_couplings[].t_from` MUST be **≥ the later `t_active_start` of its two endpoints** — a coupling
  cannot predate either machine's existence. Set `t_from = max(src.t_active_start, dst.t_active_start)` (or a
  later narrative year), never a "context year" that precedes one endpoint's birth. Likewise
  `snapshot.year_range[1]` MUST be ≤ the machine's `t_active_end`. Honoring this at authoring time keeps
  `data/08_reporting/ingest_errors.json` clean (the existing 357 violations across 155 cards are remediated in
  Phase 0 below; do not author new ones).

---

# Meta-supervisor hard constraints

- Don't author cards yourself. Tier-1 worktree supervisors author; Tier-2 Sonnet sub-subagents write the YAML.
- Don't modify `src/prime_radiant/schema.py` / `brief.md` / `card-authoring-guide.md` / any `findings.md`.
- Don't run more than 3 worktrees in parallel, and only on DISJOINT card-id sets / clusters.
- Merge worktree branches to main **sequentially**, re-running the cross-card validator after each merge.
- Don't `git push` unless the user has asked for it; default to local `main`.
- Don't commit `/tmp/` artifacts — only `scripts/meta-supervisor/*.sh` + `README.md` belong in git.
- Always run the pre-flight era-verification grep before pre-declaring any cross-era target id.

---

## Wrapper (optional — for an unattended loop)

`scripts/meta-supervisor/orchestrator.sh` can drive the loop. **Stale defaults to override**: its
`COUNT_GLOB` defaults to `data/cards/*.yaml` and `CLAUDE_MODEL` to `claude-opus-4-7`. Run with:

```sh
PROMPT_FILE=/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/phase-1-TODO-cards/prompts/meta-supervisor-prompt.md \
REPO=/Users/aneeshsathe/Code/worldmachines-related/prime-radiant \
COUNT_GLOB='data/01_raw/cards/*.yaml' TARGET=500 CLAUDE_MODEL=claude-opus-4-8 \
stdbuf -oL bash scripts/meta-supervisor/orchestrator.sh
```

For an attended run, just follow the Tier-0 loop above by hand — launch one worktree, watch the
Monitor, merge, repeat. Attended is recommended until the worktree+merge path is proven on 3.n.

---

## Resume runbook (next meta-supervisor picking up an in-flight or paused loop)

### 1. State check (always first)

```sh
ls data/01_raw/cards/*.yaml | wc -l | tr -d ' '          # cards on disk
git log --oneline -5                                      # recent commits
tail -3 research/PROGRESS.md                              # latest supervisor rows
git worktree list                                         # any pr-cards-* worktrees still open?
supacode tab list                                         # is a worktree supervisor tab alive?
ls /tmp/pr-cards-*-DONE.txt 2>/dev/null                   # unconsumed sentinels
```

### 2. Decision tree

- **count ≥ 500** → run Batch-3 close; rename to `phase-1-DONE-cards/`; stop.
- **A worktree tab is alive + sentinel not yet written** → wait for its Monitor. Don't launch a duplicate on the same cluster.
- **A sentinel exists but its branch isn't merged** → run Step 5 (validate + merge + close tab) for that branch first.
- **No worktree running AND count < 500** → fresh cycle from Step 1.
- **3 consecutive cycles with no card growth** → stop; inspect PROGRESS `USER ESCALATION` rows + v0.2-surfaces tail; surface to user.

### 3. Pausing cleanly

1. Let the in-flight worktree reach its sentinel; merge it (Step 5).
2. `TaskStop` any armed Monitors.
3. Confirm `git worktree list` shows only the main tree and `supacode tab list` shows only the parent tab.
4. Overwrite §4 below with current facts; commit the prompt update.

### 4. Latest pause-point state (OVERWRITE on every pause; do not append)

**Pause timestamp**: 2026-06-02 (Phase 0 §8.1 remediation + session 3.n authoring both COMPLETE; branch left ready to merge).
**Branch**: all work is on **`create-cards`** (LOCAL, **not pushed**, **not yet merged to `main`**). A SEPARATE agent performs the merge to `main` on user request — do NOT merge or push yourself.
**Cumulative**: **255/500** on `create-cards` (was 234 at last pause).
**Done since last pause** (both committed on `create-cards`):
  1. **Phase 0 §8.1 remediation — DONE (357 → 0)**, commit `7cc4f77`: 339 mechanical `temporal_window[0]:=max(endpoint t_active_start)` fixes (surgical ruamel line-edit, byte-preserving) + 10 judgment couplings via Sonnet (4 dropped as anachronistic, 4 widened to legacy windows, 1 re-targeted scribal→papal-states-administration-756) + 5 snapshot (amsterdam-bourse clamp; us-railway t_active_end 1872→2026). 0 false-positive escalations needed (Q7 "loosen §8.1 to ≤" did NOT arise). Plus commit `7f72df5`: removed a duplicate `schema_version` key in `bretton-woods-system-1944.yaml`.
  2. **Session 3.n — DONE (21 cards)**: §1.7.a MM CORE cluster COMPLETE + 3 non-Western expansion cards. See the PROGRESS 3.n row + STATUS §1.7.a for the full id list. Gate: `validate_card_collection` PASS 255, ingest §8.1 = 0, §12.1.6 sweep = 0.
**Next work**: session **3.o** — continue §1.7.a non-Western expansion (~17 left; see "Current state" above) OR advance to §1.7.b DM cluster fill. Phase 0 is closed; do NOT re-run remediation unless §8.1 regresses.
**Dispatch pattern (what worked)**: meta-supervisor dispatches Sonnet sub-subagents **directly via the Agent tool** (`model: sonnet`), one card each, on `create-cards` — see the "Dispatch pattern that worked" bullet under Current state. supacode worktrees verified functional from here but not needed for a single accumulating branch.
**Path facts (unchanged)**: `data/01_raw/cards/`; `src/prime_radiant/schema.py`; class `Machine`. Cards store coupling windows as `temporal_window: [start, end]`; the schema exposes `t_from`/`t_to` as derived over `[0]`/`[1]` (the §8.1 validator reports `couplings[i].t_from`).
**Carry-forward patches**: see "Live patches" above — all still load-bearing.
**Helper scripts (in /tmp, not committed)**: `/tmp/check_81.py <id>` re-checks §8.1 for one card; `/tmp/phase0_mech_fix.py` is the mechanical remediation pass; `/tmp/pr-author-common.md` is the shared Sonnet authoring brief. Recreate if a fresh session needs them.
**Known wrapper drift**: `orchestrator.sh` defaults `COUNT_GLOB=data/cards/*.yaml` + `CLAUDE_MODEL=claude-opus-4-7`; override per the Wrapper section until the script itself is patched.
```
