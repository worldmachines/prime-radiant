"""Autoresearch training-data assembly pipeline (skeleton).

Implements the 6-step pipeline from docs/CARD_TO_KG.md §14.3, which reuses
the machine-proposal infrastructure to score predicted machines against
ground truth and rank prompt variants. Output lands under
``data/autoresearch/{run_id}/``.

This is a documented skeleton. Each step raises ``NotImplementedError``
until both the foundation (KG + retrieval) and ai-interfaces (CF Workers
chat-with-tools loop) branches have landed. Implementation order:

  1. foundation merges → KG tables + retrieval helpers exist
  2. ai-interfaces merges → ``cf_workers.chat_with_tools`` exists
  3. this file implements steps 1-6 against those deps

The orchestrator signature is stable; step bodies are the only thing that
fills in.
"""

from __future__ import annotations

import uuid
from typing import Any


def assemble_training_data(
    pivot_year: int,
    prompt_variants: list[str],
    k_inferences_per_variant: int,
    cf_workers_client: Any,
    weights: dict[str, float],
    run_id: str | None = None,
) -> dict[str, Any]:
    """Run the §14.3 autoresearch pipeline end-to-end.

    Parameters
    ----------
    pivot_year:
        Year ``Y`` used to split cards into pre-pivot (visible context) and
        post-pivot held-out ground truth. Held-out set = cards with
        ``t_active_start > Y`` and ``parent_machine in {DM, LM}``.
    prompt_variants:
        N candidate system prompts asking Gemma 4 to predict successor /
        emergent machines given the pre-pivot subgraph. Each variant runs
        ``k_inferences_per_variant`` times for variance control.
    k_inferences_per_variant:
        Number of samples per (prompt_variant, held-out card) pair.
    cf_workers_client:
        Configured Cloudflare Workers AI client exposing the tool-call
        chat loop (see ``prime_radiant.cf_workers``). Must support the
        construction tools so the model can emit ``request_card_draft`` /
        ``propose_machine_stub`` mid-generation.
    weights:
        Score-component weights for the aggregate, e.g.::

            {
                "semantic_similarity": 0.3,
                "structural_similarity": 0.3,
                "capability_overlap": 0.2,
                "plausibility": 0.2,
            }

        Must sum to ~1.0; not enforced here, but downstream sanity-checks
        will warn.
    run_id:
        Optional explicit id for the output directory. If None, a uuid4 is
        minted.

    Returns
    -------
    A manifest dict mirroring ``data/autoresearch/{run_id}/manifest.json``
    with at least: ``run_id``, ``pivot_year``, ``variant_count``,
    ``ground_truth_count``, ``best_variant_id``.

    Pipeline steps
    --------------
    Each step below corresponds to docs/CARD_TO_KG.md §14.3:

      1. **Hold-out selection.** Query the KG for the ground-truth set
         (``t_active_start > pivot_year`` AND ``parent_machine in {DM, LM}``)
         and the pre-pivot visible subgraph (everything else, filtered to
         the active-at-pivot window).
      2. **Prompt rendering.** Materialize each variant string with
         pre-pivot subgraph context interpolated in.
      3. **Inference batch.** For each (variant, k) pair, run the Gemma 4
         tool-call loop via ``cf_workers_client``. Collect every
         ``propose_machine_stub`` and ``request_card_draft`` the model
         emits — those are the predicted machines.
      4. **Drafter expansion.** Synchronously await each spawned drafter
         (poll ``proposals/drafts/{draft_id}.yaml``). Each held-out card
         ends up with 0..N predicted candidates.
      5. **Scoring.** For every (ground_truth, candidate) pair, compute
         semantic similarity, structural similarity, capability overlap,
         and Opus-judge plausibility. Aggregate via ``weights``.
      6. **Prompt-variant ranking.** Rank variants by mean aggregate
         score across all held-out cards. Persist top-quartile prompts to
         ``best_prompt.txt``; mutate bottom-quartile prompts via an
         LLM-edit pass and re-queue for the next ``assemble_training_data``
         run.
    """
    run_id = run_id or str(uuid.uuid4())

    # Step 1 — hold-out selection.
    _step_holdout_selection(pivot_year)

    # Step 2 — prompt rendering.
    _step_render_prompts(prompt_variants, pivot_year)

    # Step 3 — inference batch.
    _step_inference_batch(cf_workers_client, k_inferences_per_variant)

    # Step 4 — drafter expansion.
    _step_drafter_expansion()

    # Step 5 — scoring.
    _step_score_predictions(weights)

    # Step 6 — prompt-variant ranking + persistence.
    _step_rank_and_persist(run_id, pivot_year)

    return {
        "run_id": run_id,
        "pivot_year": pivot_year,
        "variant_count": len(prompt_variants),
        "ground_truth_count": 0,
        "best_variant_id": None,
    }


def _step_holdout_selection(pivot_year: int) -> None:
    raise NotImplementedError(
        "autoresearch step 1 — implement after foundation + ai-interfaces "
        "land; see docs/CARD_TO_KG.md §14.3"
    )


def _step_render_prompts(prompt_variants: list[str], pivot_year: int) -> None:
    raise NotImplementedError(
        "autoresearch step 2 — implement after foundation + ai-interfaces "
        "land; see docs/CARD_TO_KG.md §14.3"
    )


def _step_inference_batch(cf_workers_client: Any, k_inferences_per_variant: int) -> None:
    raise NotImplementedError(
        "autoresearch step 3 — implement after foundation + ai-interfaces "
        "land; see docs/CARD_TO_KG.md §14.3"
    )


def _step_drafter_expansion() -> None:
    raise NotImplementedError(
        "autoresearch step 4 — implement after foundation + ai-interfaces "
        "land; see docs/CARD_TO_KG.md §14.3"
    )


def _step_score_predictions(weights: dict[str, float]) -> None:
    raise NotImplementedError(
        "autoresearch step 5 — implement after foundation + ai-interfaces "
        "land; see docs/CARD_TO_KG.md §14.3"
    )


def _step_rank_and_persist(run_id: str, pivot_year: int) -> None:
    raise NotImplementedError(
        "autoresearch step 6 — implement after foundation + ai-interfaces "
        "land; see docs/CARD_TO_KG.md §14.3"
    )
