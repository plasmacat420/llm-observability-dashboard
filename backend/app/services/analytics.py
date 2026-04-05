from typing import Optional

import aiosqlite


async def get_summary_metrics(
    db: aiosqlite.Connection,
    app_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> dict:
    from datetime import datetime, timedelta

    today = datetime.utcnow().date().isoformat()
    yesterday = (datetime.utcnow().date() - timedelta(days=1)).isoformat()

    def base_where(extra_conditions: list[str], params: list) -> tuple[str, list]:
        conditions = list(extra_conditions)
        p = list(params)
        if app_name:
            conditions.append("app_name = ?")
            p.append(app_name)
        if start_date:
            conditions.append("timestamp >= ?")
            p.append(start_date)
        if end_date:
            conditions.append("timestamp <= ?")
            p.append(end_date)
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
        return where, p

    where, params = base_where([], [])
    cur = await db.execute(
        f"""SELECT COUNT(*) as total_calls,
               COALESCE(SUM(cost_usd), 0) as total_cost,
               COALESCE(AVG(latency_ms), 0) as avg_latency,
               COALESCE(SUM(CASE WHEN status='error' THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 0) as error_rate,
               COALESCE(SUM(total_tokens), 0) as total_tokens
        FROM llm_logs {where}""",
        params,
    )
    row = await cur.fetchone()
    total_calls = row[0] or 0
    total_cost = row[1] or 0.0
    avg_latency = row[2] or 0.0
    error_rate = row[3] or 0.0
    total_tokens = row[4] or 0

    where_today, params_today = base_where(["DATE(timestamp) = ?"], [today])
    cur = await db.execute(
        f"SELECT COUNT(*), COALESCE(SUM(cost_usd),0) FROM llm_logs {where_today}",
        params_today,
    )
    row_today = await cur.fetchone()
    calls_today = row_today[0] or 0
    cost_today = row_today[1] or 0.0

    where_yest, params_yest = base_where(["DATE(timestamp) = ?"], [yesterday])
    cur = await db.execute(
        f"SELECT COUNT(*), COALESCE(SUM(cost_usd),0) FROM llm_logs {where_yest}",
        params_yest,
    )
    row_yest = await cur.fetchone()
    calls_yest = row_yest[0] or 0
    cost_yest = row_yest[1] or 0.0

    def pct_change(current, previous):
        if previous == 0:
            return 100.0 if current > 0 else 0.0
        return round((current - previous) / previous * 100, 1)

    return {
        "total_calls": total_calls,
        "total_cost_usd": round(total_cost, 4),
        "avg_latency_ms": round(avg_latency, 1),
        "error_rate_pct": round(error_rate, 2),
        "total_tokens": total_tokens,
        "calls_today": calls_today,
        "cost_today": round(cost_today, 4),
        "cost_change_pct": pct_change(cost_today, cost_yest),
        "calls_change_pct": pct_change(calls_today, calls_yest),
    }


async def get_cost_by_day(
    db: aiosqlite.Connection,
    app_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    from datetime import datetime, timedelta

    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=29)).date().isoformat()

    conditions = ["DATE(timestamp) >= ?"]
    params: list = [start_date]
    if app_name:
        conditions.append("app_name = ?")
        params.append(app_name)
    if end_date:
        conditions.append("DATE(timestamp) <= ?")
        params.append(end_date)

    where = "WHERE " + " AND ".join(conditions)
    cur = await db.execute(
        f"""SELECT DATE(timestamp) as date,
               COALESCE(SUM(cost_usd), 0) as cost_usd,
               COUNT(*) as calls
        FROM llm_logs {where}
        GROUP BY DATE(timestamp)
        ORDER BY date""",
        params,
    )
    rows = await cur.fetchall()
    return [{"date": r[0], "cost_usd": round(r[1], 4), "calls": r[2]} for r in rows]


