from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .config import settings
from .database import init_db
from .routers import alerts, analytics, logs


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting LLM Observatory API")
    await init_db()
    await _auto_seed()
    yield
    logger.info("Shutting down")


async def _auto_seed():
    """Seed 200 demo logs on cold start if the database is empty."""
    import json
    import random
    import uuid
    from datetime import datetime, timedelta

    import aiosqlite

    from .config import settings

    async with aiosqlite.connect(settings.DB_PATH) as db:
        cur = await db.execute("SELECT COUNT(*) FROM llm_logs")
        row = await cur.fetchone()
        if row and row[0] > 0:
            return  # Already has data

    logger.info("Empty database detected — seeding 200 demo logs")

    COST_RATES = {
        "gpt-4o": {"prompt": 0.005, "completion": 0.015},
        "gpt-4o-mini": {"prompt": 0.000150, "completion": 0.000600},
        "claude-3-5-sonnet": {"prompt": 0.003, "completion": 0.015},
        "llama-3.3-70b": {"prompt": 0.00059, "completion": 0.00079},
    }
    MODELS = [
        ("gpt-4o", "openai", 0.40),
        ("gpt-4o-mini", "openai", 0.35),
        ("claude-3-5-sonnet", "anthropic", 0.15),
        ("llama-3.3-70b", "groq", 0.10),
    ]
    LATENCY = {
        "gpt-4o": (400, 1500),
        "gpt-4o-mini": (150, 600),
        "claude-3-5-sonnet": (300, 1200),
        "llama-3.3-70b": (100, 500),
    }
    APPS = ["chatbot", "summariser", "code-assistant"]
    PROMPTS = [
        "Explain the CAP theorem.",
        "Write a Python function to parse JSON.",
        "Summarize this quarterly report.",
        "What are microservices best practices?",
        "Review this code for vulnerabilities.",
        "How do I implement rate limiting?",
        "Refactor this function to be more readable.",
        "Write unit tests for this class.",
        "What is the difference between REST and GraphQL?",
        "Summarize the key points of this document.",
        "How do LLM embeddings work?",
        "Debug this async Python function.",
    ]
    RESPONSES = [
        "Great question! Here's a detailed explanation...",
        "Here's the implementation:\n```python\ndef solution():\n    pass\n```",
        "Summary: The key findings are...",
        "Best practices include: 1. Keep services small. 2. Use async communication.",
        "I found 2 potential issues in the code...",
        "You can implement this using a token bucket algorithm.",
    ]
    ERRORS = [
        "Rate limit exceeded. Retry after 60s.",
        "Context length exceeded.",
        "Connection timeout.",
        "Model overloaded.",
    ]

    def pick_model():
        r = random.random()
        c = 0
        for m, p, w in MODELS:
            c += w
            if r <= c:
                return m, p
        return MODELS[-1][:2]

    def cost(model, pt, ct):
        r = COST_RATES.get(model, {"prompt": 0.002, "completion": 0.002})
        return (pt / 1000 * r["prompt"]) + (ct / 1000 * r["completion"])

    logs = []
    for _ in range(200):
        model, provider = pick_model()
        is_err = random.random() < 0.05
        lat_min, lat_max = LATENCY[model]
        pt = random.randint(50, 2000)
        ct = random.randint(20, 800) if not is_err else 0
        ts = (datetime.utcnow() - timedelta(days=random.uniform(0, 29))).isoformat()
        logs.append(
            (
                str(uuid.uuid4()),
                ts,
                model,
                provider,
                random.choice(PROMPTS),
                random.choice(RESPONSES) if not is_err else "",
                pt,
                ct,
                pt + ct,
                cost(model, pt, ct),
                random.randint(lat_min, lat_max),
                "error" if is_err else "success",
                random.choice(ERRORS) if is_err else None,
                json.dumps(
                    random.sample(["production", "v2", "rag", "fast-path"], k=random.randint(0, 2))
                ),
                json.dumps({"tier": random.choice(["free", "pro", "enterprise"])}),
                random.choice(APPS),
            )
        )

    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.executemany(
            """INSERT INTO llm_logs
               (id,timestamp,model,provider,prompt,response,prompt_tokens,completion_tokens,
                total_tokens,cost_usd,latency_ms,status,error_message,tags,metadata,app_name)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            logs,
        )
        await db.commit()

    logger.info("Seeded 200 demo log entries")


app = FastAPI(
    title="LLM Observatory API",
    description="Open-source observability for LLM applications",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(logs.router)
app.include_router(analytics.router)
app.include_router(alerts.router)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}


@app.get("/")
async def root():
    return {"message": "LLM Observatory API", "docs": "/docs"}
