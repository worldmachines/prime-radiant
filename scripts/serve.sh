#!/usr/bin/env bash
# Stage 1 PoC server: static (site/) + POST /api/retrieve on one port.
#
# Replaces serve_quack.sh after we discovered that Quack's ATTACH protocol
# doesn't push down FTS/VSS functions (see retrieval.sql header). One Python
# process, no duckdb-wasm needed in the browser. Defaults to port 8000.

set -euo pipefail

cd "$(dirname "$0")/.."
exec uv run python scripts/_serve_app.py "$@"
