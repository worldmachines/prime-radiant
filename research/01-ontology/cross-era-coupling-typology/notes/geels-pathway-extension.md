# Notes: Geels MLP — Pathway Typology Extension (substrate_jump)

Source: `/Users/aneeshsathe/Code/prime-radiant/research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md`
Word budget: 500 words

## Geels 4-pathway typology (what I'm extending)

| Pathway | Niche readiness | Landscape pressure | What happens |
|---|---|---|---|
| `transformation` | LOW | MODERATE, gradual | Incumbents adapt internally; regime survives |
| `reconfiguration` | MEDIUM | SUSTAINED, ongoing | Symbiotic innovations absorbed; cumulative change |
| `technological_substitution` | HIGH | STRONG, discrete | Niche breaks through and replaces regime |
| `de_alignment_re_alignment` | LOW | STRONG, sudden | Collapse before niche ready; interregnum; multiple alternatives |

## Why `substrate_jump` is NOT covered by the 4 pathways

Geels's 4 pathways all operate WITHIN a single era's substrate (corporeal + social + cognitive in various proportions). None of them model the transition from corporeal-dominant to incorporeal-dominant substrate.

`substrate_jump` is distinct because:
1. It often looks like `technological_substitution` from outside — a new technology replaces an old one
2. BUT the INPUT/OUTPUT CATEGORIES change (not just the delivery mechanism)
3. AND the primary `machine_type` flips: corporeal → incorporeal
4. This triggers a LINEAGE BREAK (new card) not just a pathway change

## Detection criteria: substrate_jump vs. technological_substitution

| Criterion | `technological_substitution` | `substrate_jump` |
|---|---|---|
| Machine identity | Same card, new phase-snapshot | New card with `identity_lineage_id` |
| Input/output categories | Same categories, different delivery | New input/output categories appear |
| `machine_type` field | Stays `corporeal` | Flips to `incorporeal` (or adds incorporeal primary) |
| Substrate set | Same substrate (may add cognitive) | PRIMARY substrate changes |
| OPP persistence | Old OPP renegotiated | Old OPP cannot transfer to new machine |
| DeLanda signal | `reterritorialize` is sufficient | `line_of_flight` + new assemblage birth |
| Example | Steam-powered loom replaces hand loom | Streaming music replaces physical media |

## Three worked substrate_jump examples (for §3 of findings.md)

### 1. Music industry: vinyl → cassette → CD → streaming
- Vinyl, cassette, CD: all `machine_type: corporeal`. Same input/output categories (recorded performance → listener experience via physical object).
  - These are `technological_substitution` events within the same Machine card (music-distribution-physical, MM Day)
- STREAMING: `machine_type: incorporeal, substrate: cognitive + semiotic`
  - New input categories: licensing rights, API access, attention data (not physical pressing, not distribution trucks)
  - New output categories: algorithmic recommendation, playlist persistence, listener attention signal
  - New OPP: platform controls discovery, not physical retail
  - **This is a `substrate_jump`**: new card `music-distribution-platform` (DM Day) with `identity_lineage_id → music-distribution-physical`

### 2. Retail banking: branch → ATM → online → app
- Branch, ATM, online banking: progressive addition of digital channels to a corporeal core
  - Branches remain primary; ATMs and online are `reconfiguration` add-ons
  - Same input/output categories (deposit/withdraw/lend with physical identity verification)
- **Mobile app + biometric ID + AI credit scoring**:
  - Primary substrate shifts to incorporeal; physical branch becomes edge case
  - New input categories: behavioral data, social graph, real-time cash flow (not paper documents, not in-person verification)
  - New output categories: algorithmic credit scoring, embedded financial services in non-bank apps
  - **Substrate_jump**: new card `banking-platform` (DM→LM boundary) with lineage link

### 3. Postal mail → telegraph → email → messaging
- Postal mail: `corporeal`, physical letter delivery. Physical handwriting, physical transport.
- Telegraph: still `corporeal` primary (wires, relay stations, trained operators), but:
  - Input/output categories shift: message encoded as electrical pulses, requires operator translation
  - More `reconfiguration` than substitution within same functional type
- **Email**: `machine_type: incorporeal`; no physical delivery; message IS the medium
  - New input: text + digital identity; new output: searchable, archivable, forwardable
  - First true substrate_jump in this lineage
- **Messaging platforms** (WhatsApp, iMessage): 
  - Further substrate_jump from asynchronous text to synchronous real-time with presence signals, media, reactions, end-to-end encryption as platform-level property
  - Input/output categories again expand

## Key Geels variable for substrate_jump detection

`transition_pathway` enum extended with `substrate_jump`:
```
transition_pathway: enum {
  transformation |
  reconfiguration |
  technological_substitution |
  de_alignment_re_alignment |
  substrate_jump  # NEW: corporeal → incorporeal migration; triggers lineage break
}
```

Detection condition:
- `machine_type` of old machine = `corporeal`
- New machine's `machine_type` = `incorporeal` (or `incorporeal` becomes primary)
- Input/output type categories expand to include `information` / `semiotic` / `cognitive` where only `matter` / `energy` existed before

## Cross-era timing

`substrate_jump` tends to be cross-era:
- MM → DM boundary: most substrate jumps happen here (broadcasting, electronic banking, digital publishing)
- DM → LM boundary: substrate jumps involving AI as the incorporeal medium (LM machines where AI is the operational core)
