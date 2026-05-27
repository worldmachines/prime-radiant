-- D1 schema for the Prime Radiant query log.
--
-- Setup (run once on your CF account):
--   npx wrangler d1 create prime-radiant-queries
--   npx wrangler d1 execute prime-radiant-queries --file=site/functions/_d1/queries_schema.sql --remote
--
-- Then bind it to the Pages project named `prime-radiant`:
--   In CF Dashboard → Workers & Pages → prime-radiant → Settings → Bindings,
--   add a D1 database binding with variable name `QUERY_LOG_DB` pointing at
--   the `prime-radiant-queries` database. After binding, functions/api/agent.js
--   begins inserting rows automatically (no redeploy needed beyond the
--   bindings change).
--
-- One row per /api/agent request (success or error). Sub-queries are stored
-- as a JSON array string; the model's full response text is NOT stored
-- (PII concerns + size); only the user's prompt + counts.

CREATE TABLE IF NOT EXISTS queries (
  id              INTEGER PRIMARY KEY AUTOINCREMENT,
  ts              TEXT NOT NULL,
  query           TEXT NOT NULL,
  mode            TEXT NOT NULL,
  k               INTEGER NOT NULL,
  turn            INTEGER,              -- which user-turn in the conversation
  iters           INTEGER NOT NULL,
  sub_queries     TEXT NOT NULL,        -- JSON array of strings
  total_cards     INTEGER NOT NULL,
  response_chars  INTEGER NOT NULL,
  total_ms        INTEGER,
  embed_tokens    INTEGER,
  prompt_tokens   INTEGER,
  completion_tokens INTEGER,
  cost_usd        REAL,
  country         TEXT,                 -- CF-IPCountry header value
  ua_hash         TEXT,                 -- short hash of UA, not the raw UA
  error           TEXT                  -- null on success
);

CREATE INDEX IF NOT EXISTS queries_ts ON queries(ts);
CREATE INDEX IF NOT EXISTS queries_mode ON queries(mode);
CREATE INDEX IF NOT EXISTS queries_error ON queries(error) WHERE error IS NOT NULL;
