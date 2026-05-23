# STATUS — 00-world-machines-eras

status: DONE

files_changed:
  - research/00-world-machines-eras/findings.md
  - research/00-world-machines-eras/STATUS.md

word_count: 4383

self_pass_fail:
  structure: PASS          # all 5 required headings present and non-trivial
  operational_handles: PASS  # state variables have field names, types, units, ranges
  worked_examples: PASS    # ≥3 mechanisms named with observable signals (5 MM→DM, 4 DM→LM)
  citations_inline: PASS   # every claim has an inline source ref
  world_machines_lens: PASS  # MM, DM, AND LM all addressed substantively
  word_budget: PASS        # 4383 words ≤ 4800

overall: PASS

blockers: none

notes: |
  - LM state variables are all flagged CANON or EXTRAPOLATION inline; downstream agents should treat
    LM section as speculative and check against Rao's 2026-27 Contraptions Book Club cycle output
    when available.
  - Rao's "The Modernity Machine II" was accessed via summary only (full transcript not read directly);
    all claims from that essay that appear here come through the matiswiki synthesis notes.
  - Lohse's "Shitty Castles" and "Best of All Possible Worlds" were accessed via summary nodes only;
    direct text not read.
  - worldmachines.org/theory was accessed via on-disk summary (raw-notes/aneesh/summaries/worldmachines-org-theory.md)
    rather than live fetch; no reason to believe summary is stale (last_updated 2026-05-05).
  - The 2000-2400 row in the canonical WM table showing "Divergence" as both Dawn and Dusk may be
    a placeholder error in Rao's original table or may carry structural meaning; flagged in
    dawn-day-dusk-machine-typology.md. Downstream agents should not rely on that row as definitive.
  - The `standard_vocabulary_ratio` state variable is inferred from the "compression algorithm" and
    "legibility cost/yield" framings in MM III; it is not named explicitly by Rao. Treat as a
    proposed operationalization, not a direct canonical variable.
  - 10 open questions documented; questions 1-3 and 6 are most blocking for simulator design and
    should be escalated to the Turchin, Perez, and Geels research agents respectively.
