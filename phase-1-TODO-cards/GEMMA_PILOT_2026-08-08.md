# Gemma card-generation pilot — findings (2026-08-08)

Pilot run by an Opus subagent per the user's directive: verify CF/Gemma auth, build a
generation harness, generate 3 trial cards, judge adversarially, recommend GO/NO-GO for
batch-generating the remaining ~245 cards with Gemma instead of the Claude meta-supervisor
flow. Harness: `scripts/generate_cards.py` (merged). Trial cards: generated, judged, and
**removed from the corpus** (git history around the merge of `worktree-agent-a2edefc254ece6c78`
preserves them as evidence).

## Verdict: NO-GO as configured — conditional GO available

Schema conformance is a solved problem; **judgment is not**. The defects that matter are
invisible to every automated gate, and they strike exactly where this project lives: the
citable, deterministic trunk.

## What worked

- **Auth**: REST path (`cf_workers.py`, `CF_AI_TOKEN`) live-verified — this is what the harness
  uses. wrangler is incidentally authenticated (OAuth, `ai (write)`) but unused.
- **Staged generation** (6 stages: core → flows → couplings → state → instances → description),
  measured necessity: authored cards run ~9.1k tokens vs the 6144 completion budget, and enum
  discipline decays over long single completions. Largest stage prompt 5.0k tokens.
- **Gates with retry-on-error-feedback**: YAML → per-stage key allowlist → sub-model validation
  → coupling targets resolve against the real 255-id catalog (zero invented ids) → arrow-of-time
  §8.1(a) → merged Machine → collection validators → round-trip → Tensions parseable.
- 3/3 cards passed all gates in 22 calls, ~4–5.5 min/card; ingest of 258 cards clean.
- Genuinely good: era invariants, state variables (registry-clean, era-plausible, honest
  confidence spread), `[STUB]` discipline, descriptive prose (Nzimbu currency, Gult system,
  correct regnal dates).

## Why NO-GO

1. **Citation fabrication (3/14 defective)** — one wholly invented book ("Cohen, Marshall —
   The Solomonic Dynasty of Ethiopia, 1975": no such work; the real Marshall Cohen is a
   philosopher of law), and two *real* books with falsified bibliographic data (Tamrat's
   *Church and State in Ethiopia, 1270–1527* re-titled to cover 1270–1974; Heywood's subtitle
   replaced). Author+year survive casual spot-checks — only primary-source verification catches
   these.
2. **Exemplar bleed** — Songhai's card claims Mali's facts as its own (Mansa Musa's 1324 Hajj,
   Keita sovereignty) and cites sources (Ibn Battuta, Ibn Khaldun) that predate the polity.
3. **Coupling template collapse** — two unrelated polities (Sahel West Africa, Ethiopian
   highlands) produced the *same three* cross-era couplings (venice-1500, wikipedia-2001 at
   conf 0.4, belt-road-2013 at conf 0.35/strength 0.25). At 245 cards this systematically
   pollutes the KG while passing every structural gate. Root cause partly structural: the
   catalog constraint that prevents invented ids also *forces* wrong couplings when the correct
   target isn't authored yet.
4. **Factual coupling errors** — Tewahedo was under the Coptic Patriarchate (not
   `eastern-orthodox-patriarchate-1054`); Kongo's partner was Portugal (not
   `spanish-empire-1492`); Trent postdates Kongo's baptism by 55–70 years.

## Conditional-GO configuration (user decision required before any batch run)

- Batch size 8–10 with a hard-stop human review gate between batches; concurrency 3–4
  (md5-sharded like `augment_tensions.py`); ~5 hrs for 245 at 4 workers.
- **Drop the cross-era coupling stage for MM cards** (they require none; every one generated
  was filler — removes the worst pollution).
- **Coupling-diversity gate**: reject a batch if any `(kind, target_id)` pair repeats across
  >30% of its cards — the only guard that catches template collapse.
- **Citations: constrain, don't generate** — curated per-cluster bibliography in the prompt,
  `sources[].work` gated against that allowlist. Free-form citation generation off.
- Add a `phase_snapshots` stage (trial cards had none vs 2–4 in authored cards).
- 20% sampling through `opus-card-quality-judge.md` for the first 5 batches, with **fabrication
  added as an explicit hard-fail** (HF1–HF14 are all structural today).

## Side finds (already fixed on main via the merged harness commit)

- Gemma emits `description: >-`; a folded scalar welds `## Tensions` onto the first item and
  the WS1 tensions parser's anchored heading regex then silently returns zero rows *with zero
  failure records*. The harness now forces literal block style; the silent-drop mode is why
  the ledger's parse-failure log must be watched, not assumed empty.
- No arrow-of-time gate existed; §8.1(a) violations (coupling opens before target exists) are
  now rejected.

## Alternative not explored this session

Claude-driven card authoring (the original meta-supervisor flow, `prompts/meta-supervisor-prompt.md`)
remains the quality benchmark — the 255 existing cards came from it. The prompts now carry the
Tensions requirement, so session 3.o can resume under that flow unchanged if the user prefers
quality over the Gemma cost profile.
