# Plan — tetlock-superforecasting research brief

**Brief**: Wave 1 — calibration discipline layer for the Prime Radiant simulator
**Branch**: agent/tetlock-superforecasting
**Date**: 2026-05-22

---

## Goal

Produce `findings.md` covering Tetlock's calibration formalism as a *discipline check* on the simulator's ensemble agents — not a substantive prior. Four load-bearing outputs:

1. Brier-scoring protocol for the PRD spike's 5 scorecard items (Venice, printing press, Ottoman, Antwerp, Spanish silver)
2. Fox/hedgehog ensemble composition rule + prompt templates
3. Calibration tracker design (pseudocode)
4. Pre-mortem/red-team protocol (pseudocode + prompt template)

---

## Sources (with reading strategy)

### Read-myself (short, on-disk or short web pages):
- [x] `/Users/aneeshsathe/Code/prime-radiant/Prime Radiant.md` — DONE
- [x] `/Users/aneeshsathe/Code/prime-radiant/2026-04-27.md` — DONE (Gap Analysis + Spike scorecard)
- [x] `/Users/aneeshsathe/Code/prime-radiant/research/README.md` — DONE
- [x] `/Users/aneeshsathe/Code/prime-radiant/research/00-world-machines-eras/findings.md` — DONE
- [x] `brief.md` — DONE
- [x] matiswiki: fox-hedgehog-distinction.md — DONE
- [x] matiswiki: heuristics-and-biases.md — DONE
- [x] matiswiki: calibrated-explanation.md — DONE
- [x] matiswiki: bayesian-statistics.md — DONE
- [x] matiswiki: probability-as-epistemology.md — DONE
- [ ] Web: Brier score / proper scoring rules (Wikipedia, short) — fetch myself
- [ ] Web: Good Judgment Open methodology — fetch myself
- [ ] Web: Metaculus methodology + Brier scoring docs — fetch myself

### Delegate to sub-subagent:
- [ ] Tetlock & Gardner, *Superforecasting* (Crown 2015) + GJP methodology papers
  - Sub-subagent output → `notes/tetlock-superforecasting-book.md`
- [ ] Good Judgment Project methodology papers (Mellers/Ungar/Tetlock 2014–15, PNAS + PoP)
  - Sub-subagent output → `notes/gjp-methodology-papers.md`

---

## Step-by-step execution

1. **Write plan.md** ← THIS FILE (DONE)
2. **Dispatch sub-subagent** for Superforecasting book + GJP papers (parallel with step 3)
3. **Fetch web sources** myself: Brier score Wikipedia, GJOpen methodology, Metaculus
4. **Write notes files** for each web source (notes/brier-score.md, notes/gj-open.md, notes/metaculus.md)
5. **Wait for sub-subagent** to complete; review notes file
6. **Read all notes files** from disk
7. **Compose findings.md** from notes only (never from context memory)
8. **Write STATUS.md**
9. **Git commit**: "Wave 1 findings (v2): tetlock-superforecasting (concepts only, no code)"

---

## Key contextual constraints from Wave 0 findings

- The PRD spike scorecard uses: Venice decline, printing press diffusion, Ottoman expansion, Antwerp rise, Spanish silver shift (all 1500→1600 CE)
- State variables to anchor probability questions against: `legibility_coverage`, `print_titles_per_capita`, `fiat_progress_credibility`, `class_agency_delta`, era `regime` field
- Ensemble composition must map onto MM-Dusk / DM-Day / LM-Dawn priority areas
- Backward simulation 1800→2025 is the validation target; 1500→1600 is the spike

---

## Budget discipline

- Sub-subagents: max 2 (book reading + GJP papers together in one agent)
- Findings.md word target: ~1800 words, hard ceiling 2300
- Notes files: 1 per source, 400–1000 words each
