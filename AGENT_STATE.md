# AGENT_STATE — Remediation R2

**Mission**: items 1–6 of `docs/briefs/2026-09-10/REMEDIATION-R2.md` (judgement edits over cards,
post-R1). Opus supervisor, Sonnet sub-subagents for card edits, commit per item, no push/merge.

Branch: `worktree-agent-a45f31ecf190698c1`, based on main `2ca75c0`.
Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/r2/`

## DONE
- item 6 — `b8dbb1c` Medellín `machine_lifespan` comment (1 card, comment only)
- item 1 — (this commit) 24 `marginal_benefit_of_complexity` entries / 7 cards re-authored onto a
  zero-centred `[-1,+1]` `signed_score` scale, + the `DATA_DICTIONARY.md` entry that pins the scale.

## IN PROGRESS (uncommitted on disk)
- item 4 (citations), everything done, NOT yet committed:
  - GRO ×7 on `statistical-public-health-farr-1840` — `work`/`wiki_path` renamed to
    `General Register Office`, all 7 pinned (oldid 1349676354)
  - Bazalgette ×1 on `sewers-bazalgette-london-1859` — re-authored to the article
    `Joseph Bazalgette`, pinned, annotation preserved in `notes`
  - Aquaculture ×3 on `factory-fishing-fleet-class` — pins KEPT (snapshot carries both figures
    verbatim); `work` renamed to `Aquaculture`, SOFIA framing moved into `notes`.
    NOTE: this card also carries item-1 hunks. `scratchpad/r2/split_ff.py save|restore` splits them
    (item-4 lines are 375 / 1089 / 1103). Run `restore` before committing item 4.
  - 4 "unpinnable": the Science DOI 10.1126/science.aac4716 NOW PINS from a fresh Wayback capture
    (done, via `pin_url_doi_citations.py --cards post-credentialism-network-class`); the other three
    (twitch.tv, gida-global.org/care, hyperledger anoncreds-spec) got a `notes` line with command +
    exact status.
  - New snapshot files under `data/02_intermediate/source_snapshots/` must be committed too.

## NEXT
1. `split_ff.py restore`, then commit item 4 (cards + snapshot store + index.jsonl).
2. item 3 — 19 indeterminate directions (15 dangling target, 4 equal-start). See below.
3. item 5 — hawala `signal_arbitrage` edge + up to 7 `structural_homology` twins.
4. item 2 — see the finding below; likely 2 field flips + an escalation, no prose rewrites.
5. Final: `gate_cards.py --all` exit 0, `bootstrap_aliases.py` no drift, full suite with blanked
   credentials (baseline 1850 passed / 3 skipped / 1 xfailed), delete this file in the last commit.

## item 2 FINDING (triage complete, my own read of all 119 `parasitic_extraction` couplings)
~100 carry a direction AND checkable prose. **18 have prose naming the OTHER endpoint as the
extractor.** The directions were all written mechanically by `backfill_coupling_direction.py --apply`
(commit `d37767b`, decision D4) from `t_active_start` ordering, on the rule "extractor = the NEWER
machine". Of the 18:
- **2 are pure start-year artifacts** where prose + ERA order + §11.19 all agree against the field:
  `jee-iit-indian-engineering-exam-1961 -> place:mumbai-1850-2025` (its own sibling edge on the same
  card carries the opposite direction for the same substance) and
  `post-credentialism-network-class -> openai-foundation-model-lab-2015`. → flip the field.
- **16 assert OLDER-era-extracts-NEWER-era** (mostly a DM platform extracting from an LM
  commons/collective), which `parasitic_extraction`'s own definition ("newer extracts older's value
  flows") forbids in EITHER orientation. Rewriting the prose to match the field would insert false
  claims (e.g. that the Filipina OFW network extracts from the NHS). → escalate, change nothing.

## HOW TO RESUME
- Read the brief + this file. `git log --oneline 2ca75c0..HEAD` shows which items landed.
- Item-2 triage data: `scratchpad/r2/par2.json` (raw YAML block per edge) and `triage.json`
  (compact: direction, both start years, extract-sentences). Rebuild with `dump_par2.py`/`triage.py`.
- Item-3 list: `uv run python scripts/backfill_coupling_direction.py --list-indeterminate`.
- Gate: `uv run python scripts/gate_cards.py --all`; `uv run python scripts/bootstrap_aliases.py`.
