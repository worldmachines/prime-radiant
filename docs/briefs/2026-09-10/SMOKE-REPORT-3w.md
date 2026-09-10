# Session 3.w — provenance-tooling smoke-test report

**Session**: 3.w, 2026-09-09. **Brief**: `docs/briefs/2026-09-10/SMOKE-cards-3w.md`.
**Topology**: one Tier-1 Opus supervisor in a dedicated worktree; four Tier-2 Sonnet authors via
the Agent tool, `model: sonnet`, at most 2 concurrent, Medellin authored before Sinaloa.
**Scope owned**: the four new cards, `conf/base/aliases/`, `data/02_intermediate/source_snapshots/`,
STATUS/PROGRESS rows, and this report. No tooling was fixed — this document is the fix list.

## 0. What landed

| card | era | shape | lines | gate | spans |
|---|---|---|---:|---|---|
| `machine:hawala-islamic-financial-network-class` | MM | classes-first | 1035 | PASS 0/0 | 12/12 |
| `machine:offshore-tax-haven-cayman-bvi-class` | DM | classes-first | 911 | PASS 0/0 (after B2 repair) | 30/30 |
| `machine:medellin-cartel-pablo-escobar-1976` | DM | instance, 1976–1993 | 803 | PASS 0/0 | 16/16 |
| `machine:sinaloa-cartel-narcotraffic-1989` | DM | instance, 1989–live | 1026 | PASS 0/0 | 22/22 |

Corpus **420 → 424/500**. Nothing dropped. Snapshot store **111 → 136** snapshots, **2.9 → 3.9 MB**
(25 new bodies: 21 Wikipedia, 4 `--url`).

Gate sequence, all green at close:

```
gate_cards.py (4 ids, one invocation)      PASS  0 hard, 0 soft                       1.8 s
validate_card_collection (whole corpus)    PASS  424 cards
Pydantic round-trip                        4/4
grep -L '## Tensions'                      empty (all 4 carry the heading)
snapshot_sources.py --verify (4 ids)       verified 80/80 quoted spans                ~2 s
bootstrap_aliases.py                       +4 authors, +11 tools; idempotent on re-run  14 s
uvx pre-commit run --files (4 cards + 2 alias files)   all 4 hooks Passed              5.0 s
tests/pipelines/test_ingest_e2e.py         7 passed in 84.52s
```

Provenance outcome: **21 top-level sources, 17 pinned, 4 honestly unpinned with a `notes` reason,
zero fabricated identifiers.** 80 `quoted_span`s (most on per-attribute citations, per guide B.4),
every one matching verbatim on the first `--verify`. These are the first cards in the corpus
authored under the WS-P1 pin rule end to end — before this session the corpus held 702 pinned
citations and **zero** `quoted_span`s, so the span-matching path had never run against real data.

---

# BLOCKS AUTHORING AT SCALE

## B1 — `core.hooksPath` points at a dead pre-move path, so no hook has ever run on a real commit

