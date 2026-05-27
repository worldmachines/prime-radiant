"""End-to-end CLI demo (POC_PLAN §13d).

Runs the full pipeline against the local DuckDB file (NOT over Quack — that's
the browser path). Use this to tune the system prompt without restarting the
browser app.

Usage:
    uv run python scripts/local_demo.py "How did Venice 1500 couple to Antwerp 1585?"
    uv run python scripts/local_demo.py --mode story "City under attention inversion"
    uv run python scripts/local_demo.py --scenario succession-world-economy-hub

Reads the canonical retrieval SQL from site/inquiry/retrieval.sql (single source
of truth shared with the browser). Reads the system prompts from a Python copy
that mirrors site/inquiry/prompts.js — keep in sync if you edit either.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import textwrap
from pathlib import Path

import duckdb
import yaml
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "poc" / "prime_radiant_poc.duckdb"
SQL_PATH = ROOT / "site" / "inquiry" / "retrieval.sql"
SCENARIOS_PATH = ROOT / "tests" / "scenarios.yaml"

POC_MODEL = "gpt-4o-mini"
EMBED_MODEL = "text-embedding-3-small"


SYSTEM_PROMPT_QUERY = """You are the Prime Radiant. You reason about civilizational machines by citing
them inline using a typed primitive grammar.

- Cite an existing machine card:        <|machine|>CARD-ID<|/machine|>
- Assert a relation between machines:   <|coupling|>SRC→DST:KIND<|/coupling|>
- Cite a measurable trace:              <|signal|>METRIC@CARD-ID:VALUE<|/signal|>
- Name a pressure on a machine:         <|stress|>KIND@CARD-ID<|/stress|>
- Assert a regime change:               <|transition|>SRC→DST@YEAR<|/transition|>
- Assert a phase / cross-era trajectory:<|trace|>CARD-ID:phase1@year1→phase2@year2→...<|/trace|>
- Propose a machine not in the graph:   <|new_machine|>{...JSON...}<|/new_machine|>

Stay grounded in the context cards provided. Do not invent couplings, signals,
or transitions that contradict the provided context. If a sub-machine is needed
that does not exist in the context, you MUST introduce it via <|new_machine|>
with a JSON stub matching the schema's stub-validity gradient."""

SYSTEM_PROMPT_STORY = SYSTEM_PROMPT_QUERY + """

Additional rules for STORY MODE:
- Write a single paragraph in the manner of Italo Calvino's Invisible Cities:
  one coherent scene, sense-laden, second-person or chronicler voice.
- Every named machine in the prose MUST be cited via <|machine|>...<|/machine|>
  using a CARD-ID from the retrieved context.
- At least one <|coupling|>, one <|transition|>, and one <|signal|> must appear.
- End on a <|stress|> or a <|trace|> that the narrator notices too late.
- No bullet lists, no headings. Prose only."""


# ANSI colors for primitive highlighting in the terminal.
ANSI = {
    "machine":     "\033[36m",   # cyan
    "coupling":    "\033[32m",   # green
    "signal":      "\033[33m",   # yellow
    "stress":      "\033[31m",   # red
    "transition":  "\033[35m",   # magenta
    "trace":       "\033[34m",   # blue
    "new_machine": "\033[95m",   # bright magenta
    "reset":       "\033[0m",
    "dim":         "\033[2m",
    "bold":        "\033[1m",
}


def open_local_db() -> duckdb.DuckDBPyConnection:
    if not DB_PATH.exists():
        sys.exit(f"ERROR: {DB_PATH} missing — run scripts/build_duckdb.py")
    con = duckdb.connect(str(DB_PATH))
    con.execute("LOAD vss")
    con.execute("LOAD fts")
    con.execute("SET hnsw_enable_experimental_persistence = true")
    return con


def load_sql() -> str:
    """Load retrieval.sql and substitute schema prefix `{S}` with empty (no ATTACH)."""
    raw = SQL_PATH.read_text()
    return raw.replace("{S}", "")


def embed_query(client: OpenAI, text: str) -> list[float]:
    r = client.embeddings.create(model=EMBED_MODEL, input=text)
    return r.data[0].embedding


def retrieve(con, qvec: list[float], qtext: str, k: int = 10) -> list[dict]:
    sql = load_sql()
    rows = con.execute(sql, {"qvec": qvec, "qtext": qtext, "k": k}).fetchall()
    cols = [d[0] for d in con.description]
    return [dict(zip(cols, r)) for r in rows]


