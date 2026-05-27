"""Extract (subject, predicate, object) triples from each card via OpenAI Batch.

Stage 1, POC_PLAN §4b:
  - Read data/poc/cards.parquet (must run build_poc_data.py first).
  - For each card, ask gpt-4o-mini to emit up to 12 OpenIE triples as strict JSON.
  - Submit one Batch job (50% off) with /v1/chat/completions per card.
  - Parse outputs into triples.parquet, then derive entities.parquet (with
    embedded name vectors via a second Batch) and edges.parquet.

Idempotency: a tag in BUILD_INFO.json skips re-running if cards.parquet hash
matches a prior triples run. Pass `--force` to override.

Run: `uv run python scripts/extract_triples.py [--force]`
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "poc"
BUILD_INFO_PATH = OUT_DIR / "BUILD_INFO.json"
BATCH_DIR = OUT_DIR / "batch"

OPENIE_MODEL = "gpt-4o-mini"
EMBED_MODEL = "text-embedding-3-small"
EMBED_DIM = 1536
POLL_INTERVAL_S = 20
MAX_TRIPLES_PER_CARD = 12

PROMPT_TEMPLATE = """Extract OpenIE-style (subject_entity, predicate, object_entity) triples from this Machine Card describing a civilizational machine.

Rules:
- Use CANONICAL entity names. Example: "Amsterdam Wisselbank (1609)" not "the bank"; "Dutch East India Company (VOC)" not "the company".
- Predicates are 1-3 word verb phrases: "clears", "extracts attention from", "succeeds", "couples to", "depends on", "contains", "regulates".
- Triples must be factual structural relations. Skip speculative or hedged claims.
- Output STRICT JSON ARRAY of {{"s": "...", "p": "...", "o": "..."}} objects, max {max_triples} entries.
- If the card has no clear factual structural triples, output [].
- No prose, no commentary, no markdown — JSON ARRAY only.

