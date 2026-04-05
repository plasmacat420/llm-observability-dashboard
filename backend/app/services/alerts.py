import aiosqlite

OPERATORS = {
    "gt": lambda a, b: a > b,
    "lt": lambda a, b: a < b,
    "gte": lambda a, b: a >= b,
    "lte": lambda a, b: a <= b,
}


async def evaluate_alerts(db: aiosqlite.Connection) -> list[dict]:
    cur = await db.execute("SELECT * FROM alert_rules WHERE enabled = 1")
    rules = await cur.fetchall()
    results = []

    for rule in rules:
        rule_dict = dict(rule)
        metric = rule_dict["metric"]
        operator = rule_dict["operator"]
        threshold = rule_dict["threshold"]
        window = rule_dict["window_minutes"]

        value = await _get_metric_value(db, metric, window)
        op_fn = OPERATORS.get(operator)
        triggered = op_fn(value, threshold) if op_fn else False

        results.append(
            {
                "id": rule_dict["id"],
                "name": rule_dict["name"],
                "metric": metric,
                "operator": operator,
                "threshold": threshold,
                "window_minutes": window,
                "current_value": round(value, 4),
                "triggered": triggered,
            }
        )
    return results


async def _get_metric_value(db: aiosqlite.Connection, metric: str, window_minutes: int) -> float:
    from datetime import datetime, timedelta

    since = (datetime.utcnow() - timedelta(minutes=window_minutes)).isoformat()

    if metric == "cost_per_hour":
        cur = await db.execute(
            "SELECT COALESCE(SUM(cost_usd), 0) FROM llm_logs WHERE timestamp >= ?",
            (since,),
        )
        row = await cur.fetchone()
        total = row[0] or 0.0
        return total / (window_minutes / 60.0)

    elif metric == "error_rate":
        cur = await db.execute(
            """SELECT
               SUM(CASE WHEN status='error' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0)
               FROM llm_logs WHERE timestamp >= ?""",
            (since,),
        )
        row = await cur.fetchone()
        return row[0] or 0.0

    elif metric == "latency_p95":
        cur = await db.execute(
            "SELECT latency_ms FROM llm_logs WHERE timestamp >= ? ORDER BY latency_ms",
            (since,),
        )
        rows = await cur.fetchall()
        latencies = [r[0] for r in rows]
        if not latencies:
            return 0.0
        idx = min(int(len(latencies) * 0.95), len(latencies) - 1)
        return latencies[idx]

    elif metric == "total_tokens":
        cur = await db.execute(
            "SELECT COALESCE(SUM(total_tokens), 0) FROM llm_logs WHERE timestamp >= ?",
            (since,),
        )
        row = await cur.fetchone()
        return row[0] or 0.0

    return 0.0
