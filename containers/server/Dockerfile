# Prime Radiant trunk API — runs inside a Cloudflare Container, bound to the
# prime-radiant-server Worker via Durable Object.
#
# Serves POST /api/ask + GET /api/health (src/prime_radiant/trunk/server.py).
# Replaces the retired POC retrieval server; container/serve_app.py is kept in
# the repo as the POC's record but is no longer the image's entrypoint.
#
# Build context: containers/server/ (set by wrangler).
# Everything under container/ except this file's own sources is STAGED by
# scripts/deploy_container.sh immediately before `wrangler deploy`:
#
#   container/prime_radiant/    ← src/prime_radiant   (the package)
#   container/corpus/conf/      ← conf/               (parameters.yml)
#   container/corpus/data/08_reporting/prime_radiant.duckdb
#   container/corpus/data/08_reporting/corpus_digest.jsonl
#
# None of those are committed — they are derived artifacts (see .gitignore).

FROM python:3.13-slim

WORKDIR /app

# Runtime deps only — the trunk server imports duckdb, pydantic, pyyaml,
# requests, tenacity and python-dotenv, and nothing else. (Verified by
# importing prime_radiant.trunk.server and diffing sys.modules: no kedro, no
# numpy, no networkx.) duckdb is pinned EXACTLY and must match the 2.0.x
# series in pyproject.toml (duckdb>=2.0.1,<2.1), which is what builds the
# .duckdb file: 2.0 reads 1.5-written files, but once a 2.0 writer touches
# the file a 1.x reader cannot open it, so this pin and the build move
# together. The HNSW/VSS on-disk format is tied to the extension version too.
RUN pip install --no-cache-dir \
      'duckdb==2.0.1' \
      'pydantic>=2.13,<3' \
      'PyYAML>=6' \
      'requests>=2.32' \
      'tenacity>=9' \
      'python-dotenv>=1'

# Pre-fetch the vss extension so a cold start needs no download. The trunk
# server LOADs it for retrieve_similar and degrades gracefully without it.
RUN python -c "import duckdb; c=duckdb.connect(':memory:'); c.execute('INSTALL vss')"

# The package, then the corpus. Ordered so a corpus refresh does not rebuild
# the (larger, slower) dependency layers.
COPY container/prime_radiant /app/prime_radiant
COPY container/serve_trunk.py /app/serve_trunk.py
COPY container/corpus /app/corpus

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    TRUNK_HOST=0.0.0.0 \
    TRUNK_PORT=8000 \
    TRUNK_ROOT=/app/corpus \
    PRIME_RADIANT_ROOT=/app/corpus

EXPOSE 8000

CMD ["python", "/app/serve_trunk.py"]