def format_user_prompt(query: str, retrieved: list[dict], mode: str) -> str:
    lines = []
    lines.append("STORY MODE." if mode == "story" else "QUERY MODE.")
    lines.append("")
    lines.append("User question:")
    lines.append(query.strip())
    lines.append("")
    lines.append(f"Retrieved cards ({len(retrieved)}):")
    for c in retrieved:
        desc = re.sub(r"\s+", " ", c.get("description", "")).strip()[:500]
        era = c.get("era") or "?"
        lines.append(f"- {c['id']} — {c['name']} [{era}]")
        lines.append(f"    {desc}")
    lines.append("")
    lines.append(
        "Cite every named machine via <|machine|>CARD-ID<|/machine|> using the IDs above. "
        "Do not invent IDs. Use the other primitives where appropriate."
    )
    return "\n".join(lines)


PRIM_RE = re.compile(r"<\|(machine|coupling|signal|stress|transition|trace|new_machine)\|>(.*?)<\|/\1\|>", re.S)


def colorize(text: str) -> str:
    def repl(m):
        kind, body = m.group(1), m.group(2)
        color = ANSI.get(kind, "")
        return f"{color}<|{kind}|>{body}<|/{kind}|>{ANSI['reset']}"
    return PRIM_RE.sub(repl, text)


def run(query: str, mode: str = "query", k: int = 10, *, stream: bool = True):
    load_dotenv(ROOT / ".env")
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit("ERROR: OPENAI_API_KEY missing from .env")
    client = OpenAI()

    print(f"{ANSI['bold']}[query]{ANSI['reset']} {query}\n")

    con = open_local_db()
    qvec = embed_query(client, query)
    retrieved = retrieve(con, qvec, query, k=k)
    print(f"{ANSI['bold']}[retrieved {len(retrieved)} cards]{ANSI['reset']}")
    for c in retrieved:
        marks = []
        if c["vss_rank"] is not None: marks.append(f"vss#{c['vss_rank']}")
        if c["fts_rank"] is not None: marks.append(f"fts#{c['fts_rank']}")
        if c["pgq_score"]: marks.append(f"pgq={c['pgq_score']}")
        print(f"  {c['id']:45s}  {','.join(marks):20s}  score={c['final_score']:.4f}  {c['name'][:50]}")
    print()

    system = SYSTEM_PROMPT_STORY if mode == "story" else SYSTEM_PROMPT_QUERY
    user = format_user_prompt(query, retrieved, mode)

    print(f"{ANSI['bold']}[response]{ANSI['reset']}")
    if stream:
        # Stream tokens, colorize on flush so we see primitives as they complete.
        buf = ""
        stream_iter = client.chat.completions.create(
            model=POC_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.4,
            stream=True,
        )
        for chunk in stream_iter:
            delta = chunk.choices[0].delta.content or ""
            buf += delta
            print(delta, end="", flush=True)
        print()
        print()
        print(f"{ANSI['dim']}[recolored with primitive highlighting]{ANSI['reset']}")
        print(colorize(buf))
    else:
        r = client.chat.completions.create(
            model=POC_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.4,
        )
        print(colorize(r.choices[0].message.content))


def load_scenario(scenario_id: str) -> dict:
    data = yaml.safe_load(SCENARIOS_PATH.read_text())
    for s in data["scenarios"]:
        if s["id"] == scenario_id:
            return s
    sys.exit(f"ERROR: scenario '{scenario_id}' not in {SCENARIOS_PATH}")


def main():
    ap = argparse.ArgumentParser(description="Prime Radiant PoC end-to-end CLI demo.")
    ap.add_argument("query", nargs="?", help="Query text (omit if using --scenario)")
    ap.add_argument("--mode", choices=["query", "story"], default="query")
    ap.add_argument("--k", type=int, default=10)
    ap.add_argument("--scenario", help="ID of a scenario from tests/scenarios.yaml to run")
    ap.add_argument("--no-stream", action="store_true", help="Don't stream tokens (simpler debug)")
    args = ap.parse_args()

    if args.scenario:
        s = load_scenario(args.scenario)
        run(s["query"], mode=s.get("mode", "query"), k=args.k, stream=not args.no_stream)
    elif args.query:
        run(args.query, mode=args.mode, k=args.k, stream=not args.no_stream)
    else:
        ap.error("Provide a query positional or --scenario ID")


if __name__ == "__main__":
    main()
