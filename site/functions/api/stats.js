// GET /api/stats  →  { all_time_cost_usd, today_cost_usd, all_time_queries,
//                       today_queries, source }
//
// Aggregates the D1 query_log (queries table). Requires env.QUERY_LOG_DB
// binding; returns nulls if not bound so the browser can hide gracefully.

export async function onRequestGet({ env }) {
    if (!env.QUERY_LOG_DB) {
        return json({
            all_time_cost_usd: null,
            today_cost_usd: null,
            all_time_queries: null,
            today_queries: null,
            source: "none",
            note: "D1 binding QUERY_LOG_DB not configured",
        });
    }
    try {
        const allTime = await env.QUERY_LOG_DB
            .prepare(`SELECT COALESCE(SUM(cost_usd), 0) AS cost,
                             COUNT(*) AS n
                      FROM queries`)
            .first();
        const today = await env.QUERY_LOG_DB
            .prepare(`SELECT COALESCE(SUM(cost_usd), 0) AS cost,
                             COUNT(*) AS n
                      FROM queries
                      WHERE date(ts) = date('now')`)
            .first();
        return json({
            all_time_cost_usd: Number((allTime?.cost || 0).toFixed(6)),
            today_cost_usd: Number((today?.cost || 0).toFixed(6)),
            all_time_queries: allTime?.n || 0,
            today_queries: today?.n || 0,
            source: "d1",
        });
    } catch (e) {
        return json({ error: String(e?.message ?? e) }, 500);
    }
}

function json(body, status = 200) {
    return new Response(JSON.stringify(body), {
        status,
        headers: {
            "Content-Type": "application/json; charset=utf-8",
            "Cache-Control": "no-cache",
        },
    });
}
