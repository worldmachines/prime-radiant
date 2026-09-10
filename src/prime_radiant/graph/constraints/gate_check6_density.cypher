// gate_check6_density — §B.3 density floors, three rules:
//   dm_ge1_mm    gate check 6 AND validators._validate_dm_cross_era_to_mm (§12.2.1):
//                a DM card needs >= 1 cross-era coupling to an ON-DISK MM card.
//   lm_ge3_ondisk gate check 6: an LM card needs >= 3 cross-era couplings to on-disk cards.
//   lm_ge3_mm_dm validators._validate_lm_cross_era_to_mm_dm (§12.2.2): same, but the
//                targets must be MM or DM (the two rules differ only when an LM card
//                cross-era-couples to another LM card, itself a check-4 violation).
// `count` carries the observed number.
MATCH (s:Machine) WHERE NOT s.is_stub AND s.parent_machine = 'DM'
OPTIONAL MATCH (s)-[c:CROSS_ERA_COUPLES_TO]->(t:Machine) WHERE NOT t.is_stub AND t.parent_machine = 'MM'
WITH s, count(c) AS n WHERE n < 1
RETURN s.id AS src, CAST(NULL AS STRING) AS coupling_id, CAST(NULL AS STRING) AS dst, 'dm_ge1_mm' AS rule, n AS count
UNION ALL
MATCH (s:Machine) WHERE NOT s.is_stub AND s.parent_machine = 'LM'
OPTIONAL MATCH (s)-[c:CROSS_ERA_COUPLES_TO]->(t:Machine) WHERE NOT t.is_stub
WITH s, count(c) AS n WHERE n < 3
RETURN s.id AS src, CAST(NULL AS STRING) AS coupling_id, CAST(NULL AS STRING) AS dst, 'lm_ge3_ondisk' AS rule, n AS count
UNION ALL
MATCH (s:Machine) WHERE NOT s.is_stub AND s.parent_machine = 'LM'
OPTIONAL MATCH (s)-[c:CROSS_ERA_COUPLES_TO]->(t:Machine) WHERE NOT t.is_stub AND t.parent_machine IN ['MM', 'DM']
WITH s, count(c) AS n WHERE n < 3
RETURN s.id AS src, CAST(NULL AS STRING) AS coupling_id, CAST(NULL AS STRING) AS dst, 'lm_ge3_mm_dm' AS rule, n AS count
