// validate_lineage_dag — validators._validate_lineage_dag (§12.1.13): successor_of edges
// must form a DAG. Every Machine that lies on a SUCCEEDS cycle is returned once.
// (The Python side raises on the FIRST cycle found; this returns every node on every cycle.)
// 30 is Ladybug 0.20.3's HARD ceiling on a recursive upper bound, not a tuning choice:
// `*1..40` is rejected at bind time with "Upper bound of rel exceeds maximum: 30".
MATCH (a:Machine)-[:SUCCEEDS*1..30]->(a)
RETURN DISTINCT a.id AS src, CAST(NULL AS STRING) AS coupling_id, a.id AS dst, 'lineage_cycle' AS rule
