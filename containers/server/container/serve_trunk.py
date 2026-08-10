"""Container entrypoint for the Prime Radiant trunk API.

Runs :mod:`prime_radiant.trunk.server` inside the Cloudflare Container. The
package, the corpus DuckDB and the corpus digest are all staged into the image
by ``scripts/deploy_container.sh``; this file only sets the container-shaped
defaults the module's argparse would otherwise take from the CLI.

Layout inside the image (see ../Dockerfile)::

    /app/prime_radiant/          the Python package (PYTHONPATH=/app)
    /app/corpus/                 project root — conf/ + data/08_reporting/
    /app/corpus/data/08_reporting/prime_radiant.duckdb
    /app/corpus/data/08_reporting/corpus_digest.jsonl

Logs: the server writes one JSON object per line to **stderr** (see
``prime_radiant.trunk.server.log_event``). Container stdout/stderr is what
``npx wrangler tail prime-radiant-server`` streams and what Workers Logs
retains, so this is the deepest hop you can grep by ``request_id``. Runbook:
``docs/SERVING_LOGS.md``.

ENV:
  TRUNK_HOST   (default 0.0.0.0)
  TRUNK_PORT   (default 8000 — the port the Worker's Container binding expects)
  TRUNK_ROOT   (default /app/corpus)
  TRUNK_LOG_LEVEL (default INFO)
  CLOUDFLARE_ACCOUNT_ID, CF_AI_TOKEN — passed through by the Worker; the
  reasoning adapter needs them to reach Workers AI.
"""

from __future__ import annotations

import logging
import os
import sys

# The package is staged at /app/prime_radiant, so /app must be importable.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from prime_radiant.trunk.server import configure_logging, create_server  # noqa: E402


def main() -> int:
    host = os.environ.get("TRUNK_HOST", "0.0.0.0")
    port = int(os.environ.get("TRUNK_PORT", "8000"))
    root = os.environ.get("TRUNK_ROOT", "/app/corpus")

    # Structured request logs on stderr. Without this the module logger has no
    # handler and every request line is dropped — which is exactly the hole
    # that made the first 524 unexplainable.
    level = getattr(logging, os.environ.get("TRUNK_LOG_LEVEL", "INFO").upper(), logging.INFO)
    configure_logging(level)

    # Fail loudly at boot rather than on the first question.
    missing = [
        name
        for name in ("CLOUDFLARE_ACCOUNT_ID", "CF_AI_TOKEN")
        if not os.environ.get(name)
    ]
    if missing:
        print(
            f"[trunk] WARNING: {', '.join(missing)} not set — /api/health will "
            "answer but /api/ask will fail at the adapter. Set them as Worker "
            "secrets (see containers/server/src/index.ts).",
            file=sys.stderr,
            flush=True,
        )

    httpd = create_server(host, port, root=root)
    print(f"[trunk] container listening on {host}:{port} (root={root})", flush=True)
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
