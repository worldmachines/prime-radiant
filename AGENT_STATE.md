# AGENT_STATE — session 3.aa (§1.7.j sub-batch 2 of 5, 5 cards)

## 1. Mission
Tier-1 authoring supervisor for session 3.aa: author 5 §1.7.j cards (anc-1912, viet-minh-1941,
algerian-fln-1954, cuban-26-of-july-1953, naacp-1909) via Sonnet sub-subagents, gate each, commit
per card WITH hooks, close out STATUS/PROGRESS/surfaces. No push, no merge.
Brief: `docs/briefs/2026-09-10/AUTHOR-cards-3aa.md`. Worktree base main `587b090` (corpus 437).

**SUCCESSOR NOTE**: the first 3.aa supervisor died at a session-limit 429 immediately after
orientation, before any card was written. This is supervisor #2 in the SAME worktree. Nothing was
lost — the predecessor's only artifacts were the two scratch files below, which are correct and in
use.

## 2. DONE
- `90e1926` chore(3.aa): agent state file — session start, corpus 437 (predecessor)
- `3c03f4d` chore(3.aa): agent state — successor supervisor
- **`c14411b` card 1/5 `vietnamese-viet-minh-1941`** [MM instance, 1941-1951 DEAD, 1057 lines].
  4/4 sources pinned, 17/17 spans, 3 intra + 0 cross (all 10 eligible declined by name),
  6 banners, collapse_mode UNSET. gate PASS 0 hard / 1 justified soft.
- **`dc32876` card 2/5 `african-national-congress-anc-1912`** [MM instance, 1912-live, 1448 lines].
  10/10 sources pinned, 26/26 spans, 3 intra + 2 cross, 6 banners, 4 commodity STUBs.
  gate PASS 0 hard / 0 soft. Author corrected the brief (ANC lost its majority in 2024, GNU).
- `979eae8` chore(3.aa): agent state
- **`4da9a96` card 3/5 `algerian-fln-1954`** [MM instance, 1954-live, 1508 lines].
  14/14 sources pinned, 37/37 spans, 2 intra + 2 cross, 6 banners, 3 commodity STUBs,
  `oil` used honestly. gate PASS 0 hard / 0 soft. Also landed the deferred index.jsonl.
- **`bc0ef7c` card 4/5 `cuban-26-of-july-movement-1953`** [**DM** instance, 1955-1961 DEAD,
  lifespan 6, 1177 lines]. 4/4 sources pinned, 19/19 spans, 0 intra + 4 cross (all MM),
  7 banners, collapse_mode UNSET. gate PASS 0 hard / 0 soft.
- Orientation re-done in full (brief 3.aa, briefs 3.x + 3.z, CLAUDE.md, HANDOFF_2026-09-10,
  COMMON.md §3/§6, meta-supervisor-prompt incl. Live patches, PROVENANCE, surfaces 3.x/3.y/3.z).
- Verified the predecessor's `live-patches.md` matches `meta-supervisor-prompt.md` VERBATIM.
- Pre-flight re-verified: corpus 437, none of the 5 ids on disk, `gate_cards.py --targets` green.

## 3. IN PROGRESS
- Card 5 DISPATCHED (Sonnet): `naacp-civil-rights-1909` [MM, 1909-live, litigation-as-throughput].
  Nothing committed for it. If this agent dies now, check `data/01_raw/cards/` for partial YAML -
  gate whatever is there and either finish it with a fresh author told to preserve every good
  byte, or re-dispatch.
- **KNOWN RACE**: `data/02_intermediate/source_snapshots/index.jsonl` is appended by a running
  Sonnet author and races the `cards-gate` pre-commit hook ("files were modified by this hook").
  Fix: retry the commit (lands within 1-2 attempts), or stage index.jsonl in a commit made while
  NO author is running. **Never use `-n` / `--no-verify`.**
- Baseline suite line to meet at close-out: **1850 passed / 3 skipped / 1 xfailed** (never lower).

