"""Standing prophecy briefs — prime movers × tensions × era context (WS1).

Spec: ``docs/PLAN_TRUNK_AND_HEADS.md`` §6, extended by §15.1 (window block),
§15.2 (trigger sets + armed fraction) and §15.3 (integrable × loading pairing).

A brief is the prophecy head's unit of work. It is *not* a prophecy: it is the
standing question a prophecy answers, assembled deterministically from the
trunk. Per §15.3 the head answers **briefs, not coordinates** — there is no
"what happens in Poland in 2067?" entry point, by design.

Each brief is anchored on **one** prime mover (the ``prime_movers`` list keeps
the multi-mover shape §6 specifies) plus whatever tensions touch the same
machines, scoped to one era. One mover per brief is what makes a prophecy
"precisely wrong"-able rather than a vague hedge (§15.3).

Ranking (§15.3)
---------------
Integrable prime movers paired with ``loading``-phase tensions are the
cycle-crosses-threshold-triggers-event candidates, so they sort first. The
``rank`` column materializes that order — SQL row order is not a guarantee, and
the head needs the priority to survive the round trip.

Pre-augmentation behaviour
--------------------------
Today no card carries a ``## Tensions`` heading, so every brief generates from
prime movers + era context alone with an empty ``tensions`` list, an
explicitly-noted question, and a window whose ``opening_signal`` falls back to
the prime-mover threshold. The pipeline is demonstrably alive before the WS-C
batch augmentation lands, and gains tension grounding automatically after.
"""

from __future__ import annotations

from typing import Any

from .prime_movers import SeriesFit

# Era labels per the project frame (Modernity/Divergence/Liveness).
ERA_LABELS: dict[str, str] = {
    "MM": "Modernity",
    "DM": "Divergence",
    "LM": "Liveness",
}

# Deterministic tiebreak order for the dominant-phase computation.
PHASE_ORDER: tuple[str, ...] = ("dawn", "day", "dusk", "periphery_irruption")

# Horizon menus in years, per era. Slow machines get long horizons.
DEFAULT_HORIZON_OPTIONS: dict[str, list[int]] = {
    "MM": [25, 60, 150],
    "DM": [10, 30, 75],
    "LM": [5, 15, 40],
}

# §15.1 matched_intervention, derived from the tension's kind — the kind *is*
# card content, so this stays a deterministic derivation rather than a guess.
INTERVENTION_BY_KIND: dict[str, str] = {
    "zombie_load_bearing":
        "controlled decommissioning of the load-bearing zombie, with substitute "
        "provision staged before removal",
    "telos_flow_contradiction":
        "retarget the machine's telos, or reroute the contradicting flow around it",
    "coupling_divergence":
        "re-coupling investment (shared protocol or translation layer) before "
        "mutual intelligibility fails",
    "legitimacy_debt":
        "legitimacy repayment — visible restitution or an explicit renewal of consent",
    "heretic_incubation":
        "absorb or sponsor the heretics before they exit and found a rival machine",
}

DEFAULT_BRIEF_PARAMS: dict[str, Any] = {
    "max_briefs_per_era": 12,
    "ceiling_fraction": 0.85,
    "discharge_fraction": 0.1,
    "horizon_options": DEFAULT_HORIZON_OPTIONS,
}

# Ranking weights (§15.3). The integrable × loading pair dominates every other
# term combined, so no accumulation of minor bonuses can outrank it.
_SCORE_INTEGRABLE_AND_LOADING = 100.0
_SCORE_INTEGRABLE_ONLY = 50.0
_SCORE_LOADING_ONLY = 20.0
_SCORE_BY_TRAJECTORY = {
    "compounding": 10.0,
    "saturating": 5.0,
    "decaying": 3.0,
    "linear": 0.0,
}


def _dominant_phase(phases: list[str | None]) -> str | None:
    """Most frequent terminal phase; ties broken by the canonical phase order."""
    present = [p for p in phases if p]
    if not present:
        return None
    counts: dict[str, int] = {}
    for p in present:
        counts[p] = counts.get(p, 0) + 1

    def _key(item: tuple[str, int]) -> tuple[int, int, str]:
        phase, count = item
        order = PHASE_ORDER.index(phase) if phase in PHASE_ORDER else len(PHASE_ORDER)
        return (-count, order, phase)

    return sorted(counts.items(), key=_key)[0][0]


def _fmt_number(value: float) -> str:
    """Compact, locale-free number formatting so question text is stable."""
    if value == int(value):
        return str(int(value))
    return f"{value:.4g}"


def _machine_label(machine_ids: list[str], limit: int = 3) -> str:
    shown = machine_ids[:limit]
    text = ", ".join(shown)
    if len(machine_ids) > limit:
        text += f", +{len(machine_ids) - limit} more"
    return text


