# Open Question §6.3 — DM four-current taxonomy

## Result

Rao's "four-current taxonomy" for navigating the DM Day / late-MM Dusk transition period is a **closed four-value enum** named in matiswiki as the "Taxonomy of Post-Modernity Currents" and presented as a single section in *The Divergence Machine* (Rao, Jan 2026, *Contraptions*) and elaborated in *Divergence Machine II* (Feb 2026). The four values:

1. **`late_modernity`** — Localized, slowly unraveling, zombie persistence of the Modernity Machine, including both natural persistence and conscious political projects to perpetuate it. Pathology signature: **energetic zombie** — massive energy throughput, little evolutionary intelligence. Diagnostic instances: Trumpism, CCP-era China, reactionary movements, "almost everything in current news headlines."

2. **`postmodernity`** — Both a class of historical world-processes and an intellectual project that theorizes/constructs the world "entirely in terms of adversarial responses to modernity." Pathology signature: **intelligent ghost** — little energy, strong intellectual currents. Rao's assessment: "essentially complete and has been largely successful"; paradigm exhausted. Diagnostic: negation of modernity rather than alternative construction.

3. **`metamodernity`** — "Attempts to resurrect patterns of modernity in piecemeal forms that might be viable for contemporary circumstances" ("modernism in drag"). Pathology signature: **ennervated necromancy** — weak, gloomy, no reactionary force. Diagnostic instances: the "meaning crisis"/"re-enchantment" projects, Byung-Chul Han, hikkikomori, "laying flat," "quiet quitting."

4. **`divergentism`** — The Divergence Machine itself construed as intellectual current. Operates on internal logic of variety, expansion of differences, decentralized relationality, ontological doubt. True-north discriminator: *"Does this embody new forms of liveness being newly and generatively turned on in the world?"*

## Evidence

