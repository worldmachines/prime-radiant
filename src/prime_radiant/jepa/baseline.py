"""Tier 0 — kNN baseline + per-channel residual report (mandatory go/no-go gate).

The dumb yardstick for the whole JEPA thread (``docs/JEPA_APPROACH.md`` Tier 0).
For each held-out card we predict each channel's embedding by *averaging the
k nearest training cards in categorical ``(era, phase, machine_type)`` space*
and measure the cosine residual to the true embedding. No model, no torch.

If the residual is low (~<0.3 cosine), categorically-similar cards already
recover the channel — a JEPA over it would have to beat this to justify
itself. If the residual is high, the channel carries little kNN-recoverable
structure at this scale (a valid, useful negative result).

Grouping space:
  * ``machine_type``         — payload field (corporeal / incorporeal)
  * ``phase``                — payload ``world_machine_phase`` (card-level)
  * ``era``                  — modal era over the card's snapshots
                               (232/234 cards are single-era, so unambiguous)
For the per-snapshot ``state_emb`` variant, ``era``/``phase`` come straight
from the snapshot row and ``machine_type`` from the parent card.

Neighbors are the k training items with smallest Hamming distance over the
one-hot of the categorical key (self excluded — leave-one-out). The residual
is cosine distance ``1 - cos(pred, true)`` between the neighbor-mean and the
true embedding.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import duckdb
import numpy as np

CHANNELS = ["semantic_emb", "state_emb", "triple_emb", "graph_emb_now", "graph_emb_causal"]
DEFAULT_DB = "data/08_reporting/prime_radiant.duckdb"
DEFAULT_REPORT = "data/08_reporting/jepa_tier0_baseline.json"
SIGNAL_THRESHOLD = 0.3  # mean cosine residual below this == kNN-recoverable structure


# --------------------------------------------------------------------------- #
# core math
# --------------------------------------------------------------------------- #
def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine distance ``1 - cos(a, b)``; 0 for a zero vector pair-safe."""
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na == 0.0 or nb == 0.0:
        return 1.0
    return 1.0 - float(np.dot(a, b) / (na * nb))


def onehot(keys: list[tuple]) -> np.ndarray:
    """One-hot encode a list of categorical tuples into a binary matrix."""
    vocab: dict[Any, int] = {}
    for key in keys:
        for field in key:
            vocab.setdefault(field, len(vocab))
    mat = np.zeros((len(keys), len(vocab)), dtype=np.float64)
    for i, key in enumerate(keys):
        for field in key:
            mat[i, vocab[field]] = 1.0
    return mat


def knn_residuals(
    embeddings: np.ndarray,
    cat_feats: np.ndarray,
    k: int = 5,
) -> np.ndarray:
    """Leave-one-out per-item cosine residual of the k-nearest-neighbour mean.

    Neighbours are ranked by Hamming distance over ``cat_feats`` (the one-hot
    categorical key); the held-out item itself is always excluded. Returns a
    1-D array of per-item residuals (length == n items).
    """
    n = len(embeddings)
    # Hamming distance == number of differing one-hot slots == ||a-b||^2 for
    # binary vectors. Pairwise via the binary expansion.
    sq = (cat_feats**2).sum(axis=1)
    dist = sq[:, None] + sq[None, :] - 2.0 * (cat_feats @ cat_feats.T)
    np.fill_diagonal(dist, np.inf)  # never pick self

    residuals = np.empty(n, dtype=np.float64)
    for i in range(n):
        # stable: ties broken by original index order (kind="stable")
        order = np.argsort(dist[i], kind="stable")[:k]
        pred = embeddings[order].mean(axis=0)
        residuals[i] = cosine_distance(pred, embeddings[i])
    return residuals


def _summary(residuals: np.ndarray) -> dict[str, Any]:
    """Mean + distribution summary for a residual array."""
    return {
        "mean": round(float(residuals.mean()), 4),
        "median": round(float(np.median(residuals)), 4),
        "std": round(float(residuals.std()), 4),
        "p25": round(float(np.percentile(residuals, 25)), 4),
        "p75": round(float(np.percentile(residuals, 75)), 4),
        "min": round(float(residuals.min()), 4),
        "max": round(float(residuals.max()), 4),
        "n": int(len(residuals)),
        "verdict": "signal" if residuals.mean() < SIGNAL_THRESHOLD else "weak",
    }


# --------------------------------------------------------------------------- #
# data loading
# --------------------------------------------------------------------------- #
def _modal_era(eras: list[str]) -> str:
    return Counter(eras).most_common(1)[0][0]


