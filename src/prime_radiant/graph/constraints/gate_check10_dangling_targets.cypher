// gate_check10_dangling_targets — scripts/gate_cards.py check 10 (soft) and the
// handoff's "13 dangling target_ids". A target that is not a card exists in the graph
// only as a stub Machine (is_stub = true), minted at load so the edge stays loadable.
// rule = intra | cross_era (which coupling list the edge came from).
MATCH (s:Machine)-[c:COUPLES_TO|CROSS_ERA_COUPLES_TO]->(t:Machine)
WHERE t.is_stub
RETURN s.id AS src, c.coupling_id AS coupling_id, t.id AS dst,
       CASE WHEN label(c) = 'COUPLES_TO' THEN 'intra' ELSE 'cross_era' END AS rule, c.kind AS kind
