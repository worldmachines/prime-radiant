# Prime Radiant retrieval server — runs inside a Cloudflare Container,
# bound to the prime-radiant-server Worker via Durable Object.
#
# Build context: containers/server/ (set by wrangler).
# The .duckdb file is staged into container/ by scripts/deploy_container.sh
# before `wrangler deploy` builds this image.

FROM python:3.13-slim

WORKDIR /app

# Minimum runtime: duckdb + the vss/fts extensions it auto-fetches on LOAD.
# We pin duckdb to 1.5.3 to match what built the .duckdb file (HNSW format
# is tied to extension version).
RUN pip install --no-cache-dir 'duckdb==1.5.3'

# Copy server code + pre-built database.
COPY container/serve_app.py /app/serve_app.py
COPY container/prime_radiant_poc.duckdb /app/prime_radiant_poc.duckdb

# Pre-fetch the vss + fts extensions into the image so cold-start doesn't
# need internet. (Container default `enableInternet=true` would also let
# them download on first LOAD, but baking them in is cheaper.)
RUN python -c "import duckdb; c=duckdb.connect(':memory:'); c.execute('INSTALL vss'); c.execute('INSTALL fts')"

EXPOSE 8000

ENV PYTHONUNBUFFERED=1

CMD ["python", "/app/serve_app.py"]
