#!/usr/bin/env bash
# Deploy the Prime Radiant trunk API Container Worker to Cloudflare.
#
# The image serves POST /api/ask + GET /api/health from
# src/prime_radiant/trunk/server.py (plan §18.1). It replaces the retired POC
# retrieval server; containers/server/container/serve_app.py stays in the repo
# as that server's record but is no longer the image's entrypoint.
#
# Steps:
#   1. Verify the corpus DuckDB exists.
#   2. Stage the prime_radiant package into containers/server/container/.
#   3. Stage conf/ + the corpus DuckDB + the corpus digest into
#      containers/server/container/corpus/.
#   4. Generate corpus_digest.jsonl from the DuckDB if it isn't already built
#      (offline + deterministic — no embeddings run needed).
#   5. Remind about the two Workers AI secrets.
#   6. cd containers/server, install node deps if needed, run `wrangler deploy`.
#
# Idempotent. Requires wrangler authenticated to the target CF account.
#
# Env:
#   SKIP_DEPLOY=1   stage everything, print the wrangler command, don't run it.

set -euo pipefail

cd "$(dirname "$0")/.."
ROOT=$(pwd)

PKG_SRC="$ROOT/src/prime_radiant"
CONTAINER_DIR="$ROOT/containers/server/container"
PKG_DST="$CONTAINER_DIR/prime_radiant"
CORPUS_DST="$CONTAINER_DIR/corpus"

DB_SRC="$ROOT/data/08_reporting/prime_radiant.duckdb"
DB_DST="$CORPUS_DST/data/08_reporting/prime_radiant.duckdb"
DIGEST_SRC="$ROOT/data/08_reporting/corpus_digest.jsonl"
DIGEST_DST="$CORPUS_DST/data/08_reporting/corpus_digest.jsonl"

# --- 1. the corpus must exist
if [[ ! -f "$DB_SRC" ]]; then
  echo "ERROR: $DB_SRC missing." >&2
  echo "       Build it with: uv run kedro run --pipeline=ingest_cards" >&2
  echo "       (then, optionally, --pipeline=ledger)" >&2
  exit 1
fi

# --- 2. stage the package (source only — no caches, no bytecode)
echo "[deploy] staging prime_radiant package → container/prime_radiant"
rm -rf "$PKG_DST"
mkdir -p "$PKG_DST"
( cd "$PKG_SRC" && find . -name '*.py' -print0 | while IFS= read -r -d '' f; do
    mkdir -p "$PKG_DST/$(dirname "$f")"
    cp "$f" "$PKG_DST/$f"
  done )
find "$PKG_DST" -name '__pycache__' -type d -prune -exec rm -rf {} + 2>/dev/null || true
echo "[deploy]   $(find "$PKG_DST" -name '*.py' | wc -l | tr -d ' ') modules staged"

# --- 3. stage conf/ and the corpus
echo "[deploy] staging conf/ + corpus → container/corpus"
rm -rf "$CORPUS_DST"
mkdir -p "$CORPUS_DST/data/08_reporting"
cp -R "$ROOT/conf" "$CORPUS_DST/conf"
rm -rf "$CORPUS_DST/conf/local"   # never ship local overrides / credentials
echo "[deploy]   duckdb $(du -h "$DB_SRC" | cut -f1)"
cp "$DB_SRC" "$DB_DST"

# --- 4. the corpus digest (built off the cards table; offline, deterministic)
if [[ -f "$DIGEST_SRC" ]]; then
  echo "[deploy] using existing corpus_digest.jsonl"
  cp "$DIGEST_SRC" "$DIGEST_DST"
else
  echo "[deploy] building corpus_digest.jsonl from the DuckDB…"
  uv run python - "$DB_SRC" "$DIGEST_DST" <<'PY'
import sys
import duckdb
from prime_radiant.trunk.context import _card_rows
from prime_radiant.trunk.digest import build_corpus_digest, corpus_manifest_hash, render_jsonl

db_path, out_path = sys.argv[1], sys.argv[2]
conn = duckdb.connect(db_path, read_only=True)
try:
    digests = build_corpus_digest(_card_rows(conn))
finally:
    conn.close()
with open(out_path, "w", encoding="utf-8") as fh:
    fh.write(render_jsonl(digests))
print(f"[deploy]   {len(digests)} card digests, manifest "
      f"sha256:{corpus_manifest_hash(digests)[:16]}…")
PY
fi

# --- 5. secrets reminder (the container calls Workers AI for Gemma)
echo "[deploy] the image needs two Worker secrets to answer /api/ask:"
echo "           npx wrangler secret put CLOUDFLARE_ACCOUNT_ID"
echo "           npx wrangler secret put CF_AI_TOKEN"
echo "         (/api/health works without them; /api/ask does not)"

# --- 6. wrangler deploy
cd "$ROOT/containers/server"
if [[ ! -d node_modules ]]; then
  echo "[deploy] installing node deps (first time only)…"
  npm install --no-fund --no-audit
fi

if [[ "${SKIP_DEPLOY:-0}" == "1" ]]; then
  echo "[deploy] SKIP_DEPLOY=1 — staged only. To ship:"
  echo "           cd containers/server && npx wrangler deploy"
  exit 0
fi

echo "[deploy] running wrangler deploy…"
npx wrangler deploy

echo
echo "[deploy] done. Health check:"
echo "  curl https://api.primeradiant.worldmachines.org/api/health"
echo "  curl -X POST https://api.primeradiant.worldmachines.org/api/ask \\"
echo "       -H 'Content-Type: application/json' \\"
echo "       -d '{\"question\":\"What is the Amsterdam Bourse?\"}'"
