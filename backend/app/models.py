from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class LogEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    model: str
    provider: str = "openai"
    prompt: str
    response: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost_usd: float = 0.0
    latency_ms: int = 0
    status: str = "success"
    error_message: str | None = None
    tags: list[str] = []
    metadata: dict = {}
    app_name: str = "default"


class LogFilter(BaseModel):
    model: str | None = None
    provider: str | None = None
    status: str | None = None
    app_name: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    search: str | None = None
    page: int = 1
    page_size: int = 50


class SummaryMetrics(BaseModel):
    total_calls: int
    total_cost_usd: float
    avg_latency_ms: float
    error_rate_pct: float
    total_tokens: int
    calls_today: int
    cost_today: float
    cost_change_pct: float
    calls_change_pct: float


class AlertRule(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str
    metric: str
    operator: str
    threshold: float
    window_minutes: int = 60
    enabled: bool = True
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
