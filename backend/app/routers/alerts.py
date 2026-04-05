import aiosqlite
from fastapi import APIRouter, Depends, HTTPException

from ..database import get_db
from ..models import AlertRule
from ..services.alerts import evaluate_alerts

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("")
async def list_alerts(db: aiosqlite.Connection = Depends(get_db)):
    try:
        cur = await db.execute("SELECT * FROM alert_rules ORDER BY created_at DESC")
        rows = await cur.fetchall()
        return [dict(r) for r in rows]
    finally:
        await db.close()


@router.post("", status_code=201)
async def create_alert(rule: AlertRule, db: aiosqlite.Connection = Depends(get_db)):
    try:
        await db.execute(
            """INSERT INTO alert_rules (id, name, metric, operator, threshold, window_minutes, enabled, created_at)
               VALUES (?,?,?,?,?,?,?,?)""",
            (
                rule.id,
                rule.name,
                rule.metric,
                rule.operator,
                rule.threshold,
                rule.window_minutes,
                1 if rule.enabled else 0,
                rule.created_at,
            ),
        )
        await db.commit()
        return {"id": rule.id, "status": "created"}
    finally:
        await db.close()


@router.put("/{alert_id}")
async def update_alert(alert_id: str, rule: AlertRule, db: aiosqlite.Connection = Depends(get_db)):
    try:
        cur = await db.execute("SELECT id FROM alert_rules WHERE id = ?", (alert_id,))
        if not await cur.fetchone():
            raise HTTPException(status_code=404, detail="Alert not found")
        await db.execute(
            """UPDATE alert_rules
               SET name=?, metric=?, operator=?, threshold=?, window_minutes=?, enabled=?
               WHERE id=?""",
            (
                rule.name,
                rule.metric,
                rule.operator,
                rule.threshold,
                rule.window_minutes,
                1 if rule.enabled else 0,
                alert_id,
            ),
        )
        await db.commit()
        return {"id": alert_id, "status": "updated"}
    finally:
        await db.close()


@router.delete("/{alert_id}")
async def delete_alert(alert_id: str, db: aiosqlite.Connection = Depends(get_db)):
    try:
        cur = await db.execute("SELECT id FROM alert_rules WHERE id = ?", (alert_id,))
        if not await cur.fetchone():
            raise HTTPException(status_code=404, detail="Alert not found")
        await db.execute("DELETE FROM alert_rules WHERE id = ?", (alert_id,))
        await db.commit()
        return {"status": "deleted"}
    finally:
        await db.close()


@router.get("/evaluate")
async def evaluate(db: aiosqlite.Connection = Depends(get_db)):
    try:
        results = await evaluate_alerts(db)
        return {"results": results, "triggered": sum(1 for r in results if r["triggered"])}
    finally:
        await db.close()
