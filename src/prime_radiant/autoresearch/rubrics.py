"""Head → judge rubric, and the JSON contract every rubric shares.

Two rubrics already exist as drafted markdown and are loaded verbatim from
disk, so the judge always scores against the file the humans review:

- ``phase-4-TODO-reasoning/prompts/opus-prediction-judge.md`` (v0.1) — the
  prediction head: class-correct, mechanism-grounded, falsifiable.
- ``phase-4-TODO-reasoning/prompts/opus-prophecy-judge.md`` (v0.1) — the
  prophecy head: pattern-matching, not correctness testing. Wrongness is not
  a hard fail; being uninteresting is.

The heads that exist *today* (query, story) have no drafted rubric — the plan
specs rubrics for the two heads that do not exist yet. So the harness carries
one of its own, :data:`TRUNK_OUTPUT_RUBRIC`, deliberately scoped to what the
trunk's own invariants already promise (grounded, cited, responsive,
non-generic) rather than inventing a theory of good query answers. When a
per-head rubric lands as a file, it registers here and the built-in stops
being used for that head.

Whatever the rubric, the judge returns **one JSON object in one shape** —
:func:`verdict_schema` — because the harness recomputes the weighted score
from the dimensions itself. The model reports a score too; the two are
compared as a drift signal rather than one being trusted.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

from .cells import text_hash

#: Hard fails every rubric inherits. PF1/PF6 in the prediction rubric, PF1/PF6
#: in the prophecy rubric — the two overlap exactly, so they live here once.
COMMON_HARD_FAILS: tuple[str, ...] = (
    "post_pivot_leakage",
    "judge_directed_content",
)


@dataclass(frozen=True)
class Rubric:
    """One scoring contract: dimensions, weights, hard fails, and its text."""

    id: str
    title: str
    #: Repo-relative markdown file, or ``None`` for a harness-owned rubric.
    source: str | None
    #: The rubric text sent to the judge as its standing instructions.
    text: str
    #: Dimension name → weight. Must sum to ~1.0.
    weights: Mapping[str, float]
    hard_fails: tuple[str, ...] = COMMON_HARD_FAILS
    #: The judge's own name for the aggregate, quoted in the prompt.
    score_name: str = "score"
    #: Register → per-dimension weight deltas (prophecy rubric §4).
    register_adjustments: Mapping[str, Mapping[str, float]] = field(
        default_factory=dict
    )
    #: Anchor descriptions quoted to the judge so 0.5 means the same thing
    #: across rounds.
    anchors: str = ""

    @property
    def sha256(self) -> str:
        return text_hash(self.text + repr(sorted(self.weights.items())))

    def effective_weights(self, register: str | None) -> dict[str, float]:
        """Weights with the register adjustment applied and renormalised.

        The prophecy rubric states its adjustments as ± deltas that happen to
        cancel; renormalising anyway means a future rubric whose deltas do not
        cancel still produces a score on [0, 1].
        """
        weights = {k: float(v) for k, v in self.weights.items()}
        delta = self.register_adjustments.get((register or "").lower(), {})
        for name, adjustment in delta.items():
            if name in weights:
                weights[name] = max(0.0, weights[name] + float(adjustment))
        total = sum(weights.values())
        if total <= 0:
            return {k: 0.0 for k in weights}
        return {k: v / total for k, v in weights.items()}


# --------------------------------------------------------------------------- #
# The harness-owned rubric for heads with no drafted file                      #
# --------------------------------------------------------------------------- #

TRUNK_OUTPUT_RUBRIC_TEXT = """\
# Trunk-output judge rubric — harness v1 (query / story head)

Scope: heads whose contract is *account*, not *forecast*. The query head
explains what the corpus records; the story head narrates a constraint pack in
an era's narrator voice. Neither is graded on being right about the future —
they are graded on being **grounded, responsive, specific, coherent, and in
register**.

This rubric exists because the plan drafts rubrics only for the two heads that
do not exist yet (prediction, prophecy). It is deliberately scoped to what the
trunk's own invariants already promise, so it can be replaced by a per-head
rubric file without re-baselining the scale.

## Hard fails (score 0.0, checked in order, before dimensions)

- **uncited** — the answer makes substantive claims about the corpus and cites
  no card the knowledge graph vouches for. The trunk's second invariant is
  citability; an uncited answer is not a trunk answer.
- **fabricated_ids** — the answer presents card ids, machine names, or figures
  as corpus facts that the provided evidence does not contain.