def load_card_frame(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """Load card-level embeddings + categorical key from DuckDB."""
    rows = con.execute(
        "SELECT id, payload, " + ", ".join(CHANNELS) + " FROM cards ORDER BY id"
    ).fetchall()
    snap = con.execute("SELECT card_id, era FROM snapshots").fetchall()
    eras_by_card: dict[str, list[str]] = {}
    for cid, era in snap:
        eras_by_card.setdefault(cid, []).append(era)

    ids: list[str] = []
    keys: list[tuple] = []
    embs: dict[str, list] = {ch: [] for ch in CHANNELS}
    for row in rows:
        cid, payload = row[0], json.loads(row[1])
        ids.append(cid)
        era = _modal_era(eras_by_card.get(cid, ["?"]))
        keys.append((era, payload.get("world_machine_phase"), payload.get("machine_type")))
        for j, ch in enumerate(CHANNELS):
            embs[ch].append(np.asarray(row[2 + j], dtype=np.float64))
    return {
        "ids": ids,
        "keys": keys,
        "embs": {ch: np.vstack(v) for ch, v in embs.items()},
    }


def load_snapshot_frame(con: duckdb.DuckDBPyConnection) -> dict[str, Any]:
    """Load per-snapshot ``state_emb`` + categorical key (state_emb only channel)."""
    mt = {
        cid: json.loads(p).get("machine_type")
        for cid, p in con.execute("SELECT id, payload FROM cards").fetchall()
    }
    rows = con.execute(
        "SELECT id, card_id, era, phase, state_emb FROM snapshots "
        "WHERE state_emb IS NOT NULL ORDER BY id"
    ).fetchall()
    keys = [(era, phase, mt.get(cid)) for _, cid, era, phase, _ in rows]
    embs = np.vstack([np.asarray(r[4], dtype=np.float64) for r in rows])
    return {"ids": [r[0] for r in rows], "keys": keys, "embs": embs}


# --------------------------------------------------------------------------- #
# report
# --------------------------------------------------------------------------- #
def run_baseline(db_path: str = DEFAULT_DB, k: int = 5) -> dict[str, Any]:
    """Compute the Tier 0 kNN baseline report (does not write to disk)."""
    con = duckdb.connect(db_path, read_only=True)
    try:
        cards = load_card_frame(con)
        snaps = load_snapshot_frame(con)
    finally:
        con.close()

    card_feats = onehot(cards["keys"])
    per_channel = {
        ch: _summary(knn_residuals(cards["embs"][ch], card_feats, k=k)) for ch in CHANNELS
    }
    snap_feats = onehot(snaps["keys"])
    snapshot_state = _summary(knn_residuals(snaps["embs"], snap_feats, k=k))

    n_signal = sum(1 for s in per_channel.values() if s["verdict"] == "signal")
    if n_signal == len(CHANNELS):
        overall = "signal"
    elif n_signal == 0:
        overall = "weak"
    else:
        overall = "mixed"

    return {
        "tier": 0,
        "method": "kNN baseline — neighbour-mean over categorical (era, phase, machine_type) space",
        "k": k,
        "split": "leave-one-out over cards (per-channel); leave-one-out over snapshots (state_emb per-snapshot variant)",
        "grouping_space": ["era (modal snapshot era)", "phase (world_machine_phase)", "machine_type"],
        "neighbour_metric": "Hamming distance over one-hot categorical key; self excluded",
        "residual_metric": "cosine distance (1 - cos) between neighbour-mean and true embedding",
        "signal_threshold": SIGNAL_THRESHOLD,
        "n_cards": len(cards["ids"]),
        "n_snapshots": len(snaps["ids"]),
        "per_channel": per_channel,
        "snapshot_state_emb": snapshot_state,
        "verdict": overall,
    }


def write_report(report: dict[str, Any], path: str = DEFAULT_REPORT) -> str:
    """Write the report JSON to ``path`` and return the path."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(report, indent=2) + "\n")
    return path


def main() -> None:  # pragma: no cover - thin CLI wrapper
    report = run_baseline()
    path = write_report(report)
    pc = report["per_channel"]
    summary = " ".join(
        f"{ch.replace('_emb', '')}={pc[ch]['mean']}" for ch in CHANNELS
    )
    print(f"TIER0 {summary} snap_state={report['snapshot_state_emb']['mean']}")
    print(f"verdict={report['verdict']}  ->  {path}")


if __name__ == "__main__":  # pragma: no cover
    main()
