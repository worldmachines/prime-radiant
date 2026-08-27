# Serving logs and the 524 — a runbook

*Written 2026-08-10, after a reader saw "The trunk did not answer. 524" and
nothing about it was written down anywhere.*

A question travels four hops. This is where each one's logs live, how to read
them, and how one string ties them together.

```
browser (site/inquiry/app.js)
   │  POST /api/ask   x-pr-request-id: <uuid>
   ▼
Pages Function (site/functions/api/ask.js)        ephemeral logs — tail only
   │  POST https://prime-radiant-server.aneeshsathe.workers.dev/api/ask
   │                  x-pr-request-id: <uuid>
   ▼
Worker prime-radiant-server (containers/server/src/index.ts)   Workers Logs, 7d
   │  container.fetch(…)          x-pr-request-id: <uuid>
   ▼
Container: trunk API (src/prime_radiant/trunk/server.py)   stderr → wrangler tail
```

## The correlation id

`x-pr-request-id`. The inquiry page mints one per question with
`crypto.randomUUID()`; the retry sends the same id with `-r2` appended, so a
plain substring grep for the id a reader quotes finds **both** attempts and
their timestamps tell them apart. Every hop forwards it, logs it, and echoes it
on the response — and every error body carries it as `error.request_id`.

When a question fails, the page says:

> The trunk did not answer, twice.
> `504 …`
> Quote this id: `9f1c…-r2` — it is on every log line for this question.

That id is the whole debugging protocol. Ask for it first.

If a caller sends no id, each hop mints its own (`wk-…` in the Worker, `pr-…`
in the container) so a line is never unattributable — but the thread is broken,
which is why the browser mints it.

## Where the logs are

| Hop | Retained? | How to read it |
| --- | --- | --- |
| Pages Function `/api/ask`, `/api/health` | **No.** Real-time only. | `npx wrangler pages deployment tail --project-name prime-radiant` |
| Worker `prime-radiant-server` | **Yes** — Workers Logs, 7 days on Paid (3 on Free) | dashboard, or `npx wrangler tail prime-radiant-server` |
| Container (trunk `server.py`) | No store of its own; its stderr surfaces in the Worker's tail stream | same `wrangler tail` |

Everything is **one JSON object per line**, so `grep` and `jq` both work:

```jsonc
{"ts":"2026-08-10T21:41:30.223Z","svc":"worker","event":"worker.start",
 "request_id":"live-workersdev-story2100","method":"POST","path":"/api/ask",
 "cf_colo":"LAX","head":"story","pivot_year":2100,"question_chars":106}
{"ts":"2026-08-10T21:44:42.699Z","svc":"worker","event":"worker.end",
 "request_id":"live-workersdev-story2100","method":"POST","path":"/api/ask",
 "status":200,"duration_ms":192476,"container_boot_ms":159,
 "head":"story","pivot_year":2100,"question_chars":106}
```

`svc` says which hop wrote the line: `pages-fn`, `worker`, `trunk`.

**Two lines per request, always** — `*.start` before the work and `*.end`
after. The start line is the one that survives when a long run is killed
upstream: a request that has a `worker.start` and no `worker.end` is a request
that died in flight, and the start line still says what was asked.

Fields: `request_id`, `method`, `path`, `status`, `duration_ms`, `head`,
`register`, `pivot_year`, `panel`, `question_chars`, plus `container_boot_ms`
(Worker), `turns` / `stop_reason` / `cited` (container), and on failure
`error_class` + `error_message` (+ `error_stack` where there is one). The
question's *text* is never logged — only its length.

## Tail commands

```sh
# the Worker + everything the container writes to stderr
cd containers/server
npx wrangler tail prime-radiant-server --format json

# … filtered to one question
npx wrangler tail prime-radiant-server --format json --search "<request-id>"

# … errors only
npx wrangler tail prime-radiant-server --status error

# the Pages Functions (latest production deployment)
npx wrangler pages deployment tail --project-name prime-radiant --format json
```

`--format json` emits concatenated JSON objects rather than one per line, so
pipe through `jq -c '.logs[]?.message[]?'` (or the `raw_decode` loop in the
Python snippet below) to get back to the structured lines:

```sh
npx wrangler tail prime-radiant-server --format json \
  | jq -rc '.logs[]?.message[]? | select(type=="string")' \
  | grep '<request-id>'
```

Dashboard equivalents:

- **Worker, persisted**: Workers & Pages → `prime-radiant-server` →
  Observability → Logs. Query by `request_id`. This is the only hop you can
  read *after the fact*.
- **Pages, live**: Workers & Pages → `prime-radiant` → the deployment → View
  details → Functions. Ephemeral, max 10 concurrent viewers.

## What needs a click from you

**Nothing, for the Worker.** `observability.enabled` + `head_sampling_rate: 1`
are in `containers/server/wrangler.jsonc` and take effect on deploy — every
request is logged, which at this traffic is the only sampling rate that ever
helps.

**Nothing will work for Pages, because nothing exists.** Cloudflare's own
Pages→Workers comparison marks Workers Logs, Logpush and Tail Workers as **not
available for Pages**, and the Pages docs are explicit: *"Logs are not stored.
You can start and stop the stream at any time to view them, but they do not
persist."* There is no `observability` key in the Pages Wrangler
configuration reference. So:

- there is **no dashboard switch to flip** for persistent Pages logs;
- `wrangler pages deployment tail` is the whole story, and the fn's lines are
  written to be worth tailing;
- the durable fix is migrating the site from Pages to **Workers static
  assets**, which brings Workers Logs, Logpush and source maps with it
  (`developers.cloudflare.com/workers/static-assets/migrate-from-pages/`).
  Noted, not planned.

In practice this costs less than it sounds: the Worker hop *is* retained, and
it records status, duration and the head for every question. The Pages fn adds
only the browser-side leg, and a failure there shows up at the Worker as a
missing `worker.end`.

## The 524

**Symptom.** `The trunk did not answer. 524`, after roughly two minutes, on
story or prophecy or any panel.

