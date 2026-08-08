"""Embeddings pipeline: four channels per card.

See ``docs/CARD_TO_KG.md`` §9 + §12.
"""

from __future__ import annotations

from kedro.pipeline import Pipeline, node, pipeline

from . import nodes


def create_pipeline(**kwargs) -> Pipeline:
    """Create the embeddings pipeline.

    Order matters — graph_emb_* depend on populated edges, so this pipeline
    must run after ingest_cards. semantic + state + triple are parallelizable.

    ``build_corpus_digest`` (WS0, plan §4) rides along here: it needs only the
    parsed cards, makes no Cloudflare calls, and produces the trunk's
    in-context corpus summary.
    """
    return pipeline(
        [
            node(
                func=nodes.compute_semantic_emb,
                inputs="db_cards",
                outputs="semantic_emb",
                name="compute_semantic_emb",
                tags=["embed", "cloudflare"],
            ),
            node(
                func=nodes.compute_state_emb,
                inputs=["db_cards", "db_snapshots"],
                outputs="state_emb",
                name="compute_state_emb",
                tags=["embed", "deterministic"],
            ),
            node(
                func=nodes.compute_triple_emb,
                inputs="triples",
                outputs="triple_emb",
                name="compute_triple_emb",
                tags=["embed", "deterministic"],
            ),
            node(
                func=nodes.compute_graph_embs,
                inputs=["db_nodes", "db_edges", "params:ref_year"],
                outputs=["graph_emb_now", "graph_emb_causal"],
                name="compute_graph_embs",
                tags=["embed", "graph", "node2vec"],
            ),
            node(
                func=nodes.build_corpus_digest,
                inputs="db_cards",
                outputs=["corpus_digest_md", "corpus_digest_jsonl"],
                name="build_corpus_digest",
                tags=["digest", "trunk", "deterministic"],
            ),
            node(
                func=nodes.write_embeddings,
                inputs=[
                    "semantic_emb",
                    "state_emb",
                    "triple_emb",
                    "graph_emb_now",
                    "graph_emb_causal",
                    "params:db_filepath",
                ],
                outputs="embeddings_manifest",
                name="write_embeddings",
                tags=["embed", "duckdb"],
            ),
        ]
    )
