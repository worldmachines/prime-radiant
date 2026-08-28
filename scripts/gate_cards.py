#!/usr/bin/env python
"""Card sub-batch gate. Usage: uv run python scripts/gate_cards.py card-id [card-id ...]

Promoted from the session-3.v root-level `gate_3v.py` on 2026-08-27; the checks are
unchanged. Pass bare card ids (no path, no .yaml). NOTE: zsh does not word-split an
unquoted $VAR, so pass ids as explicit separate arguments.

KNOWN LIMITATION -- read before trusting a failure:
  The empty-window scan (check 3) applies the concurrent-interaction rule to EVERY
  coupling kind. It has NO exemption for the inheritance / succession / descent /
  template family, whose window marks the moment of inheriting rather than a period of
  co-liveness and may legitimately postdate the target's end (guide §B.3.1, and the
  family-(2) block above `class Coupling` in src/prime_radiant/schema.py -- including the
  name-invisible kinds `modeled_on`, `tool_set_evolution_of`, `instance_of`). Run
  corpus-wide, this gate therefore reports the ~143 legitimate inheritance-family edges
  as hard EMPTY WINDOW failures. Triage every such hit against the kind before acting on
  it. Adding the exemption belongs to the CI workstream in
  docs/PLAN_PROVENANCE_AND_GRAPH.md, not to an ad-hoc edit here.

Checks per card:
  1. Pydantic round-trip (Machine(**yaml))
  2. §8.1 arrow-of-time BOTH directions (coupling t_from >= both endpoints' t_active_start)
  3. Empty-window scan, TWO-SIDED: t_from must be <= the target's t_active_end AND <=
     the source card's own t_active_end (nulls treated as open). See KNOWN LIMITATION.
  4. §12.1.6 both directions (cross_era target parent_machine must differ; intra-era
     coupling target parent_machine must match)
  5. cross-era kind + path_type present
  6. §B.3 density: DM >= 1 cross-era, LM >= 3 cross-era
  7. motor/regime era rules
  8. Tensions heading grammar (2-4 entries, closed kind enum, all 5 fields)
  9. DISTINCT FROM banner in description
 10. dangling target ids (soft)
Then validate_card_collection over the whole corpus.
"""
import glob
import os
import re
import sys

import warnings

import yaml

warnings.filterwarnings('ignore')

from prime_radiant.schema import Machine
from prime_radiant.validators import validate_card_collection

CARDS = "data/01_raw/cards"
TENSION_KINDS = {
    "zombie_load_bearing",
    "telos_flow_contradiction",
    "coupling_divergence",
    "legitimacy_debt",
    "heretic_incubation",
}

hard: list[str] = []
soft: list[str] = []


def load_all() -> dict[str, Machine]:
    out = {}
    for p in sorted(glob.glob(f"{CARDS}/*.yaml")):
        raw = yaml.safe_load(open(p))
        m = Machine(**raw)
        out[m.id] = m
    return out


def start(m: Machine):
    return m.t_active_start


def end(m: Machine):
    return m.t_active_end


def check_tensions(cid: str, desc: str):
    if "## Tensions" not in desc:
        hard.append(f"{cid}: no '## Tensions' heading")
        return
    body = desc.split("## Tensions", 1)[1]
    entries = re.findall(r"^\s*-\s*kind:\s*(\S+)", body, re.M)
    if not (2 <= len(entries) <= 4):
        hard.append(f"{cid}: Tensions has {len(entries)} entries (want 2-4)")
    for k in entries:
        if k.strip() not in TENSION_KINDS:
            hard.append(f"{cid}: bad tension kind '{k}'")
    for field in ("counterparty:", "claim:", "rupture_signal:", "phase:"):
        n = len(re.findall(rf"^\s*{re.escape(field)}", body, re.M))
        if n < len(entries):
            hard.append(f"{cid}: Tensions missing '{field}' ({n} of {len(entries)})")
    for ph in re.findall(r"^\s*phase:\s*(\S+)", body, re.M):
        if ph.strip() not in {"latent", "loading", "rupturing", "resolved"}:
            hard.append(f"{cid}: bad tension phase '{ph}'")


