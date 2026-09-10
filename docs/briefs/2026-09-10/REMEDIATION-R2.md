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

## Addendum after R1 merged (main `0375378`, 2026-09-10)

R1's full report is in `phase-1-TODO-cards/outputs/v0.2-surfaces.md` §"Remediation R1" and the
merge commit `0375378`. What changes for you:

- **Item 1 card list is now concrete.** R1's contradiction scan found 8 `marginal_benefit_of_complexity`
  entries authored on a [0,1] scale where the dictionary says `signed_score`: aztec-chinampas,
  california-water-project, cotton-american-south, factory-fishing-fleet (×2), mesopotamian-canal,
  persian-qanat, tang-grand-canal. Start there, then sweep every other entry of that name (the brief's
  "24 entries / 7 cards" was the pre-R1 count; recount after the `note` migration — `unit` is now a
  closed `StateVariableUnit` enum and prose lives in `note`).
- **Item 3: `backfill_coupling_direction.py` dry run now reports 391 untouched, 0 would-write.** The
  19 indeterminate + 17 dangling are inside that 391; run the script with its verbose/list output to
  enumerate them, do not trust the brief's counts blindly.
- **Item 5 pairs recovered.** (a) `machine:hawala-islamic-financial-network-class` →
  `machine:central-bank-fiat-post-nixon-1971`, kind `signal_arbitrage` (family 1, asymmetric,
  active party = the arbitrageur = hawala; window must be a genuine co-liveness period). The card's
  `DECLINED CROSS-ERA COUPLING` paragraph (~line 199) becomes stale once the edge exists — rewrite it.
  (b) The "seven `parallel_class` twins" were declined in **session 3.u, not 3.v**: see
  `phase-1-TODO-cards/STATUS.md` v0.2-surfaces row dated 2026-08-11 naming 7 of 15 §1.7.g cards —
  `gaokao-chinese-college-exam-1952`, `juku-japanese-cram-school-class`,
  `nhs-uk-national-health-service-1948`, `bismarckian-pflegeversicherung-1995`,
  `cuban-medical-internationalism-class`, `singaporean-medisave-1984`,
  `indian-aanganwadi-childcare-1975`. Each card's declined-coupling prose names its intended
  cross-era twin; author each as `structural_homology` (family 2c, non-interacting, symmetric, no
  `relation_direction`, window = the span the resemblance holds over; exempt from the empty-window
  gate). If a card's prose does not name a specific target, report it rather than invent one.
- **New item 6 (small):** `medellin-cartel-pablo-escobar-1976` has `machine_lifespan: 17` but its
  YAML comment still says 25 was recorded because the schema refused lower. Fix the comment.
- **Not yours:** the 274 `class_card: true` cards without a `-class` id (per-card audit, deferred);
  `psi` / `triple_alignment_flag` (still blocked on a spec decision).
- Baseline to beat: 1850 passed / 3 skipped / 1 xfailed with credentials blanked
  (`CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY=""`); the 3rd skip is
  the real-DB JEPA test in a worktree without the derived DuckDB. `gate_cards.py --all` exit 0.
