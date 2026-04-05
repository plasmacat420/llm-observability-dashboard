import pytest
from httpx import AsyncClient


def make_log(**kwargs):
    base = {
        "model": "gpt-4o",
        "provider": "openai",
        "prompt": "Test prompt",
        "response": "Test response",
        "prompt_tokens": 100,
        "completion_tokens": 50,
        "total_tokens": 150,
        "cost_usd": 0.001,
        "latency_ms": 500,
        "status": "success",
        "app_name": "test-app",
    }
    base.update(kwargs)
    return base


@pytest.mark.asyncio
async def test_summary_metrics(client: AsyncClient):
    logs = [make_log(cost_usd=0.01, total_tokens=200) for _ in range(5)]
    await client.post("/api/logs/batch", json=logs)

    resp = await client.get("/api/analytics/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_calls"] >= 5
    assert data["total_cost_usd"] >= 0.05
    assert "avg_latency_ms" in data
    assert "error_rate_pct" in data
    assert "total_tokens" in data


@pytest.mark.asyncio
async def test_cost_by_day(client: AsyncClient):
    from datetime import datetime, timedelta

    today = datetime.utcnow().date().isoformat()
    yesterday = (datetime.utcnow().date() - timedelta(days=1)).isoformat()
    two_days_ago = (datetime.utcnow().date() - timedelta(days=2)).isoformat()

    logs = [
        make_log(timestamp=f"{today}T12:00:00", cost_usd=0.01),
        make_log(timestamp=f"{yesterday}T12:00:00", cost_usd=0.02),
        make_log(timestamp=f"{two_days_ago}T12:00:00", cost_usd=0.03),
    ]
    await client.post("/api/logs/batch", json=logs)

    resp = await client.get("/api/analytics/cost")
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert len(data) >= 3
    dates = [d["date"] for d in data]
    assert today in dates
    assert yesterday in dates
    assert two_days_ago in dates


@pytest.mark.asyncio
async def test_latency_by_model(client: AsyncClient):
    logs = [make_log(model="gpt-4o", latency_ms=500) for _ in range(10)]
    logs += [make_log(model="gpt-4o", latency_ms=1000) for _ in range(10)]
    await client.post("/api/logs/batch", json=logs)

    resp = await client.get("/api/analytics/latency")
    assert resp.status_code == 200
    data = resp.json()["data"]
    gpt4o = next((d for d in data if d["model"] == "gpt-4o"), None)
    assert gpt4o is not None
    assert gpt4o["p50"] >= 500
    assert gpt4o["p95"] >= 900
    assert gpt4o["p99"] >= 950


@pytest.mark.asyncio
async def test_model_distribution(client: AsyncClient):
    logs = [make_log(model="gpt-4o") for _ in range(4)]
    logs += [make_log(model="gpt-4o-mini") for _ in range(6)]
    await client.post("/api/logs/batch", json=logs)

    resp = await client.get("/api/analytics/models")
    assert resp.status_code == 200
    data = resp.json()["data"]
    total_pct = sum(d["pct"] for d in data)
    assert abs(total_pct - 100.0) < 1.0


@pytest.mark.asyncio
async def test_error_rate(client: AsyncClient):
    success_logs = [make_log(status="success") for _ in range(95)]
    error_logs = [make_log(status="error", error_message="Timeout") for _ in range(5)]
    await client.post("/api/logs/batch", json=success_logs[:50])
    await client.post("/api/logs/batch", json=success_logs[50:])
    await client.post("/api/logs/batch", json=error_logs)

    resp = await client.get("/api/analytics/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert abs(data["error_rate_pct"] - 5.0) < 1.0
