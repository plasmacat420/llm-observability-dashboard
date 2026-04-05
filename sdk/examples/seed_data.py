"""
Seed script — inserts 200 realistic log entries into LLM Observatory.
Run: python sdk/examples/seed_data.py
"""

import asyncio
import json
import random
import sys
import uuid
from datetime import datetime, timedelta

import httpx

API_URL = "http://localhost:8000"

COST_PER_1K_TOKENS = {
    "gpt-4o": {"prompt": 0.005, "completion": 0.015},
    "gpt-4o-mini": {"prompt": 0.000150, "completion": 0.000600},
    "claude-3-5-sonnet": {"prompt": 0.003, "completion": 0.015},
    "llama-3.3-70b": {"prompt": 0.00059, "completion": 0.00079},
}

MODEL_DISTRIBUTION = [
    ("gpt-4o", "openai", 0.40),
    ("gpt-4o-mini", "openai", 0.35),
    ("claude-3-5-sonnet", "anthropic", 0.15),
    ("llama-3.3-70b", "groq", 0.10),
]

LATENCY_RANGES = {
    "gpt-4o": (400, 1500),
    "gpt-4o-mini": (150, 600),
    "claude-3-5-sonnet": (300, 1200),
    "llama-3.3-70b": (100, 500),
}

APP_NAMES = ["chatbot", "summariser", "code-assistant"]

PROMPTS = {
    "chatbot": [
        "What are the best practices for microservices architecture?",
        "Explain the CAP theorem in simple terms.",
        "How do I implement rate limiting in my API?",
        "What's the difference between REST and GraphQL?",
        "Can you help me debug this authentication issue?",
        "How do I optimize database queries for large datasets?",
        "What are the pros and cons of serverless computing?",
        "Explain how JWT tokens work.",
    ],
    "summariser": [
        "Summarize this quarterly earnings report for Q3 2024.",
        "Please summarize the following research paper abstract.",
        "Condense these meeting notes into key action items.",
        "Summarize this technical documentation in plain English.",
        "Create a TL;DR for this 50-page product specification.",
        "Summarize the main points of this legal contract.",
        "Give me a brief overview of this news article.",
    ],
    "code-assistant": [
        "Write a Python function to parse JSON from an API response.",
        "Review this code for security vulnerabilities.",
        "Refactor this function to be more readable.",
        "Write unit tests for the following class.",
        "Explain what this regex pattern does: ^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$",
        "Convert this SQL query to use SQLAlchemy ORM.",
        "Write a Docker Compose file for a Python + Postgres app.",
        "Debug this async Python function — it's deadlocking.",
    ],
}

RESPONSES = {
    "chatbot": [
        "Great question! Microservices should be independently deployable, loosely coupled, and organized around business capabilities...",
        "The CAP theorem states that a distributed system can only guarantee two of three: Consistency, Availability, and Partition tolerance...",
        "Rate limiting can be implemented using token bucket or sliding window algorithms. Here's how...",
        "REST uses HTTP verbs and resources, while GraphQL uses a single endpoint with flexible queries...",
    ],
    "summariser": [
        "Summary: Q3 revenue grew 23% YoY to $4.2B, driven by cloud segment growth of 45%...",
        "Key findings: The paper presents a novel approach to transformer attention mechanisms, reducing complexity from O(n²) to O(n log n)...",
        "Action items: 1. Complete API integration by Friday. 2. Schedule design review. 3. Update documentation...",
    ],
    "code-assistant": [
        "Here's the Python function:\n```python\ndef parse_api_response(response):\n    return response.json()\n```",
        "I found 2 potential vulnerabilities: 1. SQL injection on line 45. 2. Unvalidated redirect on line 78...",
        "Here are the unit tests using pytest:\n```python\ndef test_calculate_cost():\n    assert calculate_cost('gpt-4o', 1000, 500) == 0.0125\n```",
    ],
}

ERROR_MESSAGES = [
    "Rate limit exceeded. Please retry after 60 seconds.",
    "Context length exceeded: maximum 128000 tokens, got 142000.",
    "Connection timeout after 30 seconds.",
    "Invalid API key provided.",
    "Model overloaded, please try again.",
]


def pick_weighted(items):
    models, providers, weights = zip(*[(m, p, w) for m, p, w in items])
    r = random.random()
    cumulative = 0
    for model, provider, weight in zip(models, providers, weights):
        cumulative += weight
        if r <= cumulative:
            return model, provider
    return models[-1], providers[-1]


def calculate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    rates = COST_PER_1K_TOKENS.get(model, {"prompt": 0.002, "completion": 0.002})
    return (prompt_tokens / 1000 * rates["prompt"]) + (completion_tokens / 1000 * rates["completion"])


def generate_log(days_ago_max: int = 30) -> dict:
    model, provider = pick_weighted(MODEL_DISTRIBUTION)
    app_name = random.choice(APP_NAMES)
    is_error = random.random() < 0.05  # 5% error rate

    lat_min, lat_max = LATENCY_RANGES.get(model, (200, 1000))
    latency_ms = random.randint(lat_min, lat_max)

    prompt_tokens = random.randint(50, 2000)
    completion_tokens = random.randint(20, 800) if not is_error else 0

    days_ago = random.uniform(0, days_ago_max)
    ts = (datetime.utcnow() - timedelta(days=days_ago)).isoformat()

    prompts_list = PROMPTS[app_name]
    responses_list = RESPONSES[app_name]

    entry = {
        "id": str(uuid.uuid4()),
        "timestamp": ts,
        "model": model,
        "provider": provider,
        "prompt": random.choice(prompts_list),
        "response": random.choice(responses_list) if not is_error else "",
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "cost_usd": calculate_cost(model, prompt_tokens, completion_tokens),
        "latency_ms": latency_ms,
        "status": "error" if is_error else "success",
        "error_message": random.choice(ERROR_MESSAGES) if is_error else None,
        "tags": random.sample(["production", "v2", "gpt-4o", "fast-path", "rag"], k=random.randint(0, 2)),
        "metadata": {"session_id": str(uuid.uuid4())[:8], "user_tier": random.choice(["free", "pro", "enterprise"])},
        "app_name": app_name,
    }
    return entry


async def seed(total: int = 200):
    logs = [generate_log() for _ in range(total)]

    batch_size = 50
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Check API is up
        try:
            resp = await client.get(f"{API_URL}/health")
            resp.raise_for_status()
        except Exception as e:
            print(f"ERROR: Cannot reach API at {API_URL} — {e}")
            print("Make sure the backend is running: cd backend && uvicorn app.main:app --reload")
            sys.exit(1)

        inserted = 0
        for i in range(0, total, batch_size):
            batch = logs[i : i + batch_size]
            resp = await client.post(f"{API_URL}/api/logs/batch", json=batch)
            resp.raise_for_status()
            inserted += resp.json()["count"]

    print(f"Seeded {inserted} log entries across 30 days")
    model_counts = {}
    for log in logs:
        model_counts[log["model"]] = model_counts.get(log["model"], 0) + 1
    for model, count in sorted(model_counts.items(), key=lambda x: -x[1]):
        print(f"  {model}: {count} logs ({count/total*100:.0f}%)")


if __name__ == "__main__":
    asyncio.run(seed())
