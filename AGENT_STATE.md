# AGENT_STATE — session 3.z (Tier-1 authoring supervisor)

## 1. Mission
Author the five §1.7.j subaltern/resistance/liberation cards named in
`docs/briefs/2026-09-10/AUTHOR-cards-3z.md` (palmares, jamaica-maroons, saramaccan,
underground-railroad, INC) on this worktree branch, gate each, commit per card with hooks,
close out STATUS/PROGRESS/surfaces. No push, no merge.

Branch: `worktree-agent-ab41828a7d33160e5`, based on main `cd52ea5` (corpus 432).

## 2. DONE
- Orientation reads complete (brief 3.z/3.x/3.y, CLAUDE.md, HANDOFF_2026-09-10, COMMON.md,
  meta-supervisor-prompt.md incl. Live patches, PROVENANCE.md §2/§3/§5/§7, v0.2-surfaces
  3.x + 3.y close-outs, batch-3-plan §1.7.j, exemplar bratva card). Pre-flight: none of the
  five ids on disk; every named sibling target present and its era verified from its own file.
- `1b26560` agent state file.
- `7f5573d` cards 1+2 dispatched; prompts 3-5 staged.
- **`1bd5015` card 1 `palmares-quilombo-brazil-1605`** — MM instance 1605-1694 DEAD, 930 lines,
  4 banners, 8 intra couplings, 0 cross-era (justified per-candidate), 9 sources / 7 pinned /
  2 unpinned print, 17/17 spans, 2 commodity STUBs. gate 0 hard 1 soft (justified).
  Commit also carried `conf/base/aliases/` + the whole session snapshot batch.
- **`bcd0ed9` card 2 `jamaica-maroons-windward-leeward-class`** — MM class 1655-live, 927 lines,
  4 banners, 4 intra + 1 cross-era (`structural_homology` -> ubuntu-cooperatives), 12 sources /
  10 pinned / 2 unpinned print, 17/17 spans, 3 commodity STUBs. gate 0 hard 0 soft.
- Gate run for cards 1+2: round-trip PASS both · `validate_card_collection` **PASS 434 cards** ·
  `snapshot_sources.py --verify` **34/34** · `gate_cards.py` 0 hard / 1 soft ·
  `bootstrap_aliases.py` (authors 2196, tools 4552; only `authors.yaml` drifted) ·
  `tests/pipelines/test_ingest_e2e.py` exit 0 · all four pre-commit hooks Passed on both commits.

- **`d68f210` card 3 `saramaccan-suriname-maroons-class`** — MM class 1690-live, 1133 lines,
  5 banners, 6 named instances, 3 intra + 1 cross-era (`structural_homology` ->
  agroforestry-cooperative-class), 14 sources / 12 pinned / 2 unpinned print, 18/18 spans,
  3 commodity + 1 substrate STUB. gate 0 hard 0 soft.
- **`aa0479d` card 4 `underground-railroad-1830`** — MM instance 1830-1865 DEAD, 1035 lines,
  5 banners, 6 intra couplings, 0 cross-era (justified against all 4 eligible targets),
  14 sources / 10 pinned / 4 unpinned print, 14/14 spans, 3 commodity + 1 substrate STUB.
  gate 0 hard 1 soft (justified).
- Gate run for cards 3+4: round-trip PASS both · `validate_card_collection` **PASS 436 cards** ·
  `snapshot_sources.py --verify` **32/32** · `gate_cards.py` 0 hard / 1 soft ·
  `bootstrap_aliases.py` (authors 2203) · `test_ingest_e2e` exit 0 · all four hooks Passed.

## 3. IN PROGRESS
Card 5 `indian-national-congress-inc-1885` dispatched to a Sonnet sub-subagent (the last card).
Nothing of its work is committed yet; it writes only `data/01_raw/cards/<id>.yaml` and new
snapshot files.

Scratchpad `3z/` holds: `dispatch-common.md` (shared block — paths, provenance, **Live patches**
verbatim, the gate, the reply format), `prompt-card3-saramaccan.md`,
`prompt-card4-underground-railroad.md`, `prompt-card5-inc.md`, and the commit-message files.
The dispatches actually sent for 3 and 4 are refinements of the staged prompts (they name which
siblings are now on disk); `prompt-card5-inc.md` is ready to send as-is once card 4 lands.

## 4. NEXT
1. (running) card 5 → gate → commit.
2. Full suite credentials-blanked:
   `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest`
   from the repo root, timeout >= 400 s. Baseline **1850 passed / 3 skipped / 1 xfailed** — never lower.
5. Close-out commit: `phase-1-TODO-cards/STATUS.md` §1.7.j row -> 5/22 (line ~251),
   `research/PROGRESS.md` 3.z row, `phase-1-TODO-cards/outputs/v0.2-surfaces.md` batch-3.z section;
   **delete this file in that commit**.
6. Report back per the brief's "Report back" section. NO push, NO merge.

## 5. HOW TO RESUME
Read this file, then `docs/briefs/2026-09-10/AUTHOR-cards-3z.md`, then
`git log --oneline cd52ea5..HEAD`. Re-read `3z/dispatch-common.md` before dispatching anything.
Worktree: `/Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-ab41828a7d33160e5`.
Scratch: `/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3z/`.

Surfaces collected so far, for the close-out:
1. **`Commodity` enum names no person** — 11 STUBs across cards 1-4 (escapee arrivals,
   defensible terrain, runaway-returned outputs, people in transit). **Fourth consecutive
   session** hitting the 25-member enum (3.w, 3.x, 3.y, 3.z); 3.y already flagged that the
   workaround had begun hiding a card's *primary* flow, and on `underground-railroad-1830`
   the primary flow IS people. A `contraband` member does NOT fix this one — the missing
   member is a *person*, which is a different and harder ask than narcotics or ivory.
2. No `Commodity` member for raw/wrought iron (palmares smithy output) — enum has only `steel`.
3. `Substrate.institutional` gap hit again (cards 3 and 4), the documented `[social, semiotic,
   cognitive]` + STUB workaround used.
4. `parasitic_extraction` R2 restriction: declined on all four cards so far, cost nothing real
   (the newer-extracts-older direction test genuinely fails in each case).
5. **`collapse_mode` has no member for success-termination** (`underground-railroad-1830`):
   a machine whose goal state makes it unnecessary is neither gradual, catastrophic, nor
   reorganization. Author left the field unset and said why. NEW surface this session.
6. Banner counts came in at 4 / 4 / 5 / 5 with the floor-and-typical-not-a-cap correction in
   every prompt; no author trimmed a banner to hit a count.
7. **Line budget vs dense class cards**: the guide's 650-900 budget was exceeded by every card
   this session (930 / 927 / 1133 / 1035). The saramaccan card's 6 named instances and 5
   banners are the reason; trimming further would have cut sourced content.
8. **Brief-vs-source corrections, twice**: the 3.z brief's Jamaica acreage figure and its
   "Matawai 1767" treaty date both fail against sources. Both authors followed the sources,
   used 1769 / the sourced grants, and flagged the discrepancy on the card. Evidence the
   "briefs are not citable sources" rule is being applied to *facts* and not only to citations.
