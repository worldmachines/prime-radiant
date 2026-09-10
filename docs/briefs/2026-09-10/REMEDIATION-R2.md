# Remediation R2 — judgement edits over cards (user-approved 2026-09-10)

Runs AFTER R1 has merged. Covers items 3–6 of `docs/HANDOFF_2026-09-10.md` §"The remediation
session". You are an Opus supervisor in REMEDIATE mode: you dispatch Sonnet sub-subagents
(Agent tool, `model: sonnet`, ≤2 concurrent) for card edits, one card or one tight cluster each,
and you gate + commit. Read first: `CLAUDE.md`; `COMMON.md` §3/§6 (scratch `r2/`); the REMEDIATE
section of `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` (the 3.l edit-task precedent:
surgical edits, every other byte preserved); `docs/DATA_DICTIONARY.md` entries for
`marginal_benefit_of_complexity`; guide §B.3.2 (`relation_direction`) and the `parasitic_extraction`
definition; `docs/PROVENANCE.md` §6/§7; R1's report (in its merge commit message / handoff).

Each Sonnet dispatch must include: the exact card path, the exact fields/paragraphs it may touch,
the definition it is enforcing (quoted), the round-trip command, and "preserve every other byte".
Commit per item; full suite + `gate_cards.py --all` + `snapshot_sources.py --verify <ids>` green.

1. **§9.5 `marginal_benefit_of_complexity` zero-centred** — 24 entries / 7 cards. Define the scale
   in the dictionary entry (you may edit that one entry): signed, `signed_score`, −1..+1, 0 = returns
   flat, negative = diminishing. Each Sonnet editor reads the card's prose and `note` and rewrites
   the value + `note`; never a blind transform.
2. **`parasitic_extraction` prose pass** — for every coupling of that kind carrying a
   `relation_direction`, an editor checks the coupling's `description`/rationale prose agrees with
   the field's direction (the field is authoritative, v0.2) and rewrites the prose where inverted.
   Report the count inverted vs already-consistent.
3. **19 indeterminate directions + 17 dangling `target_id`s** — get the list from
   `scripts/backfill_coupling_direction.py` (dry run prints them). For each dangling target: re-point
   to the on-disk card that was plainly meant (use `gate_cards.py --targets`), or convert to a
   `DECLINED COUPLINGS` prose note per guide §B.3.1 — never delete silently. Then set the direction.
4. **Citation leftovers**: name `General Register Office` for the 7 citations and pin them with
   `pin_wikipedia_citations.py --near-miss`-style run (the orchestrator confirms the title: it is the
   UK GRO article); re-author the `Joseph Bazalgette (eng. history synthesis)` citation to the real
   source it stands on; review the 3 `Aquaculture` pins (keep or move to an FAO source); add a
   `notes` line to the 4 honestly-unpinnable sources recording command + status.
5. **R1's declined-edge list** — author the edges now that the kinds exist (hawala → post-Nixon
   fiat; the 3.v `parallel_class` twins), each with a valid window and direction.

Report: per item counts, cards touched, anything you refused to change and why.
