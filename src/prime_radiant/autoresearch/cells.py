"""Record types for the tournament: cell → run → judge task → verdict.

Every record is a pydantic model with a stable, content-addressed hash, and
every hash is computed the same way: canonical JSON (sorted keys, no
whitespace slack) → sha256 → first 16 hex chars. That is the whole of the
harness's determinism story:

- :attr:`TournamentCell.cell_hash` — the *declarative* identity of a cell.
  Two slates that describe the same {question, head, register, grammar,
  pivot_year} produce the same cell hash.
- :attr:`CellRun.run_key` — cell hash **plus the run environment**: corpus
  manifest hash, provider/model ids, head-prompt hash, assembler + budget.
  This is the cache key for ``ask()``. Change the corpus or the model and the
  key changes; change nothing and the run is served from cache.
- :attr:`JudgeTask.judgment_key` — run key **plus the judge environment**:
  rubric id + rubric hash, judge model, replica index. This is the cache key
  for the Opus call, and the reason a calibration replica (``replica=1``)
  is a genuinely separate judgment rather than a cache hit on the first.
"""

from __future__ import annotations

import hashlib
import json
import warnings
from typing import Any, Literal, Sequence

from pydantic import BaseModel, Field

# ``register`` is the trunk's own word for a prophecy/story voice — the
# parameter name on ``trunk.api.ask`` and the key in the head registry — so
# renaming it here would put a translation layer between the harness and the
# thing it evaluates. Pydantic warns because ``ABCMeta.register`` exists on the
# model *class*; instances are unaffected, and the field must be declared in
# each class body (an inherited one resolves its default through
# ``getattr(cls, ...)``, which finds the metaclass method instead of ``None``).
# The filter matches only that exact message, so no other shadowing warning is
# ever hidden.
warnings.filterwarnings(
    "ignore",
    message=r'Field name "register" in "\w+" shadows an attribute in parent "BaseModel"',
    category=UserWarning,
)

#: Length of the hex digest kept in every ``*_key`` / ``*_hash`` field. 16 hex
#: chars = 64 bits; collision risk across a tournament is nil and the keys stay
#: readable in filenames and league tables.
HASH_CHARS = 16

CellStatus = Literal["ok", "skipped", "deferred", "error"]


def stable_hash(payload: Any) -> str:
    """Content hash of ``payload`` — canonical JSON, sha256, truncated."""
    blob = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=str
    )
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:HASH_CHARS]


def text_hash(text: str) -> str:
    """Content hash of a blob of text (prompts, rubrics)."""
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:HASH_CHARS]


class TournamentCell(BaseModel):
    """One fully-specified invocation of the trunk, before it is run.

    A cell is *declarative*: it names what to ask and how to ask it, and says
    nothing about whether the head exists, whether there is budget, or what
    the answer was. Those are the runner's business.
    """

    slate_id: str
    question: str
    head: str
    register: str | None = None
    #: Path-grammar id (plan §16.3's tournament axis), or ``None`` for the
    #: trunk's default digest assembler. ``None`` is a real arm, not an
    #: absence: "no grammar" is the control condition.
    grammar: str | None = None
    pivot_year: int | None = None
    target_year: int | None = None
    hearer: str | None = None
    #: ``hindcast`` (the pivot year is in the past and the target year's record
    #: exists) or ``open`` (no ground truth; structure is judged, not outcome).
    mode: Literal["hindcast", "open"] = "open"
    #: Question-derivation provenance: which card the subject came from.
    subject_card_id: str | None = None
    #: Post-pivot cards the judge may use as the target year's record. Never
    #: shown to the head — that would be leakage by construction.
    ground_truth_ids: list[str] = Field(default_factory=list)
    #: Corpus stamp at slate-assembly time (trunk invariant 3).
    corpus_manifest_hash: str | None = None

    @property
    def arm_id(self) -> str:
        """``head[/register][@grammar]`` — the league table's row key."""
        parts = self.head
        if self.register:
            parts += f"/{self.register}"
        parts += f"@{self.grammar or 'digest'}"
        return parts

    @property
    def cell_hash(self) -> str:
        return stable_hash(
            {
                "question": self.question,
                "head": self.head,
                "register": self.register,
                "grammar": self.grammar,
                "pivot_year": self.pivot_year,
                "target_year": self.target_year,
                "hearer": self.hearer,
                "mode": self.mode,
            }
        )

    @property
    def cell_id(self) -> str:
        return f"{self.arm_id}#{self.cell_hash}"

    def run_key(self, run_env: dict[str, Any]) -> str:
        """Cache key for this cell under a given run environment."""
        return stable_hash({"cell": self.cell_hash, "env": run_env})


