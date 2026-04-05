import pytest
from httpx import AsyncClient


def make_log(**kwargs):
    base = {
        "model": "gpt-4o",
        "provider": "openai",
        "prompt": "Hello world",
        "response": "Hi there",
        "prompt_tokens": 10,
        "completion_tokens": 5,
        "latency_ms": 500,
        "status": "success",
        "app_name": "test-app",
    }
    base.update(kwargs)
    return base


@pytest.mark.asyncio
async def test_create_log_success(client: AsyncClient):
    payload = make_log()
    resp = await client.post("/api/logs", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert "id" in data
    assert data["status"] == "created"


@pytest.mark.asyncio
async def test_create_log_auto_cost(client: AsyncClient):
    payload = make_log(prompt_tokens=1000, completion_tokens=500, cost_usd=0.0)
    resp = await client.post("/api/logs", json=payload)
    assert resp.status_code == 201
    log_id = resp.json()["id"]

    detail = await client.get(f"/api/logs/{log_id}")
    assert detail.status_code == 200
    log = detail.json()
    # gpt-4o: 1000 prompt * 0.005/1k + 500 completion * 0.015/1k = 0.005 + 0.0075 = 0.0125
    assert abs(log["cost_usd"] - 0.0125) < 0.0001


@pytest.mark.asyncio
async def test_create_log_batch(client: AsyncClient):
    logs = [make_log(prompt=f"Prompt {i}") for i in range(10)]
    resp = await client.post("/api/logs/batch", json=logs)
    assert resp.status_code == 201
    data = resp.json()
    assert data["count"] == 10
    assert len(data["ids"]) == 10


@pytest.mark.asyncio
async def test_get_logs_pagination(client: AsyncClient):
    logs = [make_log(prompt=f"Pagination test {i}") for i in range(25)]
    await client.post("/api/logs/batch", json=logs)

    resp = await client.get("/api/logs?page=1&page_size=10")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["logs"]) == 10
    assert data["total"] >= 25


@pytest.mark.asyncio
async def test_get_logs_filter_by_model(client: AsyncClient):
    await client.post("/api/logs", json=make_log(model="gpt-4o", prompt="gpt4o test"))
    await client.post("/api/logs", json=make_log(model="gpt-4o-mini", prompt="mini test"))
    await client.post("/api/logs", json=make_log(model="gpt-4o", prompt="another gpt4o"))

    resp = await client.get("/api/logs?model=gpt-4o")
    assert resp.status_code == 200
    data = resp.json()
    assert all(log["model"] == "gpt-4o" for log in data["logs"])


@pytest.mark.asyncio
async def test_get_logs_filter_by_status(client: AsyncClient):
    await client.post("/api/logs", json=make_log(status="success", prompt="success log"))
    await client.post(
        "/api/logs",
        json=make_log(status="error", prompt="error log", error_message="Timeout"),
    )

    resp = await client.get("/api/logs?status=error")
    assert resp.status_code == 200
    data = resp.json()
    assert all(log["status"] == "error" for log in data["logs"])


@pytest.mark.asyncio
async def test_get_single_log(client: AsyncClient):
    payload = make_log(prompt="Specific log for retrieval")
    create_resp = await client.post("/api/logs", json=payload)
    log_id = create_resp.json()["id"]

    resp = await client.get(f"/api/logs/{log_id}")
    assert resp.status_code == 200
    log = resp.json()
    assert log["id"] == log_id
    assert log["prompt"] == "Specific log for retrieval"


@pytest.mark.asyncio
async def test_get_single_log_not_found(client: AsyncClient):
    resp = await client.get("/api/logs/nonexistent-id-xyz")
    assert resp.status_code == 404
