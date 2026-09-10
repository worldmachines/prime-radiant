# AGENT_STATE — session 3.y (Tier-1 authoring supervisor)

## 1. Mission
Author the 4 remaining §1.7.i criminal / shadow-economy cards named in
`docs/briefs/2026-09-10/AUTHOR-cards-3y.md` (`russian-laundromat-money-laundering-2008`,
`conti-ransomware-collective-2020`, `lazarus-group-north-korean-apt-class`,
`wildlife-trafficking-network-class`) via Sonnet sub-subagents, gate each, commit per card with
hooks, close out STATUS/PROGRESS/surfaces. No push, no merge.

## 2. DONE
- `451ed0e` orientation (brief 3.y + 3.x, CLAUDE.md, HANDOFF_2026-09-10, COMMON.md §3/§6,
  meta-supervisor-prompt in full incl. Live patches, PROVENANCE §6/§7, v0.2-surfaces batch-3.x,
  STATUS §1.7.i, batch-3-plan §1.7.i seed list).
- `214526c` dispatch material in `<scratchpad>/3y/`: `dispatch-common.md` (= common head +
  **Live patches verbatim** + session addenda A–I), `siblings.md`, `live-patches.md`,
  `targets-bratva.txt`, `inspect.py`, `shas.py`.
- **`8602f47` CARD 1/4 `russian-laundromat-money-laundering-2008`** [DM instance, 2010–2014,
  lifespan 4]. 6 sources 6/6 pinned, 17/17 spans. 4 intra + 3 cross couplings
  (`parasitic_extraction` -> westphalian-nation-state-1648 `source_to_target`;
  `substrate_provision` -> world-bank-imf-complex-1944; `hostile_inheritance` ->
  soviet-gosplan-1921). 5 declined. 5 banners. 1 `[STUB-commodity-enum-gap]`.
  ID-DATE deviation: id says 2008, sourced window is 2010–2014; noted on the card, id unchanged.
- **`e64d2d2` CARD 2/4 `conti-ransomware-collective-2020`** [DM instance, 2020–2022, lifespan 2 —
  honest, not rounded]. 11 sources 11/11 pinned, 23/23 spans. 3 intra + 1 cross
  (`hostile_inheritance` -> us-new-deal-admin-state-1933 `target_to_source`). 6 declined.
  5 banners incl. the required one against lazarus. No STUBs. `parasitic_extraction` not used.
  Brief correction carried onto the card: the HSE post-incident review is dated 10 Dec 2021.
- Gate after each: `gate_cards.py` PASS 0 hard / 0 soft, `validate_card_collection` PASS (429
  then 430), `snapshot_sources.py --verify` **40/40** spans, `bootstrap_aliases.py` (+4 authors:
  Chainalysis, CISA/FBI/NSA, OCCRP, Wolfe/CNBC), `test_ingest_e2e` 7 passed, all four
  pre-commit hooks Passed on both commits.

## 3. IN PROGRESS
- Worktree `.claude/worktrees/agent-a7fded0d68eedd470`, branch
  `worktree-agent-a7fded0d68eedd470`, base main `73bcbcb` (corpus 428 -> **430** now).
- **Sonnet author 3 running**: `lazarus-group-north-korean-apt-class` (DM class card). Its only
  expected uncommitted paths are `data/01_raw/cards/lazarus-group-north-korean-apt-class.yaml`
  plus new files under `data/02_intermediate/source_snapshots/`.
- Card 4 `wildlife-trafficking-network-class` is NOT yet dispatched — the brief says author it
  LAST, strictly after lazarus.

## 4. NEXT (in order)
1. When lazarus lands: gate it (round-trip, `gate_cards.py <id>`, `snapshot_sources.py --verify`,
   Tensions + DISTINCT FROM greps, `bootstrap_aliases.py`, `test_ingest_e2e`,
   `uvx pre-commit run --files ...`), commit as card 3/4.
2. Dispatch `wildlife-trafficking-network-class` (DM class; banners required vs
   `sinaloa-cartel-narcotraffic-1989` and `factory-fishing-fleet-class`; couples to
   conservation-ngo-1960 / national-park-1872 / factory-fishing-fleet-class /
   container-shipping-sealand-1956 / customs machinery). Same dispatch shape.
3. Gate + commit card 4/4.
4. Full suite credentials-blanked:
   `CF_AI_TOKEN="" CLOUDFLARE_ACCOUNT_ID="" ANTHROPIC_API_KEY="" OPENAI_API_KEY="" uv run pytest`
   (timeout >= 400 s). **Baseline 1850 passed / 3 skipped / 1 xfailed — never lower.**
5. Close-out commit: `phase-1-TODO-cards/STATUS.md` §1.7.i -> **12/12**, `research/PROGRESS.md`
   3.y row, `phase-1-TODO-cards/outputs/v0.2-surfaces.md` batch-3.y section, **delete this file**.
6. Report to the orchestrator per the brief's "Report back" section. Do NOT push, do NOT merge.

## 5. HOW TO RESUME
```sh
cd /Users/aneeshsathe/Code/worldmachines-related/prime-radiant/.claude/worktrees/agent-a7fded0d68eedd470
git log --oneline -12
ls data/01_raw/cards/ | wc -l            # 428 + the 3.y cards that landed
cat docs/briefs/2026-09-10/AUTHOR-cards-3y.md
cat /private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/a74c8f7f-7832-49b6-8afe-5d58f8d00117/scratchpad/3y/dispatch-common.md
```
Re-read `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` (MODE=AUTHOR + Live patches) and
`docs/briefs/2026-09-10/AUTHOR-cards-3x.md`. **Any card already committed is done — never
re-author it.** Sonnet dispatch shape: Agent tool, `model: sonnet`, no worktree isolation, the
worktree's absolute path, "read `dispatch-common.md` + `siblings.md` in full first", per-card task
block, <=2 concurrent.
