#!/usr/bin/env bash
# PostToolUse hook: check the one file that was just edited, and hand any
# findings straight back to the agent.
#
# Why this exists: an extension only reaches the session attached to the editor.
# The card-authoring agents run as separate `claude` processes in supacode
# worktrees with no editor at all, so for them a hook is the ONLY way a linter or
# the card gate can close the loop inside the edit instead of at commit time.
#
# Contract: reads the PostToolUse JSON payload on stdin, always exits 0, and
# when there is something to say prints a JSON object whose
# hookSpecificOutput.additionalContext is injected into the model's context.
# Exiting 0 is deliberate — a blocking hook on every edit invites loops.
#
# Dispatch is by path:
#   *.py                        -> ruff check --fix, report what it could not fix
#   data/01_raw/cards/*.yaml    -> scripts/precommit_check_cards.py on that card
# Anything else is ignored.

set -uo pipefail

payload=$(cat)
file=$(printf '%s' "$payload" | jq -r '.tool_input.file_path // .tool_response.filePath // empty' 2>/dev/null)
[ -n "$file" ] || exit 0
[ -f "$file" ] || exit 0

# Resolve the repo this file belongs to, so the hook works identically in the
# main checkout and in any agent worktree.
root=$(git -C "$(dirname "$file")" rev-parse --show-toplevel 2>/dev/null) || exit 0
cd "$root" 2>/dev/null || exit 0
rel=${file#"$root"/}

emit() {
  # $1 = message. jq builds the JSON so quoting in the message cannot break it.
  jq -cn --arg msg "$1" \
    '{hookSpecificOutput:{hookEventName:"PostToolUse", additionalContext:$msg}}'
  exit 0
}

case "$rel" in
  *.py)
    # --fix silently repairs the mechanical things; we only report the rest.
    out=$(uv run --no-sync ruff check --fix --quiet "$rel" 2>&1) || true
    [ -z "$out" ] && exit 0
    emit "ruff findings in ${rel} (auto-fixable ones are already applied):
${out}"
    ;;
  data/01_raw/cards/*.yaml|data/01_raw/cards/*.yml)
    out=$(uv run --no-sync python scripts/precommit_check_cards.py "$rel" 2>&1) || true
    # The gate is chatty on success; only speak up when it actually complains.
    if printf '%s' "$out" | grep -qiE '(^|[^a-z])(fail|error|invalid|traceback)'; then
      emit "card gate complained about ${rel}:
${out}"
    fi
    exit 0
    ;;
  *)
    exit 0
    ;;
esac
