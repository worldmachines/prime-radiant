#!/bin/bash
# orchestrator.sh — meta-supervisor loop for bulk-gen phases (Phase 1 cards, future
# Phase 2 cards, etc.). Launches sequential supacode tabs, each running ONE Opus
# supervisor session via launch-session.sh. Polls git HEAD for that session's commit,
# then launches the next. Stops at TARGET count, MAX_ITER iterations, or 3 consecutive
# timeouts.
#
# Sequential by design: cross-card validators in each session need to see prior
# session's commits on disk. Do not parallelise.
#
# Env-var config (set before invocation):
#   PROMPT_FILE      path to supervisor brief .md (passed through to launch-session.sh).
#   REPO             repo root (passed through to launch-session.sh).
#   COUNT_GLOB       glob whose match-count is the "progress" metric (default: data/cards/*.yaml).
#   TARGET           integer target. Loop stops when COUNT_GLOB matches reach this. Default 360.
#   MAX_ITER         hard cap on iterations (default 80).
#   SESSION_TIMEOUT  seconds per session before forced close (default 4500 = 75min).
#   POLL_INTERVAL    seconds between git HEAD polls (default 60).
#   INTER_SESSION_PAUSE seconds between sessions (default 20).
#   STATE_DIR        ephemeral state dir (default /tmp/meta-supervisor). Holds current-tab.txt
#                    and orchestrator.log. Caller should rm this between runs.
#
# Pre-launched tab adoption: if $STATE_DIR/current-tab.txt exists with a TAB_ID= line,
# orchestrator treats that tab as iter 1 instead of launching a duplicate. Use this to
# adopt a smoke-test tab into the loop.
#
# Each significant event is one stdout line — designed for Claude Code's Monitor tool.
#
# Example invocation:
#   PROMPT_FILE=/abs/path/phase-1-TODO-cards/prompts/meta-supervisor-prompt.md \
#   REPO=/abs/path/to/repo \
#   TARGET=360 \
#   bash scripts/meta-supervisor/orchestrator.sh

set -uo pipefail

: "${PROMPT_FILE:?must set PROMPT_FILE env var}"
: "${REPO:?must set REPO env var}"
COUNT_GLOB="${COUNT_GLOB:-data/cards/*.yaml}"
TARGET="${TARGET:-360}"
MAX_ITER="${MAX_ITER:-80}"
SESSION_TIMEOUT="${SESSION_TIMEOUT:-4500}"
POLL_INTERVAL="${POLL_INTERVAL:-60}"
INTER_SESSION_PAUSE="${INTER_SESSION_PAUSE:-20}"
STATE_DIR="${STATE_DIR:-/tmp/meta-supervisor}"

mkdir -p "$STATE_DIR"
LAUNCHER="$(cd "$(dirname "$0")" && pwd)/launch-session.sh"

cd "$REPO"

ts() { date -u +%Y-%m-%dT%H:%M:%SZ; }
count_matches() {
  # shellcheck disable=SC2086
  ls $COUNT_GLOB 2>/dev/null | wc -l | tr -d ' '
}

initial_count=$(count_matches)
initial_sha=$(git rev-parse HEAD)
echo "[$(ts)] START — initial $initial_count/$TARGET, HEAD=$initial_sha"

PRELAUNCH_TAB=""
if [ -f "$STATE_DIR/current-tab.txt" ]; then
  PRELAUNCH_TAB=$(grep '^TAB_ID=' "$STATE_DIR/current-tab.txt" | cut -d= -f2)
  if [ -n "$PRELAUNCH_TAB" ]; then
    echo "[$(ts)] ADOPT pre-launched tab=$PRELAUNCH_TAB as iter 1"
  fi
fi

timeouts=0
for i in $(seq 1 "$MAX_ITER"); do
  count=$(count_matches)
  sha_before=$(git rev-parse HEAD)

  if [ "$count" -ge "$TARGET" ]; then
    echo "[$(ts)] TARGET REACHED at iter $i ($count/$TARGET). exiting."
    break
  fi

  echo "[$(ts)] iter $i/$MAX_ITER START — $count/$TARGET on disk"

  if [ "$i" = "1" ] && [ -n "$PRELAUNCH_TAB" ]; then
    tab_id="$PRELAUNCH_TAB"
    echo "[$(ts)] iter $i tab=$tab_id adopted (pre-launched)"
    PRELAUNCH_TAB=""
  else
    tab_id=$(PROMPT_FILE="$PROMPT_FILE" REPO="$REPO" supacode tab new -i "PROMPT_FILE='$PROMPT_FILE' REPO='$REPO' '$LAUNCHER'" 2>&1)
    if [ -z "$tab_id" ]; then
      echo "[$(ts)] iter $i FAIL — supacode tab new returned empty. exiting."
      break
    fi
    echo "[$(ts)] iter $i tab=$tab_id launched"
  fi

  start=$(date +%s)
  outcome=""
  while true; do
    sha_now=$(git rev-parse HEAD)
    if [ "$sha_now" != "$sha_before" ]; then
      new_count=$(count_matches)
      delta=$((new_count - count))
      echo "[$(ts)] iter $i COMMIT — sha=$sha_now count $count->$new_count (+$delta)"
      outcome="commit"
      break
    fi
    elapsed=$(($(date +%s) - start))
    if [ "$elapsed" -ge "$SESSION_TIMEOUT" ]; then
      echo "[$(ts)] iter $i TIMEOUT at ${elapsed}s, no commit. closing tab $tab_id"
      outcome="timeout"
      break
    fi
    sleep "$POLL_INTERVAL"
  done

  supacode tab close -t "$tab_id" >/dev/null 2>&1

  if [ "$outcome" = "timeout" ]; then
    timeouts=$((timeouts + 1))
    echo "[$(ts)] iter $i timeout-count=$timeouts"
    if [ "$timeouts" -ge 3 ]; then
      echo "[$(ts)] ABORT — 3 consecutive timeouts. check $STATE_DIR/orchestrator.log + PROGRESS.md USER ESCALATION rows."
      break
    fi
  else
    timeouts=0
  fi

  sleep "$INTER_SESSION_PAUSE"
done

final=$(count_matches)
echo "[$(ts)] LOOP DONE — final $final/$TARGET"
