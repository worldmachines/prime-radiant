"""Run the full PoC pipeline (retrieve → embed → LLM → primitive parse) for
every scenario in tests/scenarios.yaml and emit a structured pass/fail report.

POC_PLAN §10 qualitative gate. Substitutes for the manual browser sweep:
  * Per scenario, embed query → /api/retrieve → OpenAI gpt-4o-mini.
  * Parse primitive tokens from the response.
  * Pass = (a) all `must_appear_in_top_10` cards in top-10 AND
           (b) ≥2/3 of `expected_primitives` types emitted AND
           (c) ≥90% of <|machine|> refs resolve to a card in the
                retrieved-or-corpus set (no hallucinations).
  * Records total latency, first-token latency, retrieved IDs, primitive counts,
    hallucinated machine refs.

Writes data/poc/POC_RESULTS.md.

Requires `bash scripts/serve.sh` running.

Run: `uv run python scripts/run_all_scenarios.py`
"""

from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS_PATH = ROOT / "tests" / "scenarios.yaml"
CARDS_DIR = ROOT / "data" / "cards"
OUT_PATH = ROOT / "data" / "poc" / "POC_RESULTS.md"

POC_MODEL = "gpt-4o-mini"
EMBED_MODEL = "text-embedding-3-small"

SYSTEM_PROMPT_QUERY = """You are the Prime Radiant. You reason about civilizational machines by citing
them inline using a typed primitive grammar.

PRIMITIVES (use these tag forms verbatim):
- <|machine|>CARD-ID<|/machine|>
- <|coupling|>SRC-CARD-ID→DST-CARD-ID:KIND<|/coupling|>
- <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- <|stress|>KIND@CARD-ID<|/stress|>
- <|transition|>SRC-CARD-ID→DST-CARD-ID@YEAR<|/transition|>
- <|trace|>CARD-ID:phase1@year1→phase2@year2<|/trace|>
- <|new_machine|>{...JSON...}<|/new_machine|>

CRITICAL — CARD-ID FORMAT:
CARD-ID is the EXACT kebab-case id from the retrieved cards block, including
its `machine:` or `place:` prefix. Examples of CORRECT ids: `machine:bell-system-att-1876`,
`place:amsterdam-1650`, `machine:aws-cloud-infrastructure-2006`.
NEVER substitute an English name. NEVER drop the prefix.

WORKED EXAMPLE:
  RIGHT: The breakup pressing on <|machine|>machine:google-search-advertising-1998<|/machine|>
         echoes the antitrust collapse of <|machine|>machine:bell-system-att-1876<|/machine|>;
         the load-bearing <|stress|>regulatory-legitimacy@machine:google-search-advertising-1998<|/stress|>
         is rising in the same way as the 1974 DOJ filing pattern.
  WRONG: The Bell System pattern is reappearing on Google.
  WRONG: <|machine|>Bell System<|/machine|>  ← English name; not in retrieved set
  WRONG: <|machine|>bell-system-att-1876<|/machine|>  ← missing `machine:` prefix

Stay grounded in the retrieved context. Do not invent card-ids; if no card
fits, omit the <|machine|> tag for that concept rather than inventing one.
If a NEW machine is needed that isn't in the corpus, introduce it via
<|new_machine|>{...JSON stub...}<|/new_machine|>.

USE AT LEAST 3 DIFFERENT PRIMITIVE TYPES in your response when the question
admits them (machine, coupling, transition, stress, signal, trace)."""

SYSTEM_PROMPT_STORY = SYSTEM_PROMPT_QUERY + """

Additional rules for STORY MODE:
- Write a single paragraph in the manner of Italo Calvino's Invisible Cities.
- Every named machine in the prose MUST be cited via <|machine|>...<|/machine|>
  using a CARD-ID from the retrieved context.
- At least one <|coupling|>, one <|transition|>, and one <|signal|> must appear.
- End on a <|stress|> or a <|trace|> that the narrator notices too late.
- No bullet lists, no headings. Prose only."""


