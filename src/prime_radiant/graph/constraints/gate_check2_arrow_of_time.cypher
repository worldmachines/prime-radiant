// gate_check2_arrow_of_time — scripts/gate_cards.py check 2 (§8.1, BOTH directions).
// A coupling's window may not open before EITHER endpoint became active.
// rule = own_start | target_start. Dangling targets are skipped, as the gate does.
MATCH (s:Machine)-[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE NOT t.is_stub AND c.t_from IS NOT NULL
WITH s, c, t,
     CASE WHEN c.t_from < s.t_active_start THEN 'own_start' END AS own,
     CASE WHEN c.t_from < t.t_active_start THEN 'target_start' END AS tgt
UNWIND [own, tgt] AS rule
WITH s, c, t, rule WHERE rule IS NOT NULL
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst, rule,
       label(c) AS family, c.kind AS kind, c.t_from AS t_from
