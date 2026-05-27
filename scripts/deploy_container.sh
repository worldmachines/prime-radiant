#!/usr/bin/env bash
# Deploy the Prime Radiant retrieval Container Worker to Cloudflare.
#
# Steps:
#   1. Verify the .duckdb file exists.
#   2. Verify the inline RETRIEVAL_SQL inside container/serve_app.py matches
#      site/inquiry/retrieval.sql (warn on drift).
#   3. Copy data/poc/prime_radiant_poc.duckdb → containers/server/container/.
#   4. cd containers/server, install node deps if needed, run `wrangler deploy`.
#
# Idempotent. Requires wrangler authenticated to the target CF account.

set -euo pipefail

cd "$(dirname "$0")/.."
ROOT=$(pwd)

DB_SRC="$ROOT/data/poc/prime_radiant_poc.duckdb"
DB_DST="$ROOT/containers/server/container/prime_radiant_poc.duckdb"
SQL_CANONICAL="$ROOT/site/inquiry/retrieval.sql"
SERVE_APP="$ROOT/containers/server/container/serve_app.py"

# --- 1. .duckdb must exist
if [[ ! -f "$DB_SRC" ]]; then
  echo "ERROR: $DB_SRC missing." >&2
  echo "       Run scripts/build_poc_data.py + extract_triples.py + build_duckdb.py first." >&2
  exit 1
fi

# --- 2. SQL drift check (best-effort: compare key fragments)
echo "[deploy] sanity-checking retrieval SQL drift…"
canonical_normalized=$(grep -v '^--' "$SQL_CANONICAL" | grep -v '^$' | tr -d '[:space:]' | tr -d '{S}')
inline_normalized=$(awk '/^RETRIEVAL_SQL = """/,/^"""/' "$SERVE_APP" | grep -v '^--' | grep -v '^$' | grep -v '^RETRIEVAL_SQL' | grep -v '^"""' | tr -d '[:space:]')
if [[ "$canonical_normalized" != "$inline_normalized" ]]; then
  echo "[deploy] WARNING: containers/server/container/serve_app.py's inline RETRIEVAL_SQL"
  echo "         differs from site/inquiry/retrieval.sql. Update the container copy by hand."
  echo "         (continuing — this is a warning, not a fatal error)"
fi

# --- 3. Stage the database
echo "[deploy] copying $DB_SRC → $DB_DST  ($(du -h "$DB_SRC" | cut -f1))"
mkdir -p "$(dirname "$DB_DST")"
cp "$DB_SRC" "$DB_DST"

# --- 4. Wrangler deploy
cd "$ROOT/containers/server"
if [[ ! -d node_modules ]]; then
  echo "[deploy] installing node deps (first time only)…"
  npm install --no-fund --no-audit
fi

echo "[deploy] running wrangler deploy…"
npx wrangler deploy

echo
echo "[deploy] done. Health check:"
echo "  curl https://api.primeradiant.aneeshsathe.com/api/health"
