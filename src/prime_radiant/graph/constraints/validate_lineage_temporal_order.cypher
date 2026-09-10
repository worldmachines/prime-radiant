// validate_lineage_temporal_order — validators._validate_lineage_temporal_order
// (§12.1.13 extension): a predecessor must not start after its successor.
// (The Python side raises on the first violation; this returns all of them.)
MATCH (succ:Machine)-[:SUCCEEDS]->(pred:Machine)
WHERE NOT pred.is_stub AND pred.t_active_start > succ.t_active_start
RETURN succ.id AS src, CAST(NULL AS STRING) AS coupling_id, pred.id AS dst, 'lineage_temporal_order' AS rule,
       succ.t_active_start AS succ_start, pred.t_active_start AS pred_start
