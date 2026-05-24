# STATUS: Wave 6 — DM and MM-Industrial Machine-Card Stub Atlas

## Pass/Fail Checklist

### Deliverable count
- [x] 40 MM-industrial-era Machine-Card stubs produced (MM-01 through MM-40)
- [x] 40 DM-era Machine-Card stubs produced (DM-01 through DM-40)
- [x] Total: 80 stubs

### Notes discipline
- [x] 10 cluster notes files written (cluster-01 through cluster-10)
- [x] Stubs composed by re-reading notes files — no fabrication from context memory
- [x] [UNKNOWN] markers used where specific figures unconfirmed (Gosplan per-barrel EROI figures)
- [x] [FROM-WEB] markers used in notes where web sources consulted

### Schema coverage (per stub)
- [x] `id` present for all 80 stubs
- [x] `motor` present for all 80; schema tension flagged where {pull|push|emergence} insufficient (flywheel, asymmetric platforms)
- [x] `heavy_or_light` present for all 80; ASYMMETRIC flag noted for two-sided platforms
- [x] `wallerstein_position` present for all 80; functional vs. geographic split flagged for TSMC, USSR VPK, ByteDance
- [x] `artifact_type_in_2026` present for all 80; `historical` gap flagged in schema-stress §3.2
- [x] `tep_paradigm` present for all 80; multi-paradigm gap flagged in §3.1
- [x] `optimization_target` present for all 80
- [x] `primary_inputs` (≥3) present for all 80
- [x] `primary_outputs` (≥3) present for all 80
- [x] `representative_couplings` (≥2) present for all 80
- [x] `wave0_state_variable_signature` (≥2 variables) present for all 80
- [x] `t_emerge` present for all 80
- [x] `t_active_start` present for all 80
- [x] `t_active_end` present for all 80 (NULL for ongoing; value for dissolved)

### Cross-era coverage
- [x] ≥1 MM→DM coupling per DM stub: confirmed (49 total cross-era couplings)
- [x] Non-Western count ≥6: 11 confirmed (Meiji, Qing, Ottoman, Indian Colonial Railway, Japanese Zaibatsu, ByteDance/TikTok, Tencent, Alibaba, SMIC, Chinese AI Labs, Belt-and-Road)

### Schema-stress report
- [x] §3.1 Field failures (5 issues documented with fix recommendations)
- [x] §3.2 Enum gaps (3 issues)
- [x] §3.3 Coupling topology gaps (3 issues)
- [x] §3.4 Class-vs-instance disagreements (7 issues)
- [x] §3.5 Granularity issues (4 issues)
- [x] §3.6 Cross-era coupling density (confirmed; 49 MM→DM couplings)
- [x] Total schema stress issues documented: 22

### Coverage report
- [x] TEP distribution across all paradigms (tep1 through tep6[EXTRAP])
- [x] Wallerstein distribution (core/semi_periphery/periphery/transitioning)
- [x] artifact_type distribution (live/energetic_zombie/intelligent_ghost/ennervated_necromancy/historical)

### Hard constraints
- [x] No .py, .ts, .json, or runnable code produced
- [x] brief.md not modified
- [x] findings.md, notes/*.md, STATUS.md only files written
- [x] All files under research/09-atlas/dm-mm-industrial-stubs/

## Known limitations

1. Cluster-07 sub-subagent exceeded word budget (~2,600 words vs. 1,400 requested). Extra detail retained as useful for findings composition.
2. Gosplan EROI per-barrel figures ($15/$14) cited in brief could not be confirmed by web sources; marked [UNKNOWN]. Do not use without Smil or Allen primary source.
3. Standard Oil successor count: brief stated 34; research found 39 (corrected in stub MM-09).
4. 5 stubs tagged `tep6_ai_biotech [EXTRAP]` — speculative regime assignments, clearly flagged per SYNTHESIS.md convention.
5. Several stub pairs warrant splitting into separate cards in the full atlas: Gold Standard (3 eras), ICANN/IETF/W3C (3 bodies), Bell Labs (light card inside Bell System heavy card), Chinese AI Labs (class + 3 instances), Stablecoin issuers (class + Tether + Circle instances).

## Branch
`agent/dm-mm-industrial-stubs`

## Commit
`Wave 6 findings: dm-mm-industrial-stubs atlas (80 stubs + schema-stress report; no code)`
