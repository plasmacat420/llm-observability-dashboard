from typing import Optional

import aiosqlite
from fastapi import APIRouter, Depends, Query

from ..database import get_db
from ..services.analytics import (
    get_cost_by_day,
    get_error_rate_by_day,
    get_latency_by_model,
    get_model_distribution,
    get_summary_metrics,
    get_token_usage_by_day,
)

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/summary")
async def summary(
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        return await get_summary_metrics(db, app_name, start_date, end_date)
    finally:
        await db.close()


@router.get("/cost")
async def cost(
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        data = await get_cost_by_day(db, app_name, start_date, end_date)
        return {"data": data}
    finally:
        await db.close()


@router.get("/latency")
async def latency(
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        data = await get_latency_by_model(db, app_name, start_date, end_date)
        return {"data": data}
    finally:
        await db.close()


@router.get("/models")
async def models(
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        data = await get_model_distribution(db, app_name, start_date, end_date)
        return {"data": data}
    finally:
        await db.close()


@router.get("/errors")
async def errors(
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        data = await get_error_rate_by_day(db, app_name, start_date, end_date)
        return {"data": data}
    finally:
        await db.close()


@router.get("/tokens")
async def tokens(
    app_name: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: aiosqlite.Connection = Depends(get_db),
):
    try:
        data = await get_token_usage_by_day(db, app_name, start_date, end_date)
        return {"data": data}
    finally:
        await db.close()
