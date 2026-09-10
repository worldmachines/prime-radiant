// handoff_inverted_window — HANDOFF_2026-08-27 open item 1: a window whose start is after
// its end (tokyo-stock-exchange -> amsterdam-bourse [1878, 1795]). Independent real defect;
// no Python check exists for it yet.
MATCH (s:Machine)-[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE c.t_to IS NOT NULL AND c.t_from > c.t_to
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst, 'inverted_window' AS rule,
       label(c) AS family, c.kind AS kind, c.t_from AS t_from, c.t_to AS t_to