**What I ran**: `uvx pre-commit install`, as the brief instructs ("install ... first so the real
commit path is exercised").

**What happened**: it refused —
`[ERROR] Cowardly refusing to install hooks with 'core.hooksPath' set.`

Reading the key with `--show-origin` shows it set in the **shared repo config file**
(`prime-radiant/.git/config`), pointing at:

```
/Users/aneeshsathe/Code/prime-radiant/.git/hooks
```

That directory **does not exist** — it is the pre-move repo path (`CLAUDE.md`: "this repo was moved
once"). Two consequences, and the second is the serious one:

1. `pre-commit install` cannot be run in this clone or any of its worktrees.
2. Because `core.hooksPath` names a nonexistent directory, **every commit in this repository runs
   zero hooks.** Not "the hooks are bypassable" — they are inert; `--no-verify` is not even needed.
   WS-P2 landed 2026-09-09 and its pre-commit layer has, as far as this clone is concerned, never
   executed on a real commit path.

**Could an author have done it unaided from the guide + prompt alone?** No. The brief's own
instruction is unexecutable as written, and nothing in `docs/CI.md` warns that installation can
fail this way or tells the reader to confirm it succeeded.

**Not fixed here**: unsetting the key rewrites shared repo config and re-points the harness's own
hook wiring — outside a card supervisor's subtree, and a decision rather than a chore.
**Recommended fix**: unset the stale key, install the hooks, and add a "verify the install actually
succeeded" line to `docs/CI.md` under "Install once per clone".

**Workaround used all session**: `uvx pre-commit run --files <paths>`, which needs no installation
and exercises the same four hooks. Measured **5.0 s** on four new cards plus two alias files —
inside the documented ~7 s budget. Baseline on a single untouched card: 6.5 s.

## B2 — the `DISTINCT FROM` banner is gate-enforced but documented nowhere an author reads

`scripts/gate_cards.py` check 9 **hard-fails** any card whose `description` lacks a `DISTINCT FROM`
banner. The rule appears in `docs/CI.md`, the 2026-08-27 and 2026-09-10 HANDOFFs,
`phase-1-TODO-cards/STATUS.md` (as session-3.s prose) and the gate source. It appears in **none** of
the three documents a Tier-2 author is actually given:

- `phase-1-TODO-cards/prompts/card-authoring-guide.md` — 0 occurrences
- `phase-1-TODO-cards/prompts/meta-supervisor-prompt.md`, dispatch template **and Live patches** — 0
- `docs/briefs/2026-09-10/SMOKE-cards-3w.md` — 0

This session produced a clean natural experiment, because I picked exemplars per card before
knowing the rule mattered:

| card | exemplars given | banner present in them | result |
|---|---|---|---|
| hawala | `opium-bengal-china-trade-class`, `italian-city-state-banking-medici-1397` | 8x / 0x | author imitated it → **PASS** |
| offshore | `stablecoin-issuer-class`, `swift-network-1973` | 0x / 0x | **HARD FAIL**: `missing DISTINCT FROM banner` |

Whether a Sonnet author clears the gate is therefore pure luck of the exemplar. Only **69 of the
420** pre-session cards carry a banner, so **84% of possible exemplars teach the wrong thing**. At
ten cards a session that is several avoidable re-dispatches per batch, each one a full Sonnet run.

I repaired the offshore card myself (a two-paragraph banner against `place:dubai-2000-2020` and
`machine:swift-network-1973`); it then gates 0 hard / 0 soft. Medellin and Sinaloa were told the
rule explicitly in their dispatch prompts and **both complied first try** — which is the evidence
that a one-paragraph patch closes this completely.

**Recommended fix**: add the rule to the **Live patches** block of
`phase-1-TODO-cards/prompts/meta-supervisor-prompt.md` — the guide is immutable and Live patches is
the designated home for exactly this kind of post-pin rule — with the format string and one worked
example. Cost: about six lines. Benefit: removes a coin-flip from every future dispatch.

## B3 — `snapshot_sources.py --url` cannot fetch PDFs, and is 403-blocked by the agency sites `docs/PROVENANCE.md` tells authors to pin

`docs/PROVENANCE.md` §7 recommendation 2 says org/agency reports should be pinned
**"opportunistically, at authoring time"** — the author pins the source it actually read. This
session put that recommendation under load for the first time, and it does not hold.

| command | result |
|---|---|
| `--url` on a Max Planck UNYB paper (PDF) | refused, `[unsupported]` on `content-type: application/pdf` |
| `--url` on the FATF 2013 "Role of Hawala" typologies report (PDF) | refused, same |
| `--url` on two `fatf-gafi.org` pages | **HTTP 403** both |
| `--url https://www.oecd.org/en/topics/policy-issues/base-erosion-and-profit-shifting-beps.html` | **HTTP 403** |
| `--doi 10.1093/qje/qjt012` (Zucman, QJE 2013) | **HTTP 403** at the publisher landing page |
| `--url` on `fsi.taxjustice.net`, ICIJ Panama Papers, `gabriel-zucman.eu` | **worked** |
| `--wikipedia`, every attempt by all four authors | **22/22 resolved first try**, incl. accented ("Medellin Cartel") and disambiguated titles |

Two distinct defects sit inside that table.

1. **There is no PDF path at all.** Much primary agency and academic material ships only as PDF. As
   things stand those sources are structurally excluded from the pinning system, so an author who
   reads the FATF typologies report cannot pin it and must file an *unpinned* citation of a source
   that is in fact stable, public and permanently addressable. That is the opposite of the system's
   purpose. The hawala card fell back to a 1970 print book for a claim FATF publishes openly.
2. **There is no archive fallback.** `SourceCitation` already carries `archive_url`
   (`docs/PROVENANCE.md` §1: "Wayback / archive.org capture, when the live URL is fragile"), but
   `snapshot_sources.py` never tries it. A 403 from oecd.org is precisely the case that field
   exists for, and web.archive.org is not bot-blocking us.

**The authors behaved correctly throughout.** Every failure produced an unpinned citation with the
exact command and error recorded in `notes`; not one identifier was invented, and no author
silently dropped a claim to dodge the rule. The pin-honesty rule is the one part of this stack that
worked without qualification.

**Recommended fixes, in value order**: (a) PDF → text extraction in `provenance/text.py` with an
`EXTRACTOR_VERSION` bump; (b) automatic Wayback fallback on 403/404, recording in the sidecar which
was used; (c) failing both, state in guide §B.4.1 that PDF-only and bot-blocked sources are expected
unpinned cases, so authors stop spending fetch budget rediscovering it one site at a time.

---

# ANNOYING

## A1 — a `quoted_span` that straddles a line break silently fails `--verify`

The extractor emits **one block element per line** (`docs/PROVENANCE.md` §2). A span copied across
what looks in a browser like one sentence, but is two block elements in the snapshot, will not
match. Two of four authors hit this; both worked around it the same way — testing the candidate
substring in Python against the `.txt` *before* writing the card, rather than by a failed
`--verify`. That pre-filtering is why the headline number is a clean 80/80. An author who does not
think to pre-filter meets a hard gate failure whose message ("not found verbatim in its snapshot")
reads, per `docs/PROVENANCE.md` §5, as an accusation of fabrication.

Neither guide §B.4.1 nor `docs/PROVENANCE.md` §3 mentions the one-block-per-line layout as
something a span picker must respect. **Fix**: one sentence in §B.4.1 ("pick a span that lies on a
single line of the snapshot `.txt`"), and ideally a `--verify` failure message that reports whether
a whitespace-collapsed *prefix* of the span was found — that distinguishes "you crossed a line
break" from "this quote is not in the source", which today are indistinguishable.

**On the false-negative classes the brief asked about**: zero spans needed `find_span`'s `loose`
mode. The classic culprits — whitespace, en/em dashes, curly quotes, footnote markers — **did not
materialise**: the extractor already strips `[12]` reference superscripts, and `loose` covers the
punctuation folding. **Zero false negatives and zero false positives across 80 spans.** The line
break above is the one remaining false-negative mechanism, and it is a documentation gap rather
than a matcher bug.

## A2 — `machine_lifespan` has a hard floor of 25 years

`src/prime_radiant/schema.py:1420` — `machine_lifespan: Annotated[int, Field(ge=25, le=100_000)]`.

The Medellin Cartel ran 1976–1993: **17 years**. There is no honest value available. The author set
25 and flagged it in-file as `[EXTRAP] SCHEMA-FLOOR ARTIFACT, not a sourced estimate` — the best
behaviour on offer, but the corpus now holds a number wrong by 47% with only a prose comment
saying so. Short-lived machines are not exotic: criminal organisations, ephemeral platforms,
wartime agencies and single-programme institutions routinely run under 25 years, and §1.7.i has
eight more such ids waiting. The floor is undocumented in the guide, the Live patches and the
brief, so it is hit blind and costs a round trip.

**v0.2 surface**: lower the floor, or allow a null `machine_lifespan` with a documented reason; and
add it to guide §B.7's "when you can't fill a field honestly" list.

## A3 — §12.1.12 forces `class_card: true` on a card that is plainly an instance

`schema.py:1700` — `class_card=false` implies `class_parent_id` is required. The Medellin card is a
single named organisation, so its author set `class_card: false` per the dispatch brief's shape
instruction, and the round-trip immediately hard-failed: no "drug cartel" class card exists on disk
to point at, and authoring one was out of scope. The author set `class_card: true`, which is also
what `federal-reserve-qe-2008` does — the exemplar the brief itself named, and equally a single
dated institution.

The consequence is that `class_card` no longer tracks the class/instance distinction: 42 of 424
cards say `false`, and an unknown number of the 382 saying `true` are instances that could not find
a parent. Any downstream head filtering on `class_card` is reading a field that means "has a class
parent on disk", not "is a class".

**v0.2 surface**: allow `class_card: false` with a null parent plus a documented reason, or rename
the field to what it actually means. Until then guide §B.1 should say what to do when no class card
exists.

## A4 — `--url` silently captures only the landing page of a multi-page document

The IMF Occasional Paper 222 fetch (`imf.org/external/pubs/nft/op/222/index.htm`) returned ~341
lines: Overview and Introduction only. The "Historical Perspective", "Economic Analysis" and
"Quantitative Dimensions" chapters that the page's own table of contents lists are separate pages
the fetcher does not follow. **Nothing in the output says the capture is partial.** The author
noticed only because the expected content was absent from the `.txt`, and then correctly recorded
the gap in `notes` rather than citing chapters it did not have.

This is a quiet correctness hazard rather than an inconvenience: a `quoted_span` verifies happily
against a partial snapshot, so the gate cannot catch a citation that attributes a claim to a
document the store holds only a fragment of. Offline verification is only as good as what was
captured, and right now capture completeness is unmeasured. **Fix**: record `text_length` against
an expected-length heuristic, or warn when a fetched body looks like a table-of-contents page.

## A5 — nothing answers "which targets may I couple to, and what are their windows?"

Every author must hand-run a `yaml.safe_load` per candidate target to read `t_active_start`,
`t_active_end` and `parent_machine` before it can set a legal `temporal_window`. I did this for 15
sibling ids as supervisor pre-flight; each author then did it again for its own subset. The
arithmetic that follows — §8.1 two-sided, the empty-window check, the family-(2) exemption, and
§12.1.6's same-era rule — is entirely mechanical, and is currently performed in prose, by a
language model, four times per session. It is also where the expensive mistakes live: an author
that picks a plausible-sounding target with an incompatible window burns a full round trip.

**Highest-value candidate Tier-0 / WS-N check**: a `--targets <card-id>` mode on `gate_cards.py`
that prints every on-disk card with era and window, marks which are cross-era- vs intra-era-eligible
for the given card, and flags for each whether a co-liveness window exists or an inheritance-family
kind is required. This is the most useful authoring tool not yet built.

---

# COSMETIC

## C1 — the state-variable registry count is stale in both documents authors are pointed at

Guide §B.8: *"The 51-name canonical state-variable registry is closed ... the `name` MUST be drawn
from `schema_v0.1.md §10` (51 names post-oq-6-2 patch)"*.
`phase-0-DONE-schema/outputs/schema_v0.1.md:513`: *"State-variable `name` MUST come from this
51-name registry."*

`CANONICAL_STATE_VARIABLE_NAMES` ships **56**, and the current authority is
`docs/DATA_DICTIONARY.md` (WS-P5, 2026-09-10), which neither document references. An author
trusting the guide would avoid five legitimate names. No card was harmed this session only because
I put "trust the code over the guide's count" in the dispatch prompt — which should not have to be
there.

## C2 — `--verify` with no ids is a 13-second no-op on a corpus that had no spans

`snapshot_sources.py --verify` with no arguments took **12.8 s** to report `verified 0/0 quoted
spans` before this session, because it loads all 420 cards to find nothing. Per-card verification
of four ids is ~2 s. Not a defect, but worth knowing the corpus-wide form costs real time and,
until these four cards, reported nothing at all — which is itself the finding: **the span-matching
path was completely untested against real data until this session.** 702 citations were pinned by
the 2026-09-09 backfill and not one carried a `quoted_span`.

## C3 — `CrossEraCouplingKind` has no member for "arbitrages against a signal without depending on it"

The hawala author wanted an edge to `machine:central-bank-fiat-post-nixon-1971` — hawala settlement
prices against the official rate it is escaping — and found that all ten kinds presume a directed
provider/dependent, extractor/victim or blocker/blocked relation. It **declined the edge** and
documented why in the card's `description`. That is the honest choice, and also a lost graph edge.

This is the **fourth consecutive session** to surface a missing `CrossEraCouplingKind`: 3.v lost
seven edges for want of a cross-era twin to the intra-era `parallel_class` (structural homology
between non-interacting machines). Two different missing kinds, the same failure mode, and the loss
is invisible in the graph because a declined edge leaves no trace outside prose. If the v0.2 kind
expansion is being sequenced, this is now a recurring rather than an occasional cost.

## C4 — `relation_direction` on a family-(2) kind reused intra-era has no canonical gloss

The Sinaloa author set `relation_direction: source_to_target` on the `hostile_inheritance` edge to
Medellin, and flagged that `COUPLING_KIND_ACTIVE_ROLE` glosses `hostile_inheritance`'s active party
as "the blocker/taxer" — an older machine actively resisting a newer one. Medellin is dead in 1993
and resisting nothing; the active party is plainly the inheritor. The gloss is written for
cross-era use and does not transfer to the intra-era reuse the schema permits (`Coupling.kind` is a
free `str`). One line in guide §B.3.2 would settle it.

## C5 — the 650–900 line budget is not enforced by anything, including the exemplars

Three of four cards overshot: 1035, 911 (self-trimmed from 1047), 1026. Only Medellin (803) landed
inside, and only after being told explicitly to aim low. The hawala author noted, correctly, that
its assigned exemplar `opium-bengal-china-trade-class` is itself **1143 lines**. A budget that every
model exceeds and no exemplar honours is not a budget: either add it to the gate as a soft check,
or restate it as a floor with no ceiling.

---

# The brief's seven questions, answered directly

1. **`snapshot_sources.py` resolution and extraction.** `--wikipedia` gave **22/22** first-try
   resolutions across four authors, including accented and disambiguated titles; zero failures.
   `--url` and `--doi` failed on 5 of 9 attempts (2 PDF refusals, 3 HTTP 403). Fetches per card:
   5 (hawala, 3 usable), 15 (offshore, 11 usable), 5 (Medellin, 3 used), 6 (Sinaloa, 6 used) — 31
   attempts, 25 snapshots filed. Rate limiting behaved: ~1 req/s, no 429s, no retry storms
   observed. Per-card fetch wall-clock ran from ~10 s (Sinaloa, six Wikipedia titles) to ~8 min
   (hawala, including two dead ends). `quoted_span`s matched verbatim first try on **all four**
   cards — but see A1: two authors pre-filtered against the snapshot file to make that true.
2. **`--verify` false negatives / positives.** **Neither, across 80 spans.** No `loose`-mode
   rescues were needed. The one live false-negative mechanism is the line-break issue (A1), which
   is a documentation gap, not a matcher bug.
3. **Sonnet under the pin rule.** No fabrication of any kind. Across three independent fetch
   failures (a PDF, a 403 DOI, a 403 agency page) every author left the pin fields unset and wrote
   the reason into `notes`, naming the exact command and the exact HTTP status. One author declined
   a whole coupling rather than force a wrong `kind`; another declined to cite IMF chapters the
   snapshot did not contain. **17 of 21 top-level citations pinned; 4 unpinned with a stated
   reason; 0 invented oldids, DOIs, URLs or hashes.** This is the part of the stack that worked.
4. **`gate_cards.py`, the hook, and the family-(2) exemption.** No false hard failures. The single
   hard failure (offshore, `missing DISTINCT FROM banner`) was correct — the card genuinely lacked
   one — and the defect is that the rule is undocumented (B2), not that the check is wrong. Timing:
   `gate_cards.py` **1.8 s** for four ids against a 424-card corpus (the libyaml `CSafeLoader` is
   doing its job); the four pre-commit hooks **5.0 s** on four cards plus two alias files, against
   a 6.5 s single-card baseline and a documented ~7 s budget. **The family-(2) exemption behaves
   correctly, but the authored card did not exercise it**: Sinaloa's `hostile_inheritance` window
   starts 1993, which *equals* Medellin's `t_active_end`, and check 3 tests `t0 > end` strictly, so
   the edge would have passed with any kind. I probed `_window_checks` directly in memory (no files
   changed) to get a real answer:

   | kind | window start 1993 | 1994 | 2000 |
   |---|---|---|---|
   | `hostile_inheritance` | CLEAN | CLEAN | CLEAN |
   | `parasitic_extraction` | CLEAN | **EMPTY WINDOW** | **EMPTY WINDOW** |

   The exemption works exactly as `docs/CI.md` describes. Worth knowing for whoever sequences
   WS-P3: the natural corpus case sat on the boundary, so a real regression here would not have
   been caught by these cards.
5. **`bootstrap_aliases.py` + `test_ingest_e2e`.** Nothing broke. The four cards added **4 authors
   and 11 tools**; `bootstrap_aliases.py` is idempotent (a second run produced no diff) and takes
   ~14 s. `tests/pipelines/test_ingest_e2e.py`: **7 passed in 84.52s**. The alias-drift hook fires
   correctly on new cards, so the bootstrap-then-stage-`conf/` ordering in the template is
   load-bearing and correct as written.
6. **Prompt / guide defects.** B2 (the `DISTINCT FROM` omission) is the significant one. A1, A2 and
   A3 are all the same shape: the guide does not mention a constraint the code enforces. Three
   authors independently reported guide §B.4.1 itself as **unambiguous and matching tool behaviour
   exactly** — the pin workflow as written is good; what is missing is everything around it. The
   3.n-era practice of having each author read `card-authoring-guide.md` from disk rather than
   pasting 1100 lines inline worked cleanly and is worth keeping.
7. **Schema gaps and Tier-0 candidates.** v0.2 surfaces: the `machine_lifespan` floor (A2), the
   `class_card`/`class_parent_id` coupling (A3), and the missing `CrossEraCouplingKind` (C3, fourth
   consecutive session). Tier-0 / WS-N candidates, in value order: the coupling-target lister (A5);
   a `DISTINCT FROM` presence check surfaced to the author *before* dispatch rather than after; a
   snapshot-completeness heuristic (A4); a `--verify` failure message that distinguishes a
   line-break miss from a genuine absence (A1).

---

# What to dispatch next

1. **Repair `core.hooksPath`, install the hooks, confirm a real commit runs them.** Until then,
   WS-P2 exists only as a manual command. (B1)
2. **Add the `DISTINCT FROM` rule to the Live patches block.** Six lines; removes a coin-flip from
   every dispatch. (B2)
3. **Give `snapshot_sources.py` a PDF extractor and a Wayback fallback.** Without them,
   `docs/PROVENANCE.md` §7's "pin agency reports at authoring time" recommendation cannot be
   followed. (B3)
4. Then the documentation one-liners (A1, A2, A3, C1, C4) and the target-lister (A5) — the only
   item here that is a new tool rather than a repair.

Items 1–3 are cheap, and each is currently costing a full Sonnet round trip, a dead hook, or an
unpinnable primary source every session. **Land them before the corpus resumes at scale** — which
is exactly why this smoke test ran at four cards instead of ten.

---

*Session 3.w. Cards committed on the session worktree branch; not pushed, not merged. No tooling,
script, schema, guide, brief or existing card was modified by this session.*
