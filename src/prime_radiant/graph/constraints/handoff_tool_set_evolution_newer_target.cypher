// handoff_tool_set_evolution_newer_target — HANDOFF_2026-08-27 finding: "7 of 8
// tool_set_evolution_of edges point at a target NEWER than the source" ("I am a tool-set
// evolution of something that came after me"). No Python check exists for this yet.
MATCH (s:Machine)-[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE c.kind = 'tool_set_evolution_of' AND NOT t.is_stub AND t.t_active_start > s.t_active_start
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst, 'target_newer_than_source' AS rule,
       label(c) AS family, s.t_active_start AS src_start, t.t_active_start AS dst_start