CARD ID: {card_id}
CARD NAME: {card_name}
CARD DESCRIPTION:
{card_description}
"""


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_cards() -> list[dict]:
    pq_path = OUT_DIR / "cards.parquet"
    if not pq_path.exists():
        print("ERROR: data/poc/cards.parquet missing — run scripts/build_poc_data.py first", file=sys.stderr)
        sys.exit(1)
    return pq.read_table(pq_path).to_pylist()


def submit_openie_batch(client: OpenAI, cards: list[dict]) -> str:
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    for c in cards:
        prompt = PROMPT_TEMPLATE.format(
            max_triples=MAX_TRIPLES_PER_CARD,
            card_id=c["id"],
            card_name=c["name"],
            card_description=c["description"][:4000],  # cap; cards may be long
        )
        body = {
            "model": OPENIE_MODEL,
            "messages": [
                {"role": "system", "content": "You output only strict JSON arrays. No prose."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.0,
            "max_tokens": 1200,
            "response_format": {"type": "json_object"},
        }
        # gpt-4o-mini json_object mode requires an object, not array, response.
        # Wrap the request to expect {"triples": [...]} instead.
        body["messages"][0]["content"] = (
            'You output only strict JSON. Your reply MUST be a single JSON object '
            'of the form {"triples": [ {"s":"...","p":"...","o":"..."} ]}. '
            "No prose, no markdown."
        )
        line = {
            "custom_id": c["id"],
            "method": "POST",
            "url": "/v1/chat/completions",
            "body": body,
        }
        buf.write((json.dumps(line) + "\n").encode("utf-8"))
    buf.seek(0)
    f = client.files.create(file=("openie_batch.jsonl", buf, "application/jsonl"), purpose="batch")
    print(f"[batch] uploaded openie input {f.id} ({len(cards)} requests)")
    b = client.batches.create(
        input_file_id=f.id,
        endpoint="/v1/chat/completions",
        completion_window="24h",
        metadata={"job": "prime-radiant-poc-openie"},
    )
    print(f"[batch] created openie batch {b.id} (status={b.status})")
    return b.id


def poll_batch(client: OpenAI, batch_id: str) -> str:
    while True:
        b = client.batches.retrieve(batch_id)
        rc = getattr(b, "request_counts", None)
        rc_str = f" completed={rc.completed}/{rc.total} failed={rc.failed}" if rc else ""
        print(f"[batch] {batch_id} status={b.status}{rc_str}")
        if b.status == "completed":
            return b.output_file_id
        if b.status in ("failed", "expired", "cancelled"):
            err_file = getattr(b, "error_file_id", None)
            if err_file:
                err = client.files.content(err_file).read().decode("utf-8")
                print(f"[batch] error_file contents:\n{err[:2000]}", file=sys.stderr)
            raise RuntimeError(f"Batch {batch_id} ended {b.status}")
        time.sleep(POLL_INTERVAL_S)


def parse_openie_outputs(client: OpenAI, file_id: str) -> dict[str, list[dict]]:
    raw = client.files.content(file_id).read().decode("utf-8")
    out: dict[str, list[dict]] = {}
    skipped_count = 0
    for line in raw.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        cid = row["custom_id"]
        try:
            content = row["response"]["body"]["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            skipped_count += 1
            continue
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError:
            # Last-resort: extract first JSON array/object.
            m = re.search(r"\{.*\}|\[.*\]", content, re.S)
            if not m:
                skipped_count += 1
                continue
            try:
                parsed = json.loads(m.group(0))
            except json.JSONDecodeError:
                skipped_count += 1
                continue
        triples = parsed.get("triples", []) if isinstance(parsed, dict) else parsed
        if not isinstance(triples, list):
            skipped_count += 1
            continue
        good = []
        for t in triples[:MAX_TRIPLES_PER_CARD]:
            if not isinstance(t, dict):
                continue
            s = (t.get("s") or t.get("subject") or "").strip()
            p = (t.get("p") or t.get("predicate") or "").strip()
            o = (t.get("o") or t.get("object") or "").strip()
            if s and p and o:
                good.append({"s": s, "p": p, "o": o})
        out[cid] = good
    if skipped_count:
        print(f"[parse] {skipped_count} responses unusable; ignored")
    return out


def canon(name: str) -> str:
    """Stable entity-id from canonical name."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def build_entity_tables(triples_by_card: dict[str, list[dict]]):
    """Return (triples_rows, entities_rows, edges_rows). Entities deduped by canon-name."""
    entity_name: dict[str, str] = {}  # entity_id -> display name (first seen)
    entity_sources: dict[str, set] = {}
    triples_rows = []
    edges_rows = []
    for card_id, ts in triples_by_card.items():
        for t in ts:
            sid = canon(t["s"])
            oid = canon(t["o"])
            if not sid or not oid:
                continue
            entity_name.setdefault(sid, t["s"])
            entity_name.setdefault(oid, t["o"])
            entity_sources.setdefault(sid, set()).add(card_id)
            entity_sources.setdefault(oid, set()).add(card_id)
            triples_rows.append({
                "source_card_id": card_id,
                "subject_id": sid,
                "predicate": t["p"],
                "object_id": oid,
                "subject_name": t["s"],
                "object_name": t["o"],
            })
            edges_rows.append({
                "subject_id": sid,
                "predicate": t["p"],
                "object_id": oid,
                "source_card_id": card_id,
            })
    entities_rows = []
    for eid, name in sorted(entity_name.items()):
        sources = sorted(entity_sources[eid])
        # source_card_id: store one card so the duckpgq pgq_cards query can
        # link entities → cards. We also keep a CSV of all sources for richer
        # downstream queries.
        entities_rows.append({
            "entity_id": eid,
            "name": name,
            "source_card_id": sources[0],
            "all_source_card_ids": ",".join(sources),
            "n_mentions": len(sources),
        })
    return triples_rows, entities_rows, edges_rows


def write_parquet(rows: list[dict], path: Path, schema: pa.Schema | None = None):
    if schema is not None:
        table = pa.Table.from_pylist(rows, schema=schema)
    else:
        table = pa.Table.from_pylist(rows)
    pq.write_table(table, path)
    print(f"[parquet] wrote {path.name} ({len(rows)} rows)")