def _counterfactual_discriminator(
    var: str,
    trajectory_class: str,
    in_era_machines: list[str],
    all_fits: list[SeriesFit],
) -> str | None:
    """A control group drawn from the corpus itself.

    Machines carrying the *same* variable on a *different* trajectory are the
    natural comparison set: if the consequent lands for the brief's machines but
    also for the controls, the mover was not what moved it. Returns ``None`` when
    the corpus offers no control group, rather than inventing one.
    """
    controls = sorted(
        {
            f.machine_id
            for f in all_fits
            if f.var == var
            and f.fit.trajectory_class != trajectory_class
            and f.machine_id not in in_era_machines
        }
    )
    if not controls:
        return None
    return (
        f"compare the outcome against machines carrying {var} on a different "
        f"trajectory ({_machine_label(controls)}); a change that appears in both "
        f"groups was not driven by {var} in {_machine_label(in_era_machines)}"
    )


def build_briefs(
    prime_mover_rows: list[dict[str, Any]],
    fits: list[SeriesFit],
    tension_rows: list[dict[str, Any]],
    *,
    params: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Assemble standing prophecy briefs. Deterministic, ordered by ``rank``."""
    cfg = {**DEFAULT_BRIEF_PARAMS, **(params or {})}
    horizons = cfg.get("horizon_options") or DEFAULT_HORIZON_OPTIONS
    ceiling_fraction = float(cfg.get("ceiling_fraction", 0.85))
    discharge_fraction = float(cfg.get("discharge_fraction", 0.1))
    max_per_era = int(cfg.get("max_briefs_per_era", 12))

    pm_by_key = {(r["var"], r["trajectory_class"]): r for r in prime_mover_rows}

    # (var, class, era) -> fits terminating in that era.
    by_key_era: dict[tuple[str, str, str], list[SeriesFit]] = {}
    for f in fits:
        era = f.terminal_era
        if not era:
            continue
        by_key_era.setdefault((f.var, f.fit.trajectory_class, era), []).append(f)

    # machine id -> tensions touching it.
    tensions_by_machine: dict[str, list[dict[str, Any]]] = {}
    for t in tension_rows or []:
        for machine in t.get("machines") or []:
            tensions_by_machine.setdefault(machine, []).append(t)

    candidates: list[tuple[str, float, dict[str, Any]]] = []

    for (var, cls, era) in sorted(by_key_era):
        pm = pm_by_key.get((var, cls))
        if pm is None:  # pragma: no cover — aggregation covers every fit
            continue
        members = by_key_era[(var, cls, era)]
        machine_ids = sorted({m.machine_id for m in members})
        integrable = bool(pm.get("integrable"))
        limit_estimate = pm.get("limit_estimate")
        confidence = float(pm.get("confidence") or 0.0)

        matched: list[dict[str, Any]] = []
        seen_tids: set[str] = set()
        for machine in machine_ids:
            for t in tensions_by_machine.get(machine, []):
                if t["id"] not in seen_tids:
                    seen_tids.add(t["id"])
                    matched.append(t)
        matched.sort(key=lambda t: t["id"])
        loading = [t for t in matched if t.get("phase") == "loading"]

        era_phase = f"{era}:{_dominant_phase([m.terminal_phase for m in members]) or 'na'}"

        # --- §15.2 trigger conditions ------------------------------------ #
        triggers: list[dict[str, Any]] = []
        for t in matched:
            if t.get("rupture_signal"):
                triggers.append({
                    "condition": t["rupture_signal"],
                    "kind": "rupture_signal",
                    "source": t["id"],
                    "currently_armed": None,
                })
        threshold_text: str | None = None
        if limit_estimate is not None:
            threshold = round(float(limit_estimate) * ceiling_fraction, 6)
            threshold_text = (
                f"{var} reaches {_fmt_number(threshold)} "
                f"({_fmt_number(ceiling_fraction * 100)}% of its declared bound "
                f"{_fmt_number(float(limit_estimate))}) in at least one of "
                f"{_machine_label(machine_ids)}"
            )
            triggers.append({
                "condition": threshold_text,
                "kind": "prime_mover_threshold",
                "source": pm["id"],
                "currently_armed": None,
            })
        if integrable:
            triggers.append({
                "condition": (
                    f"{var} discharges — a decline of at least "
                    f"{_fmt_number(discharge_fraction * 100)}% of its range within "
                    f"one snapshot interval, after a period of accumulation"
                ),
                "kind": "integrable_discharge",
                "source": pm["id"],
                "currently_armed": None,
            })

        # `currently_armed` is unknowable at trunk level today — WS2 salience and
        # the WS3 intake updater will wire it. Everything is None, so the armed
        # fraction is 0.0 by construction rather than by assumption.
        armed = sum(1 for t in triggers if t.get("currently_armed") is True)
        armed_fraction = round(armed / len(triggers), 4) if triggers else 0.0

        # --- §15.1 window block ------------------------------------------ #
        opening_tension = next(
            (t for t in matched if t.get("rupture_signal")), None
        )
        if opening_tension is not None:
            opening_signal = opening_tension["rupture_signal"]
            opening_source = "tension_rupture_signal"
        elif threshold_text is not None:
            opening_signal = threshold_text
            opening_source = "prime_mover_threshold"
        else:
            opening_signal = None
            opening_source = None

        matched_intervention = None
        for t in (loading or matched):
            candidate = INTERVENTION_BY_KIND.get(t.get("kind") or "")
            if candidate:
                matched_intervention = candidate
                break

        if limit_estimate is not None:
            closing_condition = (
                f"{var} reaches its declared bound "
                f"{_fmt_number(float(limit_estimate))} and the trajectory "
                f"re-normalizes to a plateau"
            )
        elif matched:
            closing_condition = (
                "the paired tension resolves (phase → resolved) and the system "
                "re-absorbs the perturbation"
            )
        else:
            closing_condition = None

        window = {
            "opening_signal": opening_signal,
            "opening_signal_source": opening_source,
            "matched_intervention": matched_intervention,
            "closing_condition": closing_condition,
            "counterfactual_discriminator": _counterfactual_discriminator(
                var, cls, machine_ids, fits
            ),
        }

        # --- question (Rao's closing move) -------------------------------- #
        era_label = ERA_LABELS.get(era, era)
        limit_clause = (
            f", against a declared bound of {_fmt_number(float(limit_estimate))}"
            if limit_estimate is not None else ""
        )
        integrable_clause = (
            " It is integrable: it accumulates and must eventually discharge or "
            "saturate."
            if integrable else ""
        )
        if matched:
            tension_clause = (
                f" It is paired with {len(matched)} tension(s)"
                + (f", {len(loading)} of them loading" if loading else "")
                + f": {matched[0]['claim']}"
            )
        else:
            tension_clause = (
                " No '## Tensions' heading is parsed for these machines yet (the "
                "corpus predates the WS-C augmentation), so this brief stands on "
                "the prime mover and era context alone."
            )
        question = (
            f"In the {era_label} era ({era_phase}), {var} is {cls} across "
            f"{len(machine_ids)} machine(s) — {_machine_label(machine_ids)}"
            f"{limit_clause}.{integrable_clause}{tension_clause} "
            "What proper prophecies are suggested by this trend?"
        )

        # --- ranking score (§15.3) ---------------------------------------- #
        if integrable and loading:
            score = _SCORE_INTEGRABLE_AND_LOADING
        elif integrable:
            score = _SCORE_INTEGRABLE_ONLY
        elif loading:
            score = _SCORE_LOADING_ONLY
        else:
            score = 0.0
        score += _SCORE_BY_TRAJECTORY.get(cls, 0.0)
        score += confidence
        score += min(len(machine_ids), 10) * 0.1

        brief = {
            "id": f"brief:{era}:{var}:{cls}",
            "prime_movers": [pm["id"]],
            "tensions": [t["id"] for t in matched],
            "era_phase": era_phase,
            "horizon_options": list(horizons.get(era, [])),
            "question": question,
            "window": window,
            "trigger_conditions": triggers,
            "armed_fraction": armed_fraction,
        }
        candidates.append((era, round(score, 6), brief))

    # Cap per era, then assign a global rank. Sort key is (-score, id) so ties
    # break deterministically on the id.
    by_era: dict[str, list[tuple[float, dict[str, Any]]]] = {}
    for era, score, brief in candidates:
        by_era.setdefault(era, []).append((score, brief))

    kept: list[tuple[float, dict[str, Any]]] = []
    for era in sorted(by_era):
        ranked = sorted(by_era[era], key=lambda sb: (-sb[0], sb[1]["id"]))
        kept.extend(ranked[:max_per_era])

    kept.sort(key=lambda sb: (-sb[0], sb[1]["id"]))
    out: list[dict[str, Any]] = []
    for i, (_score, brief) in enumerate(kept, start=1):
        brief["rank"] = i
        out.append(brief)
    return out


__all__ = [
    "DEFAULT_BRIEF_PARAMS",
    "DEFAULT_HORIZON_OPTIONS",
    "ERA_LABELS",
    "INTERVENTION_BY_KIND",
    "build_briefs",
]