async def get_latency_by_model(
    db: aiosqlite.Connection,
    app_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    conditions = []
    params: list = []
    if app_name:
        conditions.append("app_name = ?")
        params.append(app_name)
    if start_date:
        conditions.append("timestamp >= ?")
        params.append(start_date)
    if end_date:
        conditions.append("timestamp <= ?")
        params.append(end_date)
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    cur = await db.execute(
        f"SELECT model, latency_ms FROM llm_logs {where} ORDER BY model",
        params,
    )
    rows = await cur.fetchall()

    from collections import defaultdict

    model_latencies: dict[str, list] = defaultdict(list)
    for row in rows:
        model_latencies[row[0]].append(row[1])

    result = []
    for model, latencies in model_latencies.items():
        sorted_l = sorted(latencies)
        n = len(sorted_l)
        if n == 0:
            continue
        p50 = sorted_l[int(n * 0.50)]
        p95 = sorted_l[min(int(n * 0.95), n - 1)]
        p99 = sorted_l[min(int(n * 0.99), n - 1)]
        result.append({"model": model, "p50": p50, "p95": p95, "p99": p99})
    return result


async def get_model_distribution(
    db: aiosqlite.Connection,
    app_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    conditions = []
    params: list = []
    if app_name:
        conditions.append("app_name = ?")
        params.append(app_name)
    if start_date:
        conditions.append("timestamp >= ?")
        params.append(start_date)
    if end_date:
        conditions.append("timestamp <= ?")
        params.append(end_date)
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

    cur = await db.execute(
        f"""SELECT model, COUNT(*) as calls, COALESCE(SUM(cost_usd), 0) as cost_usd
        FROM llm_logs {where}
        GROUP BY model
        ORDER BY calls DESC""",
        params,
    )
    rows = await cur.fetchall()
    total = sum(r[1] for r in rows)
    return [
        {
            "model": r[0],
            "calls": r[1],
            "cost_usd": round(r[2], 4),
            "pct": round(r[1] / total * 100, 1) if total > 0 else 0,
        }
        for r in rows
    ]


async def get_error_rate_by_day(
    db: aiosqlite.Connection,
    app_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    from datetime import datetime, timedelta

    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=29)).date().isoformat()

    conditions = ["DATE(timestamp) >= ?"]
    params: list = [start_date]
    if app_name:
        conditions.append("app_name = ?")
        params.append(app_name)
    if end_date:
        conditions.append("DATE(timestamp) <= ?")
        params.append(end_date)
    where = "WHERE " + " AND ".join(conditions)

    cur = await db.execute(
        f"""SELECT DATE(timestamp) as date,
               SUM(CASE WHEN status='error' THEN 1 ELSE 0 END) as errors,
               COUNT(*) as total
        FROM llm_logs {where}
        GROUP BY DATE(timestamp)
        ORDER BY date""",
        params,
    )
    rows = await cur.fetchall()
    return [
        {
            "date": r[0],
            "errors": r[1],
            "total": r[2],
            "rate": round(r[1] / r[2] * 100, 2) if r[2] > 0 else 0,
        }
        for r in rows
    ]


async def get_token_usage_by_day(
    db: aiosqlite.Connection,
    app_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> list[dict]:
    from datetime import datetime, timedelta

    if not start_date:
        start_date = (datetime.utcnow() - timedelta(days=29)).date().isoformat()

    conditions = ["DATE(timestamp) >= ?"]
    params: list = [start_date]
    if app_name:
        conditions.append("app_name = ?")
        params.append(app_name)
    if end_date:
        conditions.append("DATE(timestamp) <= ?")
        params.append(end_date)
    where = "WHERE " + " AND ".join(conditions)

    cur = await db.execute(
        f"""SELECT DATE(timestamp) as date,
               COALESCE(SUM(prompt_tokens), 0) as prompt_tokens,
               COALESCE(SUM(completion_tokens), 0) as completion_tokens
        FROM llm_logs {where}
        GROUP BY DATE(timestamp)
        ORDER BY date""",
        params,
    )
    rows = await cur.fetchall()
    return [{"date": r[0], "prompt_tokens": r[1], "completion_tokens": r[2]} for r in rows]
