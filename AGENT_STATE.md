# AGENT_STATE — card session 3.t (continuation)

## Mission
Close the §1.7.f cultural / cosmological / ritual / festival cluster: author the **14 seed ids
still missing** from `phase-1-TODO-cards/outputs/batch-3-plan.md` §1.7.f (the earlier 3.t-partial
already landed 11 — all 8 calendars + olympic + fifa + kumbh, merged as `bf55a3b`).
Corpus 371 → 385/500.

## Session-open finding (load-bearing for the successor)
§1.7.f is **11/25 already on disk**, from commits `4626cbd` (5 adopted calendar drafts) and
`d33f623` (6 authored) merged in `bf55a3b`. STATUS.md has NOT been updated to reflect them
(its §1.7.f checkbox is still unticked). Do **not** re-author:
gregorian-calendar-1582, hijri-islamic-calendar-622, hindu-vedic-panchanga-calendar-class,
mayan-long-count-calendar-class, chinese-lunisolar-calendar-class, persian-jalali-calendar-1079,
ethiopian-coptic-calendar-class, hebrew-jewish-calendar-class, olympic-games-modern-1896,
fifa-world-cup-1930, kumbh-mela-12-yearly-class.

## Remaining seed list (14) — sub-batch plan
- SB1 (festivals): hajj-saudi-administration-class, eid-al-fitr-coordination-class,
  lunar-new-year-coordination-class, carnival-rio-trinidad-class
- SB2 (festival + cinema): day-of-the-dead-dia-de-muertos-class, hollywood-studio-system-1920,
  bollywood-mumbai-cinema-1913, nollywood-nigerian-cinema-1992
- SB3 (cinema + cuisine): hong-kong-cinema-shaw-1958, k-pop-trainee-system-sm-1995,
  italian-cuisine-substrate-class, chinese-cuisine-eight-regional-substrate-class
- SB4 (cuisine): indian-mughlai-cuisine-substrate-class, japanese-washoku-substrate-class

## DONE
- `37986ff` session state file.
- **SB1 (4 festival machines) — gated 0 hard / committed**: hajj-saudi-administration-class,
  eid-al-fitr-coordination-class, lunar-new-year-coordination-class, carnival-rio-trinidad-class.
  Gate: 4/4 round-trip; 0 §8.1; 0 §12.1.6; 4 Tensions rows each, 0 error-failures;
  DISTINCT FROM banner on all 4. Full collection `validate_card_collection` PASS at **375**.

- **SB2 (1 festival + 3 cinema) — gated 0 hard / committed**: day-of-the-dead-dia-de-muertos-class,
  hollywood-studio-system-1920, bollywood-mumbai-cinema-1913, nollywood-nigerian-cinema-1992 (DM).
  Full collection PASS at **379**.

- **SB3 (2 cinema + 2 cuisine) — gated 0 hard / committed**: hong-kong-cinema-shaw-1958,
  k-pop-trainee-system-sm-1995 (DM), italian-cuisine-substrate-class,
  chinese-cuisine-eight-regional-substrate-class. Full collection PASS at **383**.

## IN PROGRESS
Nothing uncommitted.

## NEXT
1. Dispatch SB4 (indian-mughlai-cuisine-substrate-class, japanese-washoku-substrate-class),
   gate, commit — this CLOSES §1.7.f at 25/25.
4. Session-close gate: full-collection validate + Opus judge spot-check on 3–5 cards.
5. Append a 3.t section to `phase-1-TODO-cards/STATUS.md`; delete this file in the final commit.

## HOW TO RESUME
```sh
cd <this worktree>
ls data/01_raw/cards/ | wc -l          # 371 + however many landed
git log --oneline main..HEAD           # which sub-batches are banked
```
Shared sub-agent brief lives at
`/private/tmp/claude-501/-Users-aneeshsathe-Code-worldmachines-related-prime-radiant/800a5fe2-1f2a-47a4-8d30-10640cd8b6e5/scratchpad/pr-3t2-author-common.md`
(regenerate from this file's rules if the scratchpad is gone).
Before EVERY commit: `git checkout -- conf/base/aliases/`.
Do NOT push, merge to main, run kedro, or touch `data/08_reporting/`.