**Cause.** The Pages Function used to fetch the API custom domain — then
`https://api.primeradiant.aneeshsathe.com/api/ask`, today
`https://api.primeradiant.worldmachines.org/api/ask`. That hostname is
orange-clouded, and *"a Worker running on a Custom Domain is treated as an
origin"* — so the fetch rode the zone proxy, which kills a request that
produces no response headers inside the **Proxy Read Timeout** (documented
default **125s**; adjustable on Enterprise zones only, via a Cache Rule or the
zone's `proxy_read_timeout`, up to 6,000s). The trunk composes the whole answer
before it writes a byte, so a run longer than the timeout emits nothing at all
and is killed at the proxy. Nothing was logged because nothing had been asked
to log.

**Fix (2026-08-10).** `workers_dev: true` in
`containers/server/wrangler.jsonc`, and the Pages Function now calls
`https://prime-radiant-server.aneeshsathe.workers.dev/api/ask`. A workers.dev
request does not enter the zone, so it never meets that timer, and
HTTP-triggered Workers have no documented duration limit — *"As long as the
client remains connected, the Worker can continue processing."*
Note that wrangler defaults `workers_dev` to **false** once `routes` is
present, which is why the subdomain was dark and had to be set explicitly.

**Measured live, 2026-08-10, after deploying the change.** All at
`pivot_year: 2100`; `container_boot_ms` was 116–206 ms throughout, so every
number below is the head running, not a cold start:

| Route | Ask | Duration | Result |
| --- | --- | --- | --- |
| workers.dev | story | **192.5 s** | `200` |
| workers.dev, via the new Pages fn | story | 77.3 s | `200` |
| custom domain | story | 70.9 s | `200` |
| custom domain | story (longer prompt) | 77.8 s | `200` |
| custom domain | prophecy | 53.5 s | `200` |

The 192.5 s run is the evidence: **67 s past the documented ceiling, and it
came back clean.** Note also the spread — the *same* story at the same pivot
year took 70.9 s once and 192.5 s another time. Turn count varies question to
question and run to run, which is exactly what makes the ceiling dangerous: it
does not fail predictably, it fails on the long runs and only sometimes.

Honest caveat: the custom domain drew short runs in all three attempts that
day, so a 524 was **not** re-reproduced on it here. The claim rests on the
documented 125 s Proxy Read Timeout plus the reader's original incident, not on
a fresh reproduction.

The custom domain **stays attached** and stays the documented public URL for
curl and for anything short. Only the Pages hop moved.

**Caveats worth knowing.**

- Cloudflare says workers.dev *"is intended for personal or hobby projects that
  aren't business-critical"* and recommends routes/custom domains for
  production. For this site that trade is worth making: a 524 on a two-minute
  answer is a worse failure than the one being traded away.
- The runtime is updated a few times a week and gives in-flight requests a
  **30-second grace period**. A 190-second request that straddles a release can
  still be cut. Rare, and it now shows up as a `worker.start` with no
  `worker.end`.

### If runs keep growing

The durable fix is **streaming**: Proxy Read Timeout is defined as *"a timeout
value between two successive read operations to your origin server"* — it
measures the gap between reads, not the total. A response that sends headers
immediately and then emits bytes (or SSE heartbeats) every few seconds never
trips it, on any route. That would also let the inquiry page show the answer
arriving instead of a spinner.

It is deliberately **not** done in this pass: `server.py` composes the whole
`HeadResult` before responding, and turning that into a stream touches the head
contract, the citation post-processing and the page's renderer. When the
95th-percentile run gets close to five minutes, do that instead of raising
another timeout.

Timeouts in force meanwhile: the Pages Function aborts at **300 s**
(`TIMEOUT_MS` in `site/functions/api/ask.js`) and answers `504
upstream_timeout` with the request id. The inquiry page retries **once** on a
5xx or a dropped connection, showing "retrying once…" while it does.

## Recipes

**A reader quotes an id.**

```sh
cd containers/server
npx wrangler tail prime-radiant-server --format json --search "<id>"   # live
```
For anything older than the current moment, use Workers Logs in the dashboard
and query `request_id = "<id>"`. Look for:

- `worker.start` with no `worker.end` → died in flight (proxy timeout, runtime
  release, or the container never answered). `duration_ms` is missing by
  definition; use the next request's timestamp to bound it.
- `worker.end` with `status: 502` and `error_class` → the container did not
  come up; `container_boot_ms` says how long the boot took before it gave up.
- `worker.end` with `status: 200` and a large `duration_ms` → it worked, the
  reader gave up. Compare against the 300 s ceiling above.
- a container `request.end` with `error_class` → the head itself failed;
  `error_message` is the trunk's own.

**Nothing at all for that id.** The request never reached the Worker: the
failure is in the browser or the Pages fn. Only `wrangler pages deployment
tail` sees that, and only live — reproduce it with the tail running.

**Is the trunk even up?**

```sh
curl -s https://prime-radiant-server.aneeshsathe.workers.dev/api/health | head -c 300
curl -s https://api.primeradiant.worldmachines.org/api/health | head -c 300
```

**Deploying.** `npx wrangler deploy` in `containers/server` rebuilds the
container image (needs Docker and a staged corpus — use
`scripts/deploy_container.sh`). To ship *only* the Worker and its routes,
without touching the image:

```sh
cd containers/server && npx wrangler deploy --containers-rollout=none
```

A successful deploy prints both triggers; both must be there:

```
  https://prime-radiant-server.aneeshsathe.workers.dev
  api.primeradiant.worldmachines.org (custom domain)
```

## Known gaps

- **The container's own log lines are not live yet.** The `request.start` /
  `request.end` lines from `src/prime_radiant/trunk/server.py` ship with the
  next container image build (`scripts/deploy_container.sh`); the Worker-only
  deploy on 2026-08-10 could not carry them. Until then the Worker hop is the
  deepest one that logs, and it already carries head, status and duration.
- **Panels fail in production**: `scripts/deploy_container.sh` does not stage
  `phase-4-TODO-reasoning/prompts/lenses/`, so a deployed panel run answers
  `400 … lens prompt … is missing from the checkout at /app/corpus`. Found
  2026-08-10 while load-testing this fix; unrelated to it, and not fixed here.
