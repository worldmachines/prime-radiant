// gate_check3_empty_window — scripts/gate_cards.py check 3, TWO-SIDED (§B.3.1):
// the window start may not postdate the target's t_active_end NOR the source's own
// (nulls are open-ended and never fire).
// The inheritance-family exemption (schema.py family (2)) is the per-edge property
// co_liveness_required, set at load time from parameters_graph.yml. Run with
// $apply_exemption = false to reproduce the un-exempted gate (its documented limitation).
// rule = target_end | own_end.
MATCH (s:Machine)-[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE NOT t.is_stub AND c.t_from IS NOT NULL
  AND (NOT $apply_exemption OR c.co_liveness_required)
WITH s, c, t,
     CASE WHEN c.t_from > t.t_active_end THEN 'target_end' END AS tgt,
     CASE WHEN c.t_from > s.t_active_end THEN 'own_end' END AS own
UNWIND [tgt, own] AS rule
WITH s, c, t, rule WHERE rule IS NOT NULL
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst, rule,
       label(c) AS family, c.kind AS kind, c.t_from AS t_from, c.co_liveness_required AS co_liveness_required
