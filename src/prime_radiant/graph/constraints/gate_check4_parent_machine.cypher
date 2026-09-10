// gate_check4_parent_machine — scripts/gate_cards.py check 4 (§12.1.6, both directions)
// and validators._validate_cross_era_targets (its cross-era half).
// A cross-era coupling must target a DIFFERENT parent_machine; an intra-era coupling
// must target the SAME one. rule = cross_era_same_parent | intra_era_diff_parent.
MATCH (s:Machine)-[c:CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE NOT t.is_stub AND s.parent_machine = t.parent_machine
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst,
       'cross_era_same_parent' AS rule, s.parent_machine AS src_parent, t.parent_machine AS dst_parent
UNION ALL
MATCH (s:Machine)-[c:COUPLES_TO]->(t:Machine)
WHERE NOT t.is_stub AND s.parent_machine <> t.parent_machine
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst,
       'intra_era_diff_parent' AS rule, s.parent_machine AS src_parent, t.parent_machine AS dst_parent
