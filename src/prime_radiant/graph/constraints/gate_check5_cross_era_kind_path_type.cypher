// gate_check5_cross_era_kind_path_type — scripts/gate_cards.py check 5.
// Every cross-era coupling must carry both a kind and a path_type. Runs before the
// dangling-target skip in the gate, so stub targets are NOT excluded here.
// rule = missing_kind | missing_path_type.
MATCH (s:Machine)-[c:CROSS_ERA_COUPLES_TO]->(t:Machine)
WITH s, c, t,
     CASE WHEN c.kind IS NULL OR c.kind = '' THEN 'missing_kind' END AS k,
     CASE WHEN c.path_type IS NULL OR c.path_type = '' THEN 'missing_path_type' END AS p
UNWIND [k, p] AS rule
WITH s, c, t, rule WHERE rule IS NOT NULL
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst, rule
