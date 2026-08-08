"""Prime movers — trajectory classification over the state-variable registry.

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §6 (WS1) and §15.3 (the ``integrable`` flag).

Sweeps the canonical state-variable registry across every card's
``phase_snapshots``, fits one trajectory per **(machine, variable)** pair, and
classifies it ``compounding | linear | saturating | decaying``. Rows are then
aggregated to one per **(variable, trajectory_class)** so the shipped table has
the ``var`` + ``machine_ids[]`` shape §6 specifies.

This is the "memory bandwidth" scan: Moore's-law-shaped variables are the
prophecy launch pads, and §15.3's ``integrable`` flag marks the subset whose
accumulation must eventually discharge or saturate.

Determinism
-----------
Everything here is closed-form arithmetic over sorted inputs — no RNG, no model
call, no iteration order dependence. Identical snapshots in → identical rows out.

The classifier decision rule
----------------------------
Snapshots per card are few (the corpus runs 2–5, and a given variable appears in
2–3 of them), so curve fitting proper would be false precision. The rule is a
deterministic cascade over the sorted series, and every branch records *which*
branch fired in ``TrajectoryFit.rule`` for audit:

Let the series be points ``(t_i, v_i)`` sorted by time, ``net = v_last - v_first``,
``scale`` = the declared normalization range width (or the largest ``|v|`` when
no range is declared), and ``flat = flat_fraction * scale``.

1. ``n < 2`` after de-duplication, or a zero time span → **not fitted** (recorded
   as a skip with a reason; a single observation is a level, not a trajectory).
2. ``net < -flat`` → **decaying**.
3. ``|net| <= flat`` → **saturating** if the series sits at/above the ceiling
   (``ceiling_fraction`` of the declared range), else **linear**. A flat series
   is a zero-slope line; flatness *at the ceiling* is a plateau, which is what
   saturation means.
4. ``net > flat`` (rising):

   a. **Ceiling test** — if a limit is declared and ``v_last`` is at or above
      ``ceiling_fraction`` of it → **saturating**. The declared bound outranks
      curvature: a variable pinned near its stated maximum cannot compound.
   b. ``n >= 3`` — **curvature test**. Compare the mean slope of the second half
      of the series against the first half (split at ``n // 2``):
      ratio ``>= accel_ratio`` → **compounding**; ``<= decel_ratio`` →
      **saturating**; otherwise → **linear**. Early-decline-then-rise is
      acceleration (**compounding**); rise-then-decline is roll-off
      (**saturating**).
   c. ``n == 2`` — curvature is *unobservable* with two points. The fallback is a
      deliberately conservative doubling proxy: **compounding** only if the value
      at least doubles (``n2_compounding_ratio``) across the interval, else
      **linear**. Two-point series are additionally down-weighted in
      ``confidence``, so a proxy-driven call never looks as strong as a measured
      one.

All thresholds live in ``conf/base/parameters_ledger.yml``.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from typing import Any, Iterable

from prime_radiant.schema import (
    CANONICAL_STATE_VARIABLE_NAMES,
    STATE_VAR_ALIAS_MAP,
)

from .registry import is_integrable

TRAJECTORY_CLASSES = ("compounding", "linear", "saturating", "decaying")

# Defaults mirror conf/base/parameters_ledger.yml; kept here so the module is
# usable (and testable) without a Kedro session.
DEFAULT_THRESHOLDS: dict[str, float] = {
    "flat_fraction": 0.02,
    "ceiling_fraction": 0.85,
    "accel_ratio": 1.25,
    "decel_ratio": 0.75,
    "n2_compounding_ratio": 2.0,
    "default_point_confidence": 0.5,
}

# Confidence multiplier by number of usable points. Two-point series carry the
# doubling proxy rather than measured curvature, so they are discounted hardest.
POINT_COUNT_CONFIDENCE: dict[int, float] = {2: 0.6, 3: 0.8, 4: 0.9}
POINT_COUNT_CONFIDENCE_MAX = 1.0


@dataclass(frozen=True)
class SeriesPoint:
    """One observation of one variable inside one snapshot."""

    year: float
    value: float
    era: str | None = None
    phase: str | None = None
    snapshot_id: str | None = None
    confidence: float | None = None
    normalization_range: tuple[float, float] | None = None


@dataclass(frozen=True)
class TrajectoryFit:
    """The classification of one (machine, variable) series."""

    trajectory_class: str
    rule: str
    n_points: int
    net: float
    span: float
    doubling_estimate: float | None
    limit_estimate: float | None
    confidence: float


@dataclass(frozen=True)
class SeriesFit:
    """A fitted series plus the context briefs need (era/phase of its live end)."""

    machine_id: str
    var: str
    fit: TrajectoryFit
    terminal_era: str | None
    terminal_phase: str | None
    first_year: float
    last_year: float
    last_value: float
    integrable: bool
    eras: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SkippedSeries:
    """A (machine, variable) pair that could not be fitted, and why."""

    machine_id: str
    var: str
    reason: str
    n_points: int


# --------------------------------------------------------------------------- #
# 1. Series extraction                                                         #
# --------------------------------------------------------------------------- #


def _coerce_number(value: Any) -> float | None:
    """Numeric coercion. Booleans count (0/1); dicts, strings and None do not."""
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        f = float(value)
        return f if math.isfinite(f) else None
    return None


def _coerce_range(value: Any) -> tuple[float, float] | None:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        return None
    lo, hi = _coerce_number(value[0]), _coerce_number(value[1])
    if lo is None or hi is None or hi <= lo:
        return None
    return (lo, hi)


def _snapshot_year(row: dict[str, Any]) -> float | None:
    """Representative year for a snapshot: the midpoint of its year range.

    The midpoint (not the start) is the period's centre of mass, which is what a
    slope between two snapshots should be measured across. Falls back to whichever
    endpoint is available.
    """
    y_from, y_to = row.get("year_from"), row.get("year_to")
    a, b = _coerce_number(y_from), _coerce_number(y_to)
    if a is not None and b is not None:
        return (a + b) / 2.0
    return a if a is not None else b


def _state_variable_items(state: Any) -> Iterable[tuple[str, Any, Any, Any]]:
    """Yield ``(name, value, confidence, normalization_range)`` from a state blob.

    Handles both shapes the trunk produces:

    * the real ingest shape — the whole snapshot dict, carrying a
      ``state_variables`` list of ``{name, value, ...}`` mappings;
    * a flat ``{name: value}`` mapping (used by lightweight fixtures).
    """
    if isinstance(state, dict) and isinstance(state.get("state_variables"), list):
        for sv in state["state_variables"]:
            if isinstance(sv, dict) and isinstance(sv.get("name"), str):
                yield (
                    sv["name"],
                    sv.get("value"),
                    sv.get("confidence"),
                    sv.get("normalization_range"),
                )
        return
    if isinstance(state, dict):
        for name, value in state.items():
            if isinstance(name, str):
                yield (name, value, None, None)


def extract_series(
    snapshots: list[dict[str, Any]],
    *,
    restrict_to_registry: bool = True,
) -> dict[tuple[str, str], list[SeriesPoint]]:
    """Build ``(machine_id, var) -> [SeriesPoint, …]`` from snapshot rows.

    Applies ``STATE_VAR_ALIAS_MAP`` before the registry check so aliased names
    land on their canonical series. Non-numeric variables (``regime``,
    ``class_agency_delta``) yield no points and surface later as skips.
    """
    series: dict[tuple[str, str], list[SeriesPoint]] = {}
    for row in snapshots or []:
        card_id = row.get("card_id")
        if not card_id:
            continue
        year = _snapshot_year(row)
        if year is None:
            continue
        for name, value, conf, norm in _state_variable_items(row.get("state")):
            var = STATE_VAR_ALIAS_MAP.get(name, name)
            if restrict_to_registry and var not in CANONICAL_STATE_VARIABLE_NAMES:
                continue
            num = _coerce_number(value)
            if num is None:
                continue
            series.setdefault((card_id, var), []).append(
                SeriesPoint(
                    year=year,
                    value=num,
                    era=row.get("era"),
                    phase=row.get("phase"),
                    snapshot_id=row.get("id"),
                    confidence=_coerce_number(conf),
                    normalization_range=_coerce_range(norm),
                )
            )
    for key in series:
        series[key] = _dedupe(series[key])
    return series


def _dedupe(points: list[SeriesPoint]) -> list[SeriesPoint]:
    """Sort by year; collapse same-year observations to their mean value.

    Two snapshots of one machine can share a midpoint year. Averaging keeps the
    series a function of time without discarding evidence, and the sort key
    breaks remaining ties on ``snapshot_id`` so ordering is total and stable.
    """
    ordered = sorted(points, key=lambda p: (p.year, p.snapshot_id or ""))
    out: list[SeriesPoint] = []
    i = 0
    while i < len(ordered):
        j = i
        while j + 1 < len(ordered) and ordered[j + 1].year == ordered[i].year:
            j += 1
        group = ordered[i : j + 1]
        if len(group) == 1:
            out.append(group[0])
        else:
            confs = [p.confidence for p in group if p.confidence is not None]
            out.append(
                SeriesPoint(
                    year=group[0].year,
                    value=statistics.fmean(p.value for p in group),
                    era=group[-1].era,
                    phase=group[-1].phase,
                    snapshot_id=group[0].snapshot_id,
                    confidence=statistics.fmean(confs) if confs else None,
                    normalization_range=group[-1].normalization_range,
                )
            )
        i = j + 1
    return out


# --------------------------------------------------------------------------- #
# 2. Classification                                                            #
# --------------------------------------------------------------------------- #


def _series_range(points: list[SeriesPoint]) -> tuple[float, float] | None:
    """The declared normalization range of the most recent point that has one."""
    for p in reversed(points):
        if p.normalization_range is not None:
            return p.normalization_range
    return None


def _limit_estimate(
    points: list[SeriesPoint], net: float
) -> float | None:
    """Card-declared limit in the direction of travel.

    ``normalization_range`` is the only place cards state a bound in structured
    form, so it is the only source used — prose is not mined, which keeps this
    deterministic and citable. A rising series is bounded above, a falling one
    below.
    """
    rng = _series_range(points)
    if rng is None:
        return None
    lo, hi = rng
    return lo if net < 0 else hi


def _confidence(points: list[SeriesPoint], thresholds: dict[str, float]) -> float:
    """Series confidence = mean declared point confidence × a point-count factor."""
    declared = [p.confidence for p in points if p.confidence is not None]
    base = (
        statistics.fmean(declared)
        if declared
        else float(thresholds["default_point_confidence"])
    )
    factor = POINT_COUNT_CONFIDENCE.get(len(points), POINT_COUNT_CONFIDENCE_MAX)
    return round(base * factor, 4)


def _doubling_estimate(points: list[SeriesPoint], span: float) -> float | None:
    """Years to double under constant proportional growth, when derivable."""
    v0, v1 = points[0].value, points[-1].value
    if v0 <= 0 or v1 <= v0 or span <= 0:
        return None
    ratio = v1 / v0
    return round(span * math.log(2.0) / math.log(ratio), 2)


def classify_trajectory(
    points: list[SeriesPoint],
    *,
    thresholds: dict[str, float] | None = None,
) -> TrajectoryFit | str:
    """Classify one series. Returns a :class:`TrajectoryFit`, or a skip reason.

    See the module docstring for the full decision rule.
    """
    th = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    pts = _dedupe(points)
    if len(pts) < 2:
        return "single_point"
    span = pts[-1].year - pts[0].year
    if span <= 0:  # pragma: no cover — defensive; dedupe leaves years distinct
        return "zero_time_span"

    v_first, v_last = pts[0].value, pts[-1].value
    net = v_last - v_first

    rng = _series_range(pts)
    if rng is not None:
        lo, hi = rng
        scale = hi - lo
        ceiling = lo + float(th["ceiling_fraction"]) * (hi - lo)
    else:
        scale = max((abs(p.value) for p in pts), default=0.0) or 1.0
        ceiling = None

    flat = float(th["flat_fraction"]) * scale
    limit = _limit_estimate(pts, net)
    conf = _confidence(pts, th)

    def _fit(cls: str, rule: str, *, doubling: float | None = None) -> TrajectoryFit:
        return TrajectoryFit(
            trajectory_class=cls,
            rule=rule,
            n_points=len(pts),
            net=round(net, 6),
            span=round(span, 4),
            doubling_estimate=doubling,
            limit_estimate=limit,
            confidence=conf,
        )

    # Rule 2 — net decline.
    if net < -flat:
        return _fit("decaying", "net_decline")

    # Rule 3 — flat.
    if abs(net) <= flat:
        if ceiling is not None and v_last >= ceiling:
            return _fit("saturating", "flat_at_ceiling")
        return _fit("linear", "flat")

    # Rule 4 — rising.
    # 4a: a declared bound outranks curvature.
    if ceiling is not None and v_last >= ceiling:
        return _fit("saturating", "ceiling")

    doubling = _doubling_estimate(pts, span)

    # 4b: measured curvature.
    if len(pts) >= 3:
        m = len(pts) // 2
        first_span = pts[m].year - pts[0].year
        last_span = pts[-1].year - pts[m].year
        if first_span <= 0 or last_span <= 0:  # pragma: no cover — dedupe prevents
            return _fit("linear", "degenerate_halves")
        s_first = (pts[m].value - pts[0].value) / first_span
        s_last = (pts[-1].value - pts[m].value) / last_span
        if s_first <= 0:
            # Fell (or stalled) then rose: acceleration.
            return _fit("compounding", "recovery_acceleration", doubling=doubling)
        if s_last <= 0:
            # Rose then rolled off: the plateau shape.
            return _fit("saturating", "late_rolloff")
        ratio = s_last / s_first
        if ratio >= float(th["accel_ratio"]):
            return _fit("compounding", "curvature_accelerating", doubling=doubling)
        if ratio <= float(th["decel_ratio"]):
            return _fit("saturating", "curvature_decelerating")
        return _fit("linear", "curvature_steady")

    # 4c: two points — curvature unobservable, conservative doubling proxy.
    if v_first > 0 and (v_last / v_first) >= float(th["n2_compounding_ratio"]):
        return _fit("compounding", "two_point_doubling_proxy", doubling=doubling)
    return _fit("linear", "two_point_default")


# --------------------------------------------------------------------------- #
# 3. Fitting + aggregation                                                     #
# --------------------------------------------------------------------------- #


def fit_series(
    snapshots: list[dict[str, Any]],
    *,
    thresholds: dict[str, float] | None = None,
    restrict_to_registry: bool = True,
) -> tuple[list[SeriesFit], list[SkippedSeries]]:
    """Fit every (machine, variable) series. Returns ``(fits, skipped)``."""
    series = extract_series(snapshots, restrict_to_registry=restrict_to_registry)
    fits: list[SeriesFit] = []
    skipped: list[SkippedSeries] = []
    for (machine_id, var) in sorted(series):
        points = series[(machine_id, var)]
        result = classify_trajectory(points, thresholds=thresholds)
        if isinstance(result, str):
            skipped.append(
                SkippedSeries(
                    machine_id=machine_id, var=var, reason=result,
                    n_points=len(points),
                )
            )
            continue
        eras = tuple(dict.fromkeys(p.era for p in points if p.era))
        fits.append(
            SeriesFit(
                machine_id=machine_id,
                var=var,
                fit=result,
                terminal_era=points[-1].era,
                terminal_phase=points[-1].phase,
                first_year=points[0].year,
                last_year=points[-1].year,
                last_value=points[-1].value,
                integrable=is_integrable(var),
                eras=eras,
            )
        )
    return fits, skipped


def _median_or_none(values: list[float]) -> float | None:
    present = [v for v in values if v is not None]
    return round(statistics.median(present), 6) if present else None


def aggregate_prime_movers(fits: list[SeriesFit]) -> list[dict[str, Any]]:
    """Aggregate per-series fits into one row per ``(var, trajectory_class)``.

    ``machine_ids`` and ``sources`` are both card ids — in the current corpus a
    machine *is* a card, so the two coincide; they are kept distinct because §6
    names both and they diverge once a machine spans several cards.
    """
    grouped: dict[tuple[str, str], list[SeriesFit]] = {}
    for f in fits:
        grouped.setdefault((f.var, f.fit.trajectory_class), []).append(f)

    rows: list[dict[str, Any]] = []
    for (var, cls) in sorted(grouped):
        members = grouped[(var, cls)]
        machine_ids = sorted({m.machine_id for m in members})
        rows.append(
            {
                "id": f"pm:{var}:{cls}",
                "var": var,
                "machine_ids": machine_ids,
                "trajectory_class": cls,
                "integrable": is_integrable(var),
                "doubling_estimate": _median_or_none(
                    [m.fit.doubling_estimate for m in members]
                ),
                "limit_estimate": _median_or_none(
                    [m.fit.limit_estimate for m in members]
                ),
                "confidence": round(
                    statistics.fmean([m.fit.confidence for m in members]), 4
                ),
                "sources": machine_ids,
            }
        )
    return rows


def build_prime_movers(
    snapshots: list[dict[str, Any]],
    *,
    thresholds: dict[str, float] | None = None,
    restrict_to_registry: bool = True,
) -> tuple[list[dict[str, Any]], list[SeriesFit], list[SkippedSeries]]:
    """Convenience wrapper: snapshots → ``(rows, fits, skipped)``."""
    fits, skipped = fit_series(
        snapshots, thresholds=thresholds, restrict_to_registry=restrict_to_registry
    )
    return aggregate_prime_movers(fits), fits, skipped


__all__ = [
    "DEFAULT_THRESHOLDS",
    "TRAJECTORY_CLASSES",
    "SeriesFit",
    "SeriesPoint",
    "SkippedSeries",
    "TrajectoryFit",
    "aggregate_prime_movers",
    "build_prime_movers",
    "classify_trajectory",
    "extract_series",
    "fit_series",
]