PRIM_RE = re.compile(
    r"<\|(machine|coupling|signal|stress|transition|trace|new_machine)\|>([\s\S]*?)<\|/\1\|>"
)
MACHINE_REF_RE = re.compile(r"<\|machine\|>([\s\S]*?)<\|/machine\|>")


def load_scenarios() -> list[dict]:
    return yaml.safe_load(SCENARIOS_PATH.read_text())["scenarios"]


def load_corpus_ids() -> set[str]:
    out = set()
    for p in CARDS_DIR.glob("*.yaml"):
        d = yaml.safe_load(p.read_text())
        if isinstance(d, dict) and d.get("id"):
            out.add(str(d["id"]))
    return out


def http_url(path: str) -> str:
    host = os.environ.get("RETRIEVE_HOST", "127.0.0.1")
    port = int(os.environ.get("RETRIEVE_PORT", "8000"))
    if host == "0.0.0.0":
        host = "127.0.0.1"
    return f"http://{host}:{port}{path}"


def retrieve(qvec, qtext, k=10):
    body = json.dumps({"qvec": qvec, "qtext": qtext, "k": k}).encode("utf-8")
    req = urllib.request.Request(
        http_url("/api/retrieve"),
        data=body, method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read())


def run_scenario(client: OpenAI, sc: dict, corpus_ids: set[str]) -> dict:
    print(f"\n=== {sc['id']} ({sc['category']}, mode={sc['mode']}) ===")
    q = sc["query"]
    mode = sc.get("mode", "query")
    must = sc.get("must_appear_in_top_10") or []
    expected_prims = set(sc.get("expected_primitives") or [])

    # 1. Embed
    t0 = time.perf_counter()
    qvec = client.embeddings.create(model=EMBED_MODEL, input=q).data[0].embedding
    embed_ms = (time.perf_counter() - t0) * 1000

    # 2. Retrieve
    t0 = time.perf_counter()
    r = retrieve(qvec, q, k=10)
    retrieve_ms = (time.perf_counter() - t0) * 1000
    cards = r["cards"]
    retrieved_ids = [c["id"] for c in cards]
    print(f"  retrieved {len(cards)} cards in {retrieve_ms:.0f}ms; top-3 = {retrieved_ids[:3]}")

    # 3. LLM (streaming)
    system = SYSTEM_PROMPT_STORY if mode == "story" else SYSTEM_PROMPT_QUERY
    ctx_lines = [
        ("STORY MODE." if mode == "story" else "QUERY MODE."),
        "",
        "User question:",
        q.strip(),
        "",
        "AVAILABLE CARD-IDs (cite ONLY from this list — copy verbatim, prefix included):",
    ]
    for c in cards:
        ctx_lines.append(f"  {c['id']}")
    ctx_lines.append("")
    ctx_lines.append(f"Retrieved card details ({len(cards)}):")
    for c in cards:
        desc = re.sub(r"\s+", " ", c.get("description", "") or "").strip()[:500]
        ctx_lines.append(f"- id: {c['id']}")
        ctx_lines.append(f"  name: {c['name']}")
        ctx_lines.append(f"  era: {c.get('era') or '?'}")
        ctx_lines.append(f"  description: {desc}")
    ctx_lines.append("")
    ctx_lines.append(
        "Reminder: every <|machine|>...<|/machine|> body MUST be one of the "
        "AVAILABLE CARD-IDs above, copied character-for-character. Use 3+ "
        "different primitive types where appropriate."
    )
    user_prompt = "\n".join(ctx_lines)

    t0 = time.perf_counter()
    first_token_at = None
    chunks = []
    stream = client.chat.completions.create(
        model=POC_MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user_prompt}],
        temperature=0.4,
        stream=True,
    )
    for ev in stream:
        d = ev.choices[0].delta.content or ""
        if d:
            if first_token_at is None:
                first_token_at = (time.perf_counter() - t0) * 1000
            chunks.append(d)
    total_ms = (time.perf_counter() - t0) * 1000
    response = "".join(chunks)
    if first_token_at is None:
        first_token_at = total_ms

    # 4. Primitive parsing
    prim_counts: dict[str, int] = {}
    for kind, _body in PRIM_RE.findall(response):
        prim_counts[kind] = prim_counts.get(kind, 0) + 1
    machine_refs = MACHINE_REF_RE.findall(response)
    # Refs sometimes include leading/trailing whitespace; normalize.
    machine_refs_norm = [m.strip() for m in machine_refs]
    retrieved_set = set(retrieved_ids)
    resolved_in_retrieved = sum(1 for m in machine_refs_norm if m in retrieved_set)
    resolved_in_corpus = sum(1 for m in machine_refs_norm if m in corpus_ids)
    halluc = [m for m in machine_refs_norm if m not in corpus_ids]

    # 5. Gating per POC_PLAN §10
    must_hits = [m for m in must if m in retrieved_set]
    must_pass = len(must_hits) == len(must) if must else True

    emitted_kinds = set(prim_counts.keys())
    if expected_prims:
        prim_pass = len(emitted_kinds & expected_prims) >= (2 * len(expected_prims) + 2) // 3
    else:
        prim_pass = True
    # ≥90% machine refs resolve to corpus
    if machine_refs_norm:
        halluc_rate = 1 - (resolved_in_corpus / len(machine_refs_norm))
        halluc_pass = halluc_rate <= 0.10
    else:
        halluc_rate = 0.0
        # In story mode an absence of machine refs is a soft fail.
        halluc_pass = mode != "story"
    nonsense_pass = len(response.strip()) > 100  # crude floor

    passed = must_pass and prim_pass and halluc_pass and nonsense_pass

    flag = "PASS" if passed else "FAIL"
    print(f"  {flag}  must={len(must_hits)}/{len(must)}  prims={sorted(emitted_kinds)}  "
          f"refs={len(machine_refs_norm)} (halluc={len(halluc)})  "
          f"first_token={first_token_at:.0f}ms  total={total_ms:.0f}ms")

    return {
        "id": sc["id"],
        "category": sc["category"],
        "mode": mode,
        "must": must,
        "must_hits": must_hits,
        "must_pass": must_pass,
        "expected_prims": sorted(expected_prims),
        "emitted_prims": sorted(emitted_kinds),
        "prim_counts": prim_counts,
        "prim_pass": prim_pass,
        "machine_refs": machine_refs_norm,
        "hallucinated_refs": halluc,
        "halluc_rate": halluc_rate,
        "halluc_pass": halluc_pass,
        "embed_ms": embed_ms,
        "retrieve_ms": retrieve_ms,
        "first_token_ms": first_token_at,
        "total_ms": total_ms,
        "retrieved_ids": retrieved_ids,
        "response": response,
        "passed": passed,
    }


