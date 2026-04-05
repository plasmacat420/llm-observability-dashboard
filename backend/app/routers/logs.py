import json
from typing import Optional

import aiosqlite
from fastapi import APIRouter, Depends, HTTPException, Query
from loguru import logger

from ..config import settings
from ..database import get_db
from ..models import LogEntry

router = APIRouter(prefix="/api/logs", tags=["logs"])

COST_PER_1K_TOKENS = {
    "gpt-4o": {"prompt": 0.005, "completion": 0.015},
    "gpt-4o-mini": {"prompt": 0.000150, "completion": 0.000600},
    "gpt-3.5-turbo": {"prompt": 0.0005, "completion": 0.0015},
    "claude-3-5-sonnet": {"prompt": 0.003, "completion": 0.015},
    "claude-3-haiku": {"prompt": 0.00025, "completion": 0.00125},
    "llama-3.3-70b": {"prompt": 0.00059, "completion": 0.00079},
}
DEFAULT_COST_PER_1K = {"prompt": 0.002, "completion": 0.002}


def calculate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    rates = COST_PER_1K_TOKENS.get(model, DEFAULT_COST_PER_1K)
    return (prompt_tokens / 1000 * rates["prompt"]) + (
        completion_tokens / 1000 * rates["completion"]
    )


async def insert_log(db: aiosqlite.Connection, entry: LogEntry) -> None:
    if entry.cost_usd == 0.0 and (entry.prompt_tokens > 0 or entry.completion_tokens > 0):
        entry.cost_usd = calculate_cost(entry.model, entry.prompt_tokens, entry.completion_tokens)
    if entry.total_tokens == 0:
        entry.total_tokens = entry.prompt_tokens + entry.completion_tokens

    await db.execute(
        """INSERT INTO llm_logs
           (id, timestamp, model, provider, prompt, response, prompt_tokens,
            completion_tokens, total_tokens, cost_usd, latency_ms, status,
            error_message, tags, metadata, app_name)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (
            entry.id,
            entry.timestamp,
            entry.model,
            entry.provider,
            entry.prompt,
            entry.response,
            entry.prompt_tokens,
            entry.completion_tokens,
            entry.total_tokens,
            entry.cost_usd,
            entry.latency_ms,
            entry.status,
            entry.error_message,
            json.dumps(entry.tags),
            json.dumps(entry.metadata),
            entry.app_name,
        ),
    )
    await db.commit()


@router.post("", status_code=201)
async def create_log(entry: LogEntry, db: aiosqlite.Connection = Depends(get_db)):
    try:
        await insert_log(db, entry)
        return {"id": entry.id, "status": "created"}
    except Exception as e:
        logger.error(f"Failed to insert log: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await db.close()


@router.post("/batch", status_code=201)
async def create_logs_batch(entries: list[LogEntry], db: aiosqlite.Connection = Depends(get_db)):
    if len(entries) > 100:
        raise HTTPException(status_code=400, detail="Max 100 logs per batch")
    try:
        ids = []
        for entry in entries:
            await insert_log(db, entry)
            ids.append(entry.id)
        return {"ids": ids, "count": len(ids)}
    except Exception as e:
        logger.error(f"Batch insert failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await db.close()


@router.get("")
async def list_logs(
    model: Optional[str] = Query(None),
    provider: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        conditions = []
        params: list = []

        if model:
            conditions.append("model = ?")
            params.append(model)
        if provider:
            conditions.append("provider = ?")
            params.append(provider)
        if status:
            conditions.append("status = ?")
            params.append(status)
        if app_name:
            conditions.append("app_name = ?")
            params.append(app_name)
        if start_date:
            conditions.append("timestamp >= ?")
            params.append(start_date)
        if end_date:
            conditions.append("timestamp <= ?")
            params.append(end_date)
        if search:
            conditions.append("(prompt LIKE ? OR response LIKE ?)")
            params.extend([f"%{search}%", f"%{search}%"])

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

        count_cur = await db.execute(f"SELECT COUNT(*) FROM llm_logs {where}", params)
        total_row = await count_cur.fetchone()
        total = total_row[0] if total_row else 0

        offset = (page - 1) * page_size
        cur = await db.execute(
            f"SELECT * FROM llm_logs {where} ORDER BY timestamp DESC LIMIT ? OFFSET ?",
            params + [page_size, offset],
        )
        rows = await cur.fetchall()

        logs = []
        for row in rows:
            d = dict(row)
            d["tags"] = json.loads(d.get("tags") or "[]")
            d["metadata"] = json.loads(d.get("metadata") or "{}")
            logs.append(d)

        return {
            "logs": logs,
            "total": total,
            "page": page,
            "pages": max(1, (total + page_size - 1) // page_size),
        }
    finally:
        await db.close()


@router.get("/{log_id}")
async def get_log(log_id: str, db: aiosqlite.Connection = Depends(get_db)):
    try:
        cur = await db.execute("SELECT * FROM llm_logs WHERE id = ?", (log_id,))
        row = await cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Log not found")
        d = dict(row)
        d["tags"] = json.loads(d.get("tags") or "[]")
        d["metadata"] = json.loads(d.get("metadata") or "{}")
        return d
    finally:
        await db.close()


@router.delete("/purge")
async def purge_old_logs(db: aiosqlite.Connection = Depends(get_db)):
    try:
        from datetime import datetime, timedelta

        cutoff = (datetime.utcnow() - timedelta(days=settings.LOG_RETENTION_DAYS)).isoformat()
        cur = await db.execute("DELETE FROM llm_logs WHERE timestamp < ?", (cutoff,))
        await db.commit()
        return {"deleted": cur.rowcount}
    finally:
        await db.close()
