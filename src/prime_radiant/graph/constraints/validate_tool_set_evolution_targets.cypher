// validate_tool_set_evolution_targets — validators._validate_tool_set_evolution_targets
// (§12.2.7): a tool_set_evolution_of coupling (either family) must target a card that
// shares the source's identity_lineage_id. A missing source lineage is a violation; a
// missing TARGET lineage counts as "does not share" (coalesce), matching the Python `!=`.
MATCH (s:Machine)-[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE c.kind = 'tool_set_evolution_of' AND NOT t.is_stub
  AND (s.identity_lineage_id IS NULL OR s.identity_lineage_id <> coalesce(t.identity_lineage_id, ''))
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst, 'lineage_mismatch' AS rule,
       label(c) AS family, s.identity_lineage_id AS src_lineage, t.identity_lineage_id AS dst_lineage
