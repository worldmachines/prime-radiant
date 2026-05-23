# STATUS — 00-world-machines-eras

status: DONE

files_changed:
  - research/00-world-machines-eras/findings.md
  - research/00-world-machines-eras/STATUS.md

word_count: 4325

self_pass_fail:
  structure: PASS          # all 5 required headings present and non-trivial
  operational_handles: PASS  # state variables have field names, types, units, ranges (8 MM, 8 DM, 7 LM)
  worked_examples: PASS    # ≥3 mechanisms with observable signals (5 MM→DM, 4 DM→LM)
  citations_inline: PASS   # every claim carries an inline source ref
  world_machines_lens: PASS  # MM, DM, AND LM all addressed substantively; LM flagged speculative throughout
  word_budget: PASS        # 4325 words ≤ 4800

overall: PASS

blockers: none

notes: |
  - LM state variables are all flagged [CANON] or [EXTRAP] inline. Downstream agents must preserve
    these flags. Rao's 2026-27 Contraptions Book Club cycle will study LM; hold LM section loosely.
  - `regime: enum {clear, complicated, complex, chaotic}` added as required field per PRD
    Brander-augmentation (2026-04-27.md §"Methodological Augmentations"). MM = complicated,
    DM = complex, LM = chaotic-leaning. Required on every machine node.
  - `machine_lifespan` variable added as tracker for non-stationary cycle-time acceleration;
    simulator must support variable stepping resolution for LM dynamics (~300-yr projected lifespan
    may be too fast for 25-yr steps without sub-stepping).
  - Rao's full essay texts are available on-disk only as matiswiki summaries; full texts should be
    web-fetched from contraptions.venkateshrao.com for verbatim quote verification.
  - Lohse's "Shitty Castles" and "Best of All Possible Worlds" accessed via synthesis nodes only;
    Velitchkov's "Voltaire the Entrepreneur" has no direct on-disk summary.
  - The 2000-2400 row in the canonical WM table showing "Divergence" as both Dawn and Dusk may be
    a placeholder error or carry structural meaning; flagged in dawn-day-dusk-machine-typology.md.
    Downstream agents should not rely on that row as definitive.
  - Open questions 1 (DM institutions), 2 (LM motor), and 4 (pathologies) are most blocking for
    simulator design. Escalate to Turchin, Perez, and Geels research agents respectively.
  - Non-Eurocentric periodization (open question 5) flagged: non-European nodes before ~1600 should
    carry legibility_coverage uncertainty multiplier ≥2× in simulator.
