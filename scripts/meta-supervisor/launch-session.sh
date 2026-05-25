#!/bin/bash
# launch-session.sh — runs ONE supervisor session in the current terminal.
# Designed to be invoked inside a supacode tab by orchestrator.sh.
#
# Required env vars:
#   PROMPT_FILE  absolute path to the supervisor prompt .md (e.g. phase-1-TODO-cards/prompts/meta-supervisor-prompt.md).
#                The .md MUST contain the verbatim supervisor brief inside a triple-backtick code block.
#   REPO         absolute path to the repo root (claude's cwd).
#
# Optional env vars:
#   CLAUDE_MODEL  defaults to claude-opus-4-7.
#
# We pass a SHORT bootstrap prompt as claude's positional arg pointing at PROMPT_FILE
# rather than the full prompt — observed: claude exits silently when a large (~7KB+)
# prompt is passed as a positional arg in this environment.
set -u
: "${PROMPT_FILE:?must set PROMPT_FILE env var}"
: "${REPO:?must set REPO env var}"
MODEL="${CLAUDE_MODEL:-claude-opus-4-7}"

if [ ! -f "$PROMPT_FILE" ]; then
  echo "launch-session.sh: PROMPT_FILE not found: $PROMPT_FILE" >&2
  exit 1
fi
if [ ! -d "$REPO" ]; then
  echo "launch-session.sh: REPO not a directory: $REPO" >&2
  exit 1
fi

cd "$REPO"
exec claude \
  --dangerously-skip-permissions \
  --model "$MODEL" \
  "Read $PROMPT_FILE and execute the supervisor brief verbatim. The brief is the body of the first triple-backtick code block inside that file. Do not summarise it back — execute it as your operating instructions for this session."
