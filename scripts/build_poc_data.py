"""Build PoC parquet artifacts from data/cards/*.yaml.

Stage 1, POC_PLAN §4a:
  - Load each card YAML; flatten to a minimal columnar schema.
  - For embedding: name + description text.
  - Idempotency: SHA256 hash per input. Reuse prior embedding if hash matches
    BUILD_INFO.json (so editing a single card doesn't re-embed all 234).
  - Submit new inputs as an OpenAI Batch job (50% discount). Poll until done.
  - Write data/poc/cards.parquet, data/poc/embeddings.parquet, BUILD_INFO.json.

Run: `uv run python scripts/build_poc_data.py`
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import sys
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import yaml
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
CARDS_DIR = ROOT / "data" / "cards"
OUT_DIR = ROOT / "data" / "poc"
BUILD_INFO_PATH = OUT_DIR / "BUILD_INFO.json"
BATCH_DIR = OUT_DIR / "batch"

EMBED_MODEL = "text-embedding-3-small"
EMBED_DIM = 1536
POLL_INTERVAL_S = 20


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def load_card(path: Path) -> dict:
    """Load a card YAML and project to the flat PoC schema."""
    with path.open() as f:
        raw = yaml.safe_load(f)
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: top-level YAML must be a mapping")
    if not raw.get("id") or not raw.get("name") or not raw.get("description"):
        raise ValueError(f"{path}: missing required id/name/description")
    return {
        "id": str(raw["id"]).strip(),
        "name": str(raw["name"]).strip(),
        "description": str(raw["description"]).strip(),
        "era": str(raw.get("parent_machine") or "").strip() or None,
        "phase": str(raw.get("world_machine_phase") or raw.get("phase_in_parent") or "").strip() or None,
        "pace_layer": str(raw.get("pace_layer") or "").strip() or None,
        "is_place": bool(raw.get("is_place", False)),
        "t_emerge": _maybe_int(raw.get("t_emerge")),
        "t_active_start": _maybe_int(raw.get("t_active_start")),
        "t_active_end": _maybe_int(raw.get("t_active_end")),
        "source_path": str(path.relative_to(ROOT)),
    }


def _maybe_int(v):
    if v is None or v == "":
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def embed_text_for(card: dict) -> str:
    return f"{card['name']}.\n\n{card['description']}"


def load_build_info() -> dict:
    if BUILD_INFO_PATH.exists():
        return json.loads(BUILD_INFO_PATH.read_text())
    return {"hash_to_embedding": {}, "version": 1}


def write_build_info(info: dict) -> None:
    BUILD_INFO_PATH.write_text(json.dumps(info, indent=2))


def load_prior_embeddings() -> dict[str, list[float]]:
    """Hash -> embedding vector. Reads from embeddings.parquet if it exists.

    We need to round-trip embeddings keyed by content-hash so a card whose text
    is unchanged is reused even if the previous run's BUILD_INFO is gone.
    """
    pq_path = OUT_DIR / "embeddings.parquet"
    if not pq_path.exists():
        return {}
    table = pq.read_table(pq_path)
    out = {}
    if "input_sha" in table.column_names and "embedding" in table.column_names:
        for sha, vec in zip(table["input_sha"].to_pylist(), table["embedding"].to_pylist()):
            out[sha] = vec
    return out


def submit_batch(client: OpenAI, inputs: list[tuple[str, str]]) -> str:
    """inputs is list of (custom_id, text). Returns batch_id."""
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    for custom_id, text in inputs:
        line = {
            "custom_id": custom_id,
            "method": "POST",
            "url": "/v1/embeddings",
            "body": {"model": EMBED_MODEL, "input": text},
        }
        buf.write((json.dumps(line) + "\n").encode("utf-8"))
    buf.seek(0)
    input_file = client.files.create(file=("embeddings_batch.jsonl", buf, "application/jsonl"), purpose="batch")
    print(f"[batch] uploaded input file {input_file.id} ({len(inputs)} requests)")
    batch = client.batches.create(
        input_file_id=input_file.id,
        endpoint="/v1/embeddings",
        completion_window="24h",
        metadata={"job": "prime-radiant-poc-embeddings"},
    )
    print(f"[batch] created batch {batch.id} (status={batch.status})")
    return batch.id


def poll_batch(client: OpenAI, batch_id: str) -> str:
    """Poll until terminal. Returns output_file_id."""
    while True:
        b = client.batches.retrieve(batch_id)
        rc = getattr(b, "request_counts", None)
        rc_str = ""
        if rc is not None:
            rc_str = f" completed={rc.completed}/{rc.total} failed={rc.failed}"
        print(f"[batch] {batch_id} status={b.status}{rc_str}")
        if b.status == "completed":
            return b.output_file_id
        if b.status in ("failed", "expired", "cancelled"):
            err_file = getattr(b, "error_file_id", None)
            if err_file:
                err = client.files.content(err_file).read().decode("utf-8")
                print(f"[batch] error_file contents:\n{err[:2000]}", file=sys.stderr)
            raise RuntimeError(f"Batch {batch_id} ended in non-success state: {b.status}")
        time.sleep(POLL_INTERVAL_S)


def fetch_batch_outputs(client: OpenAI, file_id: str) -> dict[str, list[float]]:
    """custom_id -> embedding vector."""
    raw = client.files.content(file_id).read().decode("utf-8")
    out = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        cid = row["custom_id"]
        body = row["response"]["body"]
        vec = body["data"][0]["embedding"]
        if len(vec) != EMBED_DIM:
            raise RuntimeError(f"unexpected embedding dim {len(vec)} for {cid}")
        out[cid] = vec
    return out


def write_cards_parquet(cards: list[dict]) -> None:
    table = pa.Table.from_pylist(cards)
    pq.write_table(table, OUT_DIR / "cards.parquet")
    print(f"[parquet] wrote cards.parquet ({len(cards)} rows)")


def write_embeddings_parquet(rows: list[dict]) -> None:
    """rows: dicts with id, input_sha, embedding (list[float])."""
    table = pa.Table.from_pylist(
        rows,
        schema=pa.schema([
            ("id", pa.string()),
            ("input_sha", pa.string()),
            ("embedding", pa.list_(pa.float32(), EMBED_DIM)),
        ]),
    )
    pq.write_table(table, OUT_DIR / "embeddings.parquet")
    print(f"[parquet] wrote embeddings.parquet ({len(rows)} rows, dim={EMBED_DIM})")


def main():
    load_dotenv(ROOT / ".env")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("ERROR: OPENAI_API_KEY not set in .env (see POC_PLAN §6)", file=sys.stderr)
        sys.exit(1)
    client = OpenAI(api_key=api_key)

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    paths = sorted(CARDS_DIR.glob("*.yaml"))
    print(f"[load] {len(paths)} card YAMLs")
    cards = [load_card(p) for p in paths]

    # Idempotency: hash each (name + description); reuse prior embedding if hash matches.
    prior = load_prior_embeddings()
    print(f"[reuse] {len(prior)} embeddings available in existing embeddings.parquet")

    to_embed: list[tuple[str, str]] = []  # (custom_id, text)
    cid_to_card: dict[str, dict] = {}
    cid_to_hash: dict[str, str] = {}
    reused: dict[str, list[float]] = {}

    for c in cards:
        text = embed_text_for(c)
        h = sha256(text)
        cid_to_card[c["id"]] = c
        cid_to_hash[c["id"]] = h
        if h in prior:
            reused[c["id"]] = prior[h]
        else:
            # Use sha as custom_id so we can dedupe identical inputs across cards.
            to_embed.append((h, text))

    # Dedupe by hash (different cards could share text — unlikely but possible).
    seen_hash = set()
    deduped_to_embed = []
    for h, t in to_embed:
        if h in seen_hash:
            continue
        seen_hash.add(h)
        deduped_to_embed.append((h, t))

    print(f"[embed] reusing {len(reused)} cards; sending {len(deduped_to_embed)} unique new inputs via Batch")

    hash_to_vec: dict[str, list[float]] = {h: prior[h] for h in prior}

    if deduped_to_embed:
        batch_id = submit_batch(client, deduped_to_embed)
        out_file = poll_batch(client, batch_id)
        new_outputs = fetch_batch_outputs(client, out_file)
        for cid, vec in new_outputs.items():
            hash_to_vec[cid] = vec
        print(f"[embed] received {len(new_outputs)} new embeddings")

    # Build embedding rows aligned to cards.
    embed_rows = []
    missing = []
    for c in cards:
        h = cid_to_hash[c["id"]]
        if h not in hash_to_vec:
            missing.append(c["id"])
            continue
        embed_rows.append({"id": c["id"], "input_sha": h, "embedding": hash_to_vec[h]})

    if missing:
        raise RuntimeError(f"{len(missing)} cards have no embedding (first few: {missing[:3]})")

    write_cards_parquet(cards)
    write_embeddings_parquet(embed_rows)

    info = {
        "version": 1,
        "embedding_model": EMBED_MODEL,
        "embedding_dim": EMBED_DIM,
        "num_cards": len(cards),
        "num_embeddings": len(embed_rows),
        "reused_from_prior": len(reused),
        "new_embeddings": len(cards) - len(reused),
    }
    write_build_info(info)
    print(f"[done] {info}")


if __name__ == "__main__":
    main()