## 4. NEXT (in order)
1. Gate + commit naacp-civil-rights-1909.
2. Full suite credentials-blanked:
   `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest -q`
   (timeout >= 400 s).
3. Close-out commit: `phase-1-TODO-cards/STATUS.md` §1.7.j 5/22 -> **10/22** (corpus 437 -> 442),
   `research/PROGRESS.md` 3.aa row, `phase-1-TODO-cards/outputs/v0.2-surfaces.md` batch-3.aa
   section; DELETE this file in that commit.

## 4b. SURFACES ALREADY COLLECTED (for the batch-3.aa section - do not lose these)
- **`Commodity` gap, FIFTH consecutive session (3.w/3.x/3.y/3.z/3.aa)**, and 3.aa adds a THIRD
  distinct shape: 3.w-3.y wanted a *good* (narcotics, materiel, ivory), 3.z wanted a *person*,
  and naacp wants a *juridical artefact* (a case / claim / precedent). ~15 STUBs across the five
  cards: anc 4, viet-minh (human-flow + materiel), fln 3, m-26-7 3.
- **`collapse_mode` has no success-termination / merger-at-strength member — THIRD and FOURTH
  cards to hit it**: viet-minh (merged into Mat tran Lien Viet 1951) and m-26-7 (merged into ORI
  1961) both left the field UNSET with the reason in prose. 3.z's underground-railroad-1830 was
  the first. This is the cheapest fix on the board (one enum member, no migration).
- **NEW vocabulary gap (m-26-7)**: no `CrossEraCouplingKind` means "attacks / destroys the output
  of". A real M-26-7 sugar-plantation sabotage mechanism against
  `sugar-cane-caribbean-plantation-class` was DECLINED for want of it.
- **The line budget again**: 1057 / 1448 / 1508 / 1177 - not one card in the sub-batch fits
  650-900, matching 3.z's 927-1321. Third session logging this prompt defect.
- **Briefs-are-not-authorities-on-facts fired FOUR times in five cards** (3.z saw two): viet-minh
  overrode the Wikipedia infobox's own 1955 dissolution date to the sourced 1951 merger; anc
  corrected the brief's "has governed since 1994" (majority lost 2024, GNU); m-26-7 corrected the
  brief's "mid-1960s PCC" to the sourced 1961 ORI merger AND flagged that the id's 1953 is
  Moncada, not the 1955 founding; fln flagged an internal Wikipedia founding-date inconsistency
  and corrected the brief's "the FLN still governs".
- **Positive**: `oil` was used honestly on fln rather than STUBbed - the enum IS adequate where it
  should be. `structural_homology` used again at authoring time (m-26-7 -> french-revolutionary-
  state-1789), second session running.
- **`--verify` self-catch (fln)**: two `quoted_span`s failed because the author had invented a
  period where the source had a comma. The gate caught it; the author extended the spans. Evidence
  the pin gate does what it was built for.
- **Sibling-target de-duplication held**: fln explicitly declined BRICS because the anc sibling had
  taken it and Algeria is only a partner country since Oct 2024, not a member.

## 5. HOW TO RESUME
- `git log --oneline main..HEAD` shows which cards are committed.
- Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3aa/`
  (`live-patches.md` = the verbatim Live patches block; `dispatch-common.md` = the shared dispatch
  text every Sonnet author is told to read as STEP 0 — reuse it as-is).
- Per-card gate: round-trip -> `validate_card_collection` -> Tensions/DISTINCT FROM grep ->
  `snapshot_sources.py --verify <id>` -> `bootstrap_aliases.py` -> `pytest tests/pipelines/test_ingest_e2e.py -q`
  -> `gate_cards.py <id>` -> `uvx pre-commit run --files <paths>` -> commit WITH hooks (never `-n`).
- Commit scope per card: `data/01_raw/cards/<id>.yaml`, `conf/base/aliases/`,
  `data/02_intermediate/source_snapshots/`, `AGENT_STATE.md`.