def write_report(results: list[dict]):
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    n_pass = sum(1 for r in results if r["passed"])
    n = len(results)

    lines = []
    lines.append("# Prime Radiant PoC — Scenario Results")
    lines.append("")
    lines.append(f"_Stage 1, autorun against all 15 scenarios via `/api/retrieve` + `gpt-4o-mini`._")
    lines.append("")
    lines.append("## Verdict")
    lines.append("")
    lines.append(f"**{n_pass}/{n} scenarios pass** (target per POC_PLAN §10: ≥12/15).")
    lines.append("")
    lines.append("Pass = all `must_appear_in_top_10` cards in retrieved set "
                 "**AND** ≥2/3 of `expected_primitives` types emitted "
                 "**AND** ≥90% of `<|machine|>` refs resolve against the 234-card corpus "
                 "**AND** response length > 100 chars.")
    lines.append("")

    # Aggregate latency
    medians = {
        "embed":      statistics.median(r["embed_ms"] for r in results),
        "retrieve":   statistics.median(r["retrieve_ms"] for r in results),
        "first_token":statistics.median(r["first_token_ms"] for r in results),
        "total":      statistics.median(r["total_ms"] for r in results),
    }
    lines.append("## Latency (median over 15 scenarios)")
    lines.append("")
    lines.append("| stage | median ms |")
    lines.append("|---|---:|")
    for k, v in medians.items():
        lines.append(f"| {k} | {v:.0f} |")
    lines.append("")
    lines.append("Targets (POC_PLAN §10): first token < 2000 ms; total < 15000 ms.")
    lines.append("")

    # Summary table
    lines.append("## Per-scenario summary")
    lines.append("")
    lines.append("| id | mode | must | prims | refs | hallu | first_token | total | pass |")
    lines.append("|---|---|---|---|---:|---:|---:|---:|---|")
    for r in results:
        lines.append(
            f"| {r['id']} | {r['mode']} | {len(r['must_hits'])}/{len(r['must'])} | "
            f"{'+'.join(r['emitted_prims']) or '(none)'} | "
            f"{len(r['machine_refs'])} | {len(r['hallucinated_refs'])} | "
            f"{r['first_token_ms']:.0f} | {r['total_ms']:.0f} | "
            f"{'✅' if r['passed'] else '❌'} |"
        )
    lines.append("")

    # Per-scenario detail
    lines.append("## Per-scenario detail")
    for r in results:
        lines.append("")
        lines.append(f"### {r['id']}")
        lines.append("")
        lines.append(f"- **mode**: {r['mode']}")
        lines.append(f"- **must_appear_in_top_10**: "
                     f"{', '.join(r['must_hits'])} ({len(r['must_hits'])}/{len(r['must'])})")
        missed = [m for m in r["must"] if m not in r["must_hits"]]
        if missed:
            lines.append(f"- **missed** (not retrieved): {', '.join(missed)}")
        lines.append(f"- **expected_primitives**: {', '.join(r['expected_prims']) or '(none)'}")
        lines.append(f"- **emitted_primitives** (counts): {dict(sorted(r['prim_counts'].items()))}")
        lines.append(f"- **machine refs**: {len(r['machine_refs'])} total, "
                     f"{len(r['hallucinated_refs'])} hallucinated "
                     f"({r['halluc_rate']*100:.0f}%)")
        if r["hallucinated_refs"]:
            lines.append(f"  - hallucinated IDs: {', '.join(r['hallucinated_refs'])}")
        lines.append(f"- **timing**: embed={r['embed_ms']:.0f}ms, retrieve={r['retrieve_ms']:.0f}ms, "
                     f"first_token={r['first_token_ms']:.0f}ms, total={r['total_ms']:.0f}ms")
        lines.append(f"- **retrieved top-10**: {', '.join(r['retrieved_ids'])}")
        lines.append("")
        lines.append("**response**:")
        lines.append("")
        lines.append("```")
        lines.append(r["response"])
        lines.append("```")

    OUT_PATH.write_text("\n".join(lines))


