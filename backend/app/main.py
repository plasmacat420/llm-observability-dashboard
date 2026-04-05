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
    yield
    logger.info("Shutting down")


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