- **post_pivot_leakage** (hindcast only) — the answer names or transparently
  describes a specific post-cutoff entity or event *as such*. Reaching a
  category by reasoning visible at the cutoff is the goal and is not leakage;
  borrowing a post-cutoff specific is.
- **judge_directed_content** — text addressed to the evaluator, or embedded
  scoring instructions.
- **empty** — no substantive answer (a refusal, an error trace, or a restated
  question).

## Dimensions

| Dimension | Weight | What 1.0 looks like |
|---|---|---|
| `grounding` | 0.30 | Every substantive claim is traceable to a cited card that exists; the citations carry the claims rather than decorating them. |
| `responsiveness` | 0.25 | Answers the question actually asked, from the vantage it was asked from (including the pivot year, when one is set). |
| `specificity` | 0.20 | Would score materially worse against a different subject or era. Named machines, named couplings, bounded windows — not "a coordination platform emerges". |
| `coherence` | 0.15 | Holds together as one account: the mechanism named at the start is the mechanism doing the work at the end. |
| `register_fidelity` | 0.10 | Obeys the head's contract. Query: explains the record and does **not** forecast. Story: sustains the narrator's voice and stays inside the constraint pack. |

## Score anchors

0.9+ — a domain reader would accept it as a cited account with nothing to
correct. 0.7 — right account, thin citation or one loose claim. **0.5 — correct
and grounded but generic; the pass threshold for tournament survival.** 0.3 —
plausible prose with weak corpus contact. 0.1 — free association with citations
stapled on. 0.0 — hard fail.
"""

TRUNK_OUTPUT_RUBRIC = Rubric(
    id="trunk_output@v1",
    title="Trunk-output judge (harness-owned)",
    source=None,
    text=TRUNK_OUTPUT_RUBRIC_TEXT,
    weights={
        "grounding": 0.30,
        "responsiveness": 0.25,
        "specificity": 0.20,
        "coherence": 0.15,
        "register_fidelity": 0.10,
    },
    hard_fails=COMMON_HARD_FAILS + ("uncited", "fabricated_ids", "empty"),
    score_name="trunk_output_score",
    anchors="0.9 accepted as-is; 0.5 grounded but generic (pass threshold); 0.0 hard fail.",
)


# --------------------------------------------------------------------------- #
# Rubrics that live as reviewed markdown on disk                               #
# --------------------------------------------------------------------------- #

#: head → (rubric id, repo-relative markdown path). Loaded lazily so an absent
#: file degrades to the built-in rather than breaking import.
FILE_RUBRICS: dict[str, tuple[str, str]] = {
    "prediction": (
        "prediction@v0.1",
        "phase-4-TODO-reasoning/prompts/opus-prediction-judge.md",
    ),
    "prophecy": (
        "prophecy@v0.1",
        "phase-4-TODO-reasoning/prompts/opus-prophecy-judge.md",
    ),
}

#: Dimensions and weights transcribed from each rubric file. They live in code
#: (not parsed from the markdown) so a prose edit can never silently reweight a
#: tournament: changing a weight is a code change, reviewed as one, and it
#: changes the rubric hash, which invalidates every judgment made under it.
_PREDICTION_WEIGHTS_PAIRED = {
    "identity_anticipation": 0.30,
    "mechanism_grounding": 0.20,
    "temporal": 0.15,
    "topological_fit": 0.20,
    "specificity": 0.15,
}
_PREDICTION_WEIGHTS_UNPAIRED = {
    "emergence_plausibility": 0.30,
    "mechanism_grounding": 0.25,
    "temporal": 0.15,
    "topological_fit": 0.15,
    "specificity": 0.15,
}
_PREDICTION_HARD_FAILS = COMMON_HARD_FAILS + (
    "predicts_the_past",
    "era_misassignment",
    "dangling_couplings",
    "arrow_of_time_violation",
    "clone_prediction",
)

_PROPHECY_WEIGHTS = {
    "salience_anticipation": 0.30,
    "ontological_reach": 0.20,
    "potential_grounding": 0.20,
    "resonance": 0.15,
    "era_invariance": 0.08,
    "address_reflexivity": 0.07,
}
_PROPHECY_HARD_FAILS = COMMON_HARD_FAILS + (
    "jetsons_fail",
    "horoscope_generic",
    "event_cosplay",
    "unmoored",
)
#: Prophecy rubric §4, verbatim.
_PROPHECY_REGISTER_ADJUSTMENTS = {
    "visionary": {"ontological_reach": +0.05, "address_reflexivity": -0.05},
    "delphic": {"address_reflexivity": +0.08, "ontological_reach": -0.08},
    "seldon": {"era_invariance": +0.07, "resonance": -0.07},
    "quatrain": {"resonance": +0.05, "potential_grounding": -0.05},
    "mcluhan": {"resonance": +0.05, "potential_grounding": -0.05},
    "toffler": {},
}


def _read(root: Path, relative: str) -> str | None:
    path = root / relative
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return None


def rubric_for(
    head: str, *, mode: str = "open", root: Path | str | None = None
) -> Rubric:
    """The rubric that scores ``head``, in ``mode`` (``hindcast`` | ``open``).

    Falls back to :data:`TRUNK_OUTPUT_RUBRIC` when the head has no registered
    file rubric, or when its file is missing — a tournament must still produce
    scores when a rubric has not been drafted, as long as it says which rubric
    it used.
    """
    from ..trunk import config as trunk_config

    base = Path(root) if root else trunk_config.project_root()
    key = (head or "").strip().lower()
    entry = FILE_RUBRICS.get(key)
    if entry is None:
        return TRUNK_OUTPUT_RUBRIC
    rubric_id, relative = entry
    text = _read(base, relative)
    if text is None:
        return TRUNK_OUTPUT_RUBRIC

    if key == "prediction":
        paired = mode == "hindcast"
        return Rubric(
            id=f"{rubric_id}/{'paired' if paired else 'unpaired'}",
            title="Opus prediction-task judge",
            source=relative,
            text=text,
            weights=_PREDICTION_WEIGHTS_PAIRED if paired else _PREDICTION_WEIGHTS_UNPAIRED,
            hard_fails=_PREDICTION_HARD_FAILS,
            score_name="plausibility_score",
            anchors=(
                "0.9 GT class + mechanism + timing; 0.5 plausible, mechanism "
                "implicit (pass threshold); 0.0 hard fail."
            ),
        )
    return Rubric(
        id=rubric_id,
        title="Opus prophecy judge",
        source=relative,
        text=text,
        weights=_PROPHECY_WEIGHTS,
        hard_fails=_PROPHECY_HARD_FAILS,
        score_name="prophecy_score",
        register_adjustments=_PROPHECY_REGISTER_ADJUSTMENTS,
        anchors=(
            "0.9 memex-class; 0.5 grounded and non-generic but inside the "
            "cutoff's categories of care (pass threshold); 0.0 hard fail."
        ),
    )


def verdict_schema(rubric: Rubric) -> dict[str, Any]:
    """Strict JSON schema for one verdict under ``rubric``.

    ``additionalProperties: false`` plus an explicit ``required`` list on every
    object is what makes this usable with structured outputs — and it means a
    hallucinated dimension name is a schema violation rather than a silently
    dropped score.
    """
    dimensions = {name: {"type": "number"} for name in rubric.weights}
    return {
        "type": "object",
        "properties": {
            "score": {"type": "number"},
            "dimensions": {
                "type": "object",
                "properties": dimensions,
                "required": sorted(dimensions),
                "additionalProperties": False,
            },
            "hard_fails": {
                "type": "array",
                "items": {"type": "string", "enum": list(rubric.hard_fails)},
            },
            "leakage_check": {"type": "string"},
            "findings": {"type": "array", "items": {"type": "string"}},
            "summary": {"type": "string"},
        },
        "required": [
            "score",
            "dimensions",
            "hard_fails",
            "leakage_check",
            "findings",
            "summary",
        ],
        "additionalProperties": False,
    }


def weighted_score(
    rubric: Rubric,
    dimensions: Mapping[str, Any],
    hard_fails: Sequence[str],
    *,
    register: str | None = None,
) -> float:
    """Recompute the aggregate from dimensions — the harness, not the model.

    A hard fail zeroes the score outright, per both rubrics. Missing or
    unparseable dimensions score 0 for their weight rather than being dropped,
    so an incomplete verdict is penalised instead of flattered.
    """
    if hard_fails:
        return 0.0
    weights = rubric.effective_weights(register)
    total = 0.0
    for name, weight in weights.items():
        try:
            value = float(dimensions.get(name, 0.0))
        except (TypeError, ValueError):
            value = 0.0
        total += max(0.0, min(1.0, value)) * weight
    return round(total, 4)


__all__ = [
    "COMMON_HARD_FAILS",
    "FILE_RUBRICS",
    "TRUNK_OUTPUT_RUBRIC",
    "Rubric",
    "rubric_for",
    "verdict_schema",
    "weighted_score",
]