def main(targets: list[str]):
    index = load_all()
    print(f"corpus: {len(index)} cards")

    for cid_short in targets:
        path = f"{CARDS}/{cid_short}.yaml"
        if not os.path.exists(path):
            hard.append(f"{cid_short}: FILE MISSING")
            continue
        raw = yaml.safe_load(open(path))
        try:
            m = Machine(**raw)
        except Exception as e:  # noqa: BLE001
            hard.append(f"{cid_short}: round-trip FAIL {e}")
            continue
        cid = m.id
        print(f"  OK round-trip {cid}")

        # era rules
        pm = str(m.parent_machine)
        if pm == "LM" and m.motor is not None:
            hard.append(f"{cid}: LM card must have motor=null (got {m.motor})")
        if pm == "MM" and m.motor is not None and str(m.motor) != "pull":
            soft.append(f"{cid}: MM motor={m.motor} (usual is pull)")

        # tensions + banner
        check_tensions(cid, m.description or "")
        if "DISTINCT FROM" not in (m.description or ""):
            hard.append(f"{cid}: missing DISTINCT FROM banner")

        # intra-era couplings
        for c in m.couplings or []:
            t = index.get(c.target_id)
            if t is None:
                soft.append(f"{cid}: dangling coupling target {c.target_id}")
                continue
            if str(t.parent_machine) != pm:
                hard.append(
                    f"{cid}: intra-era coupling to {c.target_id} "
                    f"(parent {t.parent_machine} != {pm}) -> must be cross_era"
                )
            tf = getattr(c, "t_from", None)
            if tf is not None:
                if start(m) is not None and tf < start(m):
                    hard.append(f"{cid}: §8.1 coupling t_from {tf} < own start {start(m)}")
                if start(t) is not None and tf < start(t):
                    hard.append(
                        f"{cid}: §8.1 coupling t_from {tf} < target {c.target_id} start {start(t)}"
                    )
                if end(t) is not None and tf > end(t):
                    hard.append(
                        f"{cid}: EMPTY WINDOW coupling t_from {tf} > target {c.target_id} end {end(t)}"
                    )
                if end(m) is not None and tf > end(m):
                    hard.append(
                        f"{cid}: EMPTY WINDOW coupling t_from {tf} > OWN t_active_end {end(m)} "
                        f"(target {c.target_id} starts {start(t)})"
                    )

        # cross-era couplings
        cec = m.cross_era_couplings or []

        # Empty-list justification check (added 2026-08-27, after the Grand Canal card).
        # cross_era_couplings: [] is legal for an MM card, so nothing here trips on it --
        # but that card justified its empty list by asserting in `description` that NO
        # eligible target existed, which was false (six were eligible). The gate cannot
        # read prose; it CAN compute whether eligible targets exist and make the author
        # justify per-candidate instead of by blanket arithmetic claim.
        if not cec:
            eligible = []
            for t in index.values():
                if t.id == m.id or str(t.parent_machine) == pm:
                    continue
                lo_candidates = [x for x in (start(m), start(t)) if x is not None]
                if not lo_candidates:
                    continue
                lo = max(lo_candidates)
                his = [x for x in (end(m), end(t)) if x is not None]
                hi = min(his) if his else None
                if hi is None or lo <= hi:
                    eligible.append(t.id)
            if eligible:
                shown = ", ".join(sorted(eligible)[:6])
                more = f" (+{len(eligible) - 6} more)" if len(eligible) > 6 else ""
                soft.append(
                    f"{cid}: cross_era_couplings is EMPTY but {len(eligible)} target(s) are "
                    f"arithmetically eligible -- {shown}{more}. Legal for MM, but the card "
                    f"must justify the empty list per-candidate in a DECLINED CROSS-ERA "
                    f"COUPLINGS paragraph, NOT by claiming no window exists."
                )
        for c in cec:
            if not c.kind:
                hard.append(f"{cid}: cross-era coupling to {c.target_id} missing kind")
            if not c.path_type:
                hard.append(f"{cid}: cross-era coupling to {c.target_id} missing path_type")
            t = index.get(c.target_id)
            if t is None:
                soft.append(f"{cid}: dangling cross-era target {c.target_id}")
                continue
            if str(t.parent_machine) == pm:
                hard.append(
                    f"{cid}: §12.1.6 cross-era coupling to {c.target_id} SAME parent {pm}"
                )
            tw = c.temporal_window
            if tw and tw[0] is not None:
                t0 = tw[0]
                if start(m) is not None and t0 < start(m):
                    hard.append(f"{cid}: §8.1 cross-era window {t0} < own start {start(m)}")
                if start(t) is not None and t0 < start(t):
                    hard.append(
                        f"{cid}: §8.1 cross-era window {t0} < target {c.target_id} start {start(t)}"
                    )
                if end(t) is not None and t0 > end(t):
                    hard.append(
                        f"{cid}: EMPTY WINDOW cross-era {t0} > target {c.target_id} end {end(t)}"
                    )
                if end(m) is not None and t0 > end(m):
                    hard.append(
                        f"{cid}: EMPTY WINDOW cross-era {t0} > OWN t_active_end {end(m)} "
                        f"(target {c.target_id} starts {start(t)})"
                    )
            if c.confidence is not None and c.confidence < 0.5:
                flag = str(c.canon_flag)
                if "EXTRAP" not in flag:
                    hard.append(f"{cid}: cross-era conf<0.5 but canon_flag={flag}")

        onmm = sum(
            1
            for c in cec
            if index.get(c.target_id) and str(index[c.target_id].parent_machine) == "MM"
        )
        if pm == "DM" and onmm < 1:
            hard.append(f"{cid}: DM card needs >=1 on-disk cross-era coupling to MM (has {onmm})")
        ondisk = sum(1 for c in cec if index.get(c.target_id))
        if pm == "LM" and ondisk < 3:
            hard.append(f"{cid}: LM card needs >=3 on-disk cross-era couplings (has {ondisk})")

        # snapshots
        for s in m.phase_snapshots or []:
            yr = s.year_range
            if yr and end(m) is not None and yr[1] is not None and yr[1] > end(m):
                hard.append(f"{cid}: snapshot year_range end {yr[1]} > t_active_end {end(m)}")

    print("\n--- validate_card_collection over whole corpus ---")
    try:
        validate_card_collection(list(index.values()))
        print("PASS")
    except Exception as e:  # noqa: BLE001
        hard.append(f"validate_card_collection: {e}")
        print("FAIL")

    print(f"\nHARD ({len(hard)}):")
    for h in hard:
        print("  X", h)
    print(f"\nSOFT ({len(soft)}):")
    for s2 in soft:
        print("  ~", s2)
    sys.exit(1 if hard else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
