# Plan — Cross-Era Validation Scorecard (Wave 7)

Date: 2026-05-25

## 10 Provisional Scorecard Items

### MM→DM Hindcasts (historically resolved)

| # | Seed Machine (MM) | Predicted DM Emergence | Observation Year | Cross-Era Coupling |
|---|---|---|---|---|
| H1 | Telephone Network (AT&T circuit-switched) | Internet TCP/IP packet routing | 1985 | substrate_jump |
| H2 | Corporate Mainframe (IBM centralized) | Linux open-source OS | 1987 | heretic_within |
| H3 | Brick-and-mortar retail (Sears catalogue) | Amazon e-commerce | 1993 | byproduct_inversion |
| H4 | Cable TV broadcast network | Netflix streaming | 1995 | succession_displacement |
| H5 | Pager / corporate telecom | Smartphone (iPhone 2007) | 1999 | crypto_continuation |

**Notes on coupling type requirements:**
- H1 must use `substrate_jump` (required by brief)
- H5 must use `crypto_continuation` lineage (required by brief)

### DM→LM Hold-outs (open, resolve by stated horizon)

| # | Seed Machine (DM) | Predicted LM Emergence | Observation Year | Horizon |
|---|---|---|---|---|
| P1 | Cloud computing (AWS) | Ambient AI inference utility | 2024 | 2030 |
| P2 | Social media graph (Facebook/Twitter) | Decentralized identity protocol | 2024 | 2032 |
| P3 | Search engine (Google) | Open-source LLM ecosystem | 2024 | 2029 |
| P4 | Smartphone platform (iOS/Android) | Bio-digital health interface | 2024 | 2035 |
| P5 | Streaming media (Netflix/Spotify) | Personalized generative media | 2024 | 2030 |

---

## Sources Plan

### Will read myself (web fetch / short):
- Wikipedia: Internet/ARPANET history → adoption chronology
- Wikipedia: iPhone launch 2007 + Palm/Treo predecessors
- Wikipedia: Netflix streaming history (2007 launch)
- Wikipedia: Wikipedia/MediaWiki founding (2001)
- Stratechery: contemporary LM candidates (Ben Thompson essays)
- Web search: Bitcoin/decentralized identity emergence dates
- Spotify founding and streaming launch dates (2008)

### Will delegate to sub-subagents (long content):
1. **Tetlock long-horizon calibration** — Mellers et al. 2014 *Psychological Science*, Tetlock 2017 commentary → `notes/long-horizon-calibration.md`
2. **AWS emergence** — Brad Stone *The Everything Store* context, Jassy interviews, EC2 history → `notes/aws-emergence.md`
3. **Linux + open-source** — RMS/Linus heretic-finder signatures, GPL as protocol, pre-1991 context → `notes/linux-emergence.md`
4. **GenAI platforms 2022+** — scaling laws, OpenAI/Anthropic history, DM→LM signals circa 2015 → `notes/genai-platforms.md`

### Files I must read directly (project docs):
1. WHAT_THIS_IS.md
2. RESEARCH_AUDIT_BRIEF.md (§6.4)
3. MVP_PLAN.md (§4)
4. research/README.md
5. research/00-world-machines-eras/findings.md
6. brief.md (my brief)
7. research/07-foresight-methodology/tetlock-superforecasting/findings.md
8. research/02-causal-substrate/framework-native-generators/findings.md
9. research/03-cyclical-dynamics/geels-multi-level-perspective/findings.md
10. research/03-cyclical-dynamics/perez-techno-economic/findings.md
11. research/01-ontology/cross-era-coupling-typology/findings.md
12. research/01-ontology/machine-substitution-lineage/findings.md
13. research/09-atlas/dm-mm-industrial-stubs/findings.md
14. prime_radiant/schema.py (key sections)
15. matiswiki essays (modernity/divergence/liveness machine concepts)

---

## Execution Order

1. Write this plan (done)
2. Read all required project docs (parallel where possible)
3. Spawn 4 sub-subagents for long content
4. Fetch short web content myself
5. Write synthesis notes per source
6. Compose findings.md from notes files
7. Write STATUS.md
8. Commit