def submit_entity_embed_batch(client: OpenAI, entities: list[dict]) -> str:
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    for e in entities:
        line = {
            "custom_id": e["entity_id"],
            "method": "POST",
            "url": "/v1/embeddings",
            "body": {"model": EMBED_MODEL, "input": e["name"]},
        }
        buf.write((json.dumps(line) + "\n").encode("utf-8"))
    buf.seek(0)
    f = client.files.create(file=("entity_embed_batch.jsonl", buf, "application/jsonl"), purpose="batch")
    print(f"[batch] uploaded entity-embed input {f.id} ({len(entities)} requests)")
    b = client.batches.create(
        input_file_id=f.id,
        endpoint="/v1/embeddings",
        completion_window="24h",
        metadata={"job": "prime-radiant-poc-entity-embeddings"},
    )
    print(f"[batch] created entity-embed batch {b.id}")
    return b.id


def fetch_embed_outputs(client: OpenAI, file_id: str) -> dict[str, list[float]]:
    raw = client.files.content(file_id).read().decode("utf-8")
    out = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        cid = row["custom_id"]
        vec = row["response"]["body"]["data"][0]["embedding"]
        out[cid] = vec
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="Re-run OpenIE even if BUILD_INFO says we already did")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("ERROR: OPENAI_API_KEY not set", file=sys.stderr)
        sys.exit(1)
    client = OpenAI(api_key=api_key)

    cards = load_cards()
    cards_sig = sha256("\n".join(sorted(c["id"] + ":" + sha256(c["description"]) for c in cards)))

    build_info = json.loads(BUILD_INFO_PATH.read_text()) if BUILD_INFO_PATH.exists() else {}
    if not args.force and build_info.get("triples_cards_sig") == cards_sig:
        edges_pq = OUT_DIR / "edges.parquet"
        if edges_pq.exists():
            print(f"[skip] triples already extracted for current cards (sig={cards_sig[:8]}). Pass --force to redo.")
            return

    print(f"[start] OpenIE for {len(cards)} cards via {OPENIE_MODEL} Batch")
    batch_id = submit_openie_batch(client, cards)
    out_file = poll_batch(client, batch_id)
    triples_by_card = parse_openie_outputs(client, out_file)
    n_triples = sum(len(v) for v in triples_by_card.values())
    n_cards_with_triples = sum(1 for v in triples_by_card.values() if v)
    print(f"[parse] {n_triples} triples from {n_cards_with_triples}/{len(cards)} cards")

    triples_rows, entities_rows, edges_rows = build_entity_tables(triples_by_card)

    # Write parquet for triples + entities (sans embedding) + edges
    write_parquet(triples_rows, OUT_DIR / "triples.parquet")
    write_parquet(edges_rows, OUT_DIR / "edges.parquet")

    print(f"[embed] requesting embeddings for {len(entities_rows)} unique entity names")
    eb_id = submit_entity_embed_batch(client, entities_rows)
    eb_file = poll_batch(client, eb_id)
    name_vecs = fetch_embed_outputs(client, eb_file)
    missing = [e["entity_id"] for e in entities_rows if e["entity_id"] not in name_vecs]
    if missing:
        raise RuntimeError(f"{len(missing)} entity embeddings missing (first: {missing[:3]})")

    entity_emb_rows = []
    for e in entities_rows:
        entity_emb_rows.append({
            "entity_id": e["entity_id"],
            "embedding": name_vecs[e["entity_id"]],
        })

    write_parquet(entities_rows, OUT_DIR / "entities.parquet")
    write_parquet(
        entity_emb_rows,
        OUT_DIR / "entity_embeddings.parquet",
        schema=pa.schema([
            ("entity_id", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
        ]),
    )

    # Update BUILD_INFO
    build_info.update({
        "triples_cards_sig": cards_sig,
        "triples_model": OPENIE_MODEL,
        "num_triples": n_triples,
        "num_entities": len(entities_rows),
        "num_edges": len(edges_rows),
        "cards_with_triples": n_cards_with_triples,
    })
    BUILD_INFO_PATH.write_text(json.dumps(build_info, indent=2))
    print(f"[done] triples={n_triples} entities={len(entities_rows)} edges={len(edges_rows)}")


if __name__ == "__main__":
    main()