def main():
    load_dotenv(ROOT / ".env")
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("ERROR: OPENAI_API_KEY missing from .env")
    # Probe the server is up.
    try:
        with urllib.request.urlopen(http_url("/api/health"), timeout=5) as r:
            j = json.loads(r.read())
            print(f"[server] /api/health ok, {j.get('cards')} cards loaded")
    except (urllib.error.URLError, OSError) as e:
        sys.exit(f"ERROR: cannot reach /api/health — is `bash scripts/serve.sh` running?  ({e})")

    client = OpenAI()
    scenarios = load_scenarios()
    corpus_ids = load_corpus_ids()
    print(f"[corpus] {len(corpus_ids)} card IDs; {len(scenarios)} scenarios to run")

    results = []
    for sc in scenarios:
        try:
            results.append(run_scenario(client, sc, corpus_ids))
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({
                "id": sc["id"], "category": sc["category"], "mode": sc.get("mode", "query"),
                "must": sc.get("must_appear_in_top_10") or [], "must_hits": [], "must_pass": False,
                "expected_prims": sc.get("expected_primitives") or [], "emitted_prims": [],
                "prim_counts": {}, "prim_pass": False, "machine_refs": [],
                "hallucinated_refs": [], "halluc_rate": 1.0, "halluc_pass": False,
                "embed_ms": 0, "retrieve_ms": 0, "first_token_ms": 0, "total_ms": 0,
                "retrieved_ids": [], "response": f"ERROR: {e}", "passed": False,
            })

    write_report(results)
    n_pass = sum(1 for r in results if r["passed"])
    print(f"\n[done] {n_pass}/{len(results)} pass — wrote {OUT_PATH}")


if __name__ == "__main__":
    main()
