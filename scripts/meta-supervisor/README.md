# scripts/meta-supervisor

Reusable bulk-generation loop: launches sequential Opus supervisor sessions in
supacode tabs, each authoring ≤10 cards and committing, until a target count is
reached. Used initially for Phase 1 Machine Card bulk-gen; designed to be reused
across Phase 2 / Phase 3 / future bulk-gen passes.

See the prompt spec at `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`
for the full design rationale (why per-session relaunch saves Opus tokens, why
sequential not parallel, etc.).

## Pieces

- **`launch-session.sh`** — runs ONE Opus supervisor session in the current
  terminal. Reads `PROMPT_FILE` + `REPO` from env. Bootstraps claude with a
  short positional-arg prompt that just tells it to read `PROMPT_FILE` and
  execute the brief inside — large prompts (~7KB+) as positional args caused
  claude to exit silently in this environment, hence the indirection.
- **`orchestrator.sh`** — the loop. Polls git HEAD between sessions. Stops on
  target reached, max iterations, or 3 consecutive timeouts.

## Invocation (Phase 1 example)

```sh
PROMPT_FILE=/Users/aneeshsathe/Code/prime-radiant/phase-1-TODO-cards/prompts/meta-supervisor-prompt.md \
REPO=/Users/aneeshsathe/Code/prime-radiant \
TARGET=500 \
bash scripts/meta-supervisor/orchestrator.sh
```

(Target revised 2026-05-27 from 360 → 500 per user direction; MVP_PLAN.md §1.6 range 200-500. The orchestrator default `TARGET=360` is preserved for backwards-compatibility; for the current Phase 1 run pass `TARGET=500` explicitly.)

Defaults: `COUNT_GLOB=data/cards/*.yaml`, `TARGET=360` (override to `500` for current run), `MAX_ITER=80`,
`SESSION_TIMEOUT=4500`, `POLL_INTERVAL=60`, `INTER_SESSION_PAUSE=20`,
`STATE_DIR=/tmp/meta-supervisor`, `CLAUDE_MODEL=claude-opus-4-7`.

Stream events live by piping through `tee` into a log; Claude Code's Monitor
tool works well for watching commit notifications.

## Pre-launched tab adoption

If a supervisor tab has already been opened manually (e.g. for a smoke test),
write a `current-tab.txt` file in `STATE_DIR` before starting the orchestrator:

```sh
mkdir -p /tmp/meta-supervisor
cat > /tmp/meta-supervisor/current-tab.txt <<EOF
TAB_ID=<the-supacode-tab-uuid>
SHA_BEFORE=$(git rev-parse HEAD)
COUNT_BEFORE=$(ls data/cards/*.yaml | wc -l | tr -d ' ')
EOF
```

The orchestrator's iter 1 will adopt that tab instead of launching a duplicate.

## Prompt-file contract

`PROMPT_FILE` must be a markdown file whose first triple-backtick code block
contains the full verbatim brief for the supervisor session. The launcher tells
claude: "Read $PROMPT_FILE and execute the supervisor brief verbatim. The brief
is the body of the first triple-backtick code block." Keep prose/wrapper notes
outside that code block.