Verbatim from matiswiki `divergence-machine.md` (which compiles Rao's DM I and DM II):

> "Rao provides a four-way taxonomy for navigating the transition period:
>
> **Late Modernity**: 'Localized, slowly unraveling, zombie persistence of the modernity machine.' Characterized as an *energetic zombie* — massive energy, little evolutionary intelligence. Almost everything in current news headlines is late modern. Trumpism is late modern.
>
> **Postmodernity**: Both historical world-processes and intellectual adversarial responses to modernity. Characterized as an *intelligent ghost* — little energy, strong intellectual currents. Rao's assessment: 'The postmodern project is essentially complete and has been largely successful.' Paradigm exhausted.
>
> **Metamodernity**: 'Attempts to resurrect patterns of modernity in piecemeal forms that might be viable for contemporary circumstances' ('modernism in drag'). Characterized as *ennervated necromancy*. The 'meaning crisis' and 're-enchantment' projects. Byung-Chul Han is metamodern. Negative space: involution — hikkikomori, 'laying flat,' 'quiet quitting.'
>
> **Divergentism**: The DM itself, as intellectual current. True-north question: *Does this embody new forms of liveness being newly and generatively turned on in the world?*"

Verbatim from WebFetch of `contraptions.venkateshrao.com/p/the-divergence-machine` (Rao, *The Divergence Machine*, Jan 2026):

> "Late Modernity ... energetic zombie ... massive energy flow but lacks evolutionary intelligence"
> "Postmodernity ... intelligent ghost ... strong intellectual currents but organizes little actual energy ... essentially complete and has been largely successful"
> "Metamodernity ... ennervated necromancy ... weak, gloomy adaptation without reactionary force"
> "Divergence Machine ... manufactures, or rather, spawns variety ... in a state of expansion and mutual retreat ... new forms of liveness being newly and generatively turned on"

## Closure status

- **Resolved.** All four values are explicitly named, defined, and operationalized in both the canonical Rao essay and the matiswiki compile. They appear as a single bounded section with a four-stage diagnostic filter (the "Four-Stage Filter," matiswiki §Diagnostic Heuristic), confirming Rao treats them as the closed set of currents one must rule out before classifying a phenomenon as divergentist.
- **Closedness caveat.** The Rao essay does mention "an as-yet-unnamed machine ... beginning to be constructed today" referring to the Liveness Machine, but this is at the *world-machine* layer, not at the *intra-DM post-modernity-current* layer. Within the post-modernity-currents taxonomy itself, the four values are exhaustive by Rao's own diagnostic procedure: a phenomenon must be ruled out as `late_modernity`, `postmodernity`, and `metamodernity` before being admitted as `divergentism`. There is no fifth slot.
- **Pathology-signature mapping is one-to-one and stable** across the two source essays and the matiswiki compile (no contradictions). The signatures `energetic_zombie`, `intelligent_ghost`, `ennervated_necromancy` map respectively to `late_modernity`, `postmodernity`, `metamodernity`, with `divergentism` having no pathology signature (it is the positive case).

## Recommended schema patch

Add to schema §3 (vocabularies/enums), in the section grouping DM-side enums:

```
enum dm_post_modernity_current:
  late_modernity     # Rao DM I 2026; pathology: energetic_zombie
  postmodernity      # Rao DM I 2026; pathology: intelligent_ghost
  metamodernity      # Rao DM I 2026; pathology: ennervated_necromancy
  divergentism       # Rao DM I 2026; positive case, no pathology signature
```

Provenance attribution for every value: `"Rao 2026, The Divergence Machine I/II; matiswiki concepts/divergence-machine.md"`. Mark as `[CANON]` (direct Rao position, named explicitly in named essay sections, not extrapolated).

**Cross-link to existing Wave 0 enum `dusk_pathology`** (currently flagged Q4-uncertain in `findings.md`):

```
dusk_pathology values map to dm_post_modernity_current values:
  energetic_zombie     <-> late_modernity
  intelligent_ghost    <-> postmodernity
  ennervated_necromancy <-> metamodernity
  (divergentism has no dusk_pathology — it is dawn-oriented)
```

This resolves Wave 0 Open Question 4's worry ("do not assume energetic-zombie/intelligent-ghost/necromancy as generic Dusk signatures — they may be MM-specific"): in Rao's frame these three pathology signatures are specifically the **late-MM-Dusk-as-seen-from-DM-Day** signatures, i.e. they are post-modernity-current labels, not generic Dusk pathologies. Schema should NOT promote them as universal Dusk values; they are bound to the MM→DM transition window.

**Schema validation rule.** A Card representing a phenomenon in the 2000–2150 calendar window may carry exactly one `dm_post_modernity_current` value. If unset, the phenomenon is not located in the post-modernity-current taxonomy (e.g. an MM Day phenomenon in 1850 or an LM Dawn phenomenon in 2200). Outside the 1950–2150 window the field should be `null`.

## Sources / web fetches

- WebSearch query `"Venkatesh Rao" "Divergence Machine" "four currents" taxonomy post-modernity` — surfaced all four values verbatim with definitions (2026-05-24).
- WebFetch `https://contraptions.venkateshrao.com/p/the-divergence-machine` — Rao, *The Divergence Machine* (Jan 2026, Contraptions) — confirmed four-current section with definitions and pathology labels.
- On-disk `/Users/aneeshsathe/Code/matiswiki/essays/Essays/concepts/divergence-machine.md` (matiswiki, last_updated 2026-04-27) — provides the verbatim "Taxonomy of Post-Modernity Currents" section + the Four-Stage Filter diagnostic, sourced to Rao DM I and DM II.
- Cross-reference: matiswiki `divergence-machine.md` §"Diagnostic Heuristic: The Four-Stage Filter" — confirms the enum is treated as closed (a phenomenon must be filtered against all four before being admitted to `divergentism`).
- Secondary corroboration: WebSearch result Deric Bownds' summary at `mindblog.dericbownds.net/2026/01/venkatesh-raos-world-machines.html` (independent secondary source).