class CellRun(BaseModel):
    """The outcome of putting one cell through ``ask()`` — or of not doing so.

    ``status`` is the load-bearing field:

    ``ok``
        the head ran and produced text.
    ``skipped``
        the cell could not run and that is *expected* — the head is not built
        yet, the grammar is unknown, the corpus lacks what the arm needs.
        ``skip_reason`` says which. Skips are data, not failures.
    ``deferred``
        the cell was runnable but the run budget was exhausted.
    ``error``
        the head raised. ``skip_reason`` carries the exception text.
    """

    cell: TournamentCell
    status: CellStatus = "ok"
    skip_reason: str | None = None
    run_key: str = ""
    cached: bool = False

    text: str = ""
    cited_card_ids: list[str] = Field(default_factory=list)
    sidecar: dict[str, Any] = Field(default_factory=dict)
    trace_id: str | None = None
    trace_path: str | None = None
    turn_count: int = 0
    stop_reason: str | None = None
    duration_s: float | None = None

    # --- determinism stamps ------------------------------------------------ #
    provider: str | None = None
    model: str | None = None
    corpus_manifest_hash: str | None = None
    prompt_sha256: str | None = None
    context_assembler: str | None = None
    run_env: dict[str, Any] = Field(default_factory=dict)

    @property
    def judgeable(self) -> bool:
        return self.status == "ok" and bool(self.text.strip())


class JudgeTask(BaseModel):
    """One Opus call's worth of work: a run, a rubric, and a replica index.

    ``replica`` is 0 for the tournament judgment. ``replica >= 1`` marks a
    **calibration replica** — the same run judged again so judge drift can be
    measured before any score is trusted (prophecy rubric §6; prediction
    rubric §6).
    """

    run_key: str
    cell_id: str
    arm_id: str
    replica: int = 0
    rubric_id: str
    rubric_sha256: str
    judge_model: str
    #: Everything the judge is shown, already assembled. Kept on the task so a
    #: verdict can be reproduced from the artefacts alone.
    payload: dict[str, Any] = Field(default_factory=dict)

    @property
    def judgment_key(self) -> str:
        return stable_hash(
            {
                "run": self.run_key,
                "rubric": self.rubric_id,
                "rubric_sha256": self.rubric_sha256,
                "model": self.judge_model,
                "replica": self.replica,
                "payload": self.payload,
            }
        )

    @property
    def is_calibration(self) -> bool:
        return self.replica > 0


class Verdict(BaseModel):
    """A rubric-scored judgment of one cell run."""

    judgment_key: str
    run_key: str
    cell_id: str
    arm_id: str
    head: str
    register: str | None = None
    grammar: str | None = None
    replica: int = 0
    rubric_id: str
    rubric_sha256: str
    judge_model: str

    status: CellStatus = "ok"
    skip_reason: str | None = None
    cached: bool = False
    repaired: bool = False

    #: Weighted score recomputed from ``dimensions`` by the harness (not taken
    #: on trust from the model), zeroed by any hard fail.
    score: float | None = None
    #: What the model itself reported, for drift diagnostics.
    reported_score: float | None = None
    dimensions: dict[str, float] = Field(default_factory=dict)
    hard_fails: list[str] = Field(default_factory=list)
    findings: list[str] = Field(default_factory=list)
    leakage_check: str | None = None
    summary: str | None = None

    @property
    def scored(self) -> bool:
        return self.status == "ok" and self.score is not None


def as_records(models: Sequence[BaseModel]) -> list[dict[str, Any]]:
    """JSON-ready dicts for a Kedro ``json.JSONDataset``."""
    return [m.model_dump(mode="json") for m in models]


__all__ = [
    "HASH_CHARS",
    "CellRun",
    "CellStatus",
    "JudgeTask",
    "TournamentCell",
    "Verdict",
    "as_records",
    "stable_hash",
    "text_hash",
]
