# LLM Observatory

> Open-source observability for LLM applications. Log every call, track costs, monitor latency, catch errors — all in one dashboard.

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61dafb.svg)](https://reactjs.org/)
[![SQLite](https://img.shields.io/badge/SQLite-aiosqlite-003B57.svg)](https://sqlite.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/plasmacat420/llm-observability-dashboard/actions/workflows/ci.yml/badge.svg)](https://github.com/plasmacat420/llm-observability-dashboard/actions/workflows/ci.yml)
[![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-8a2be2)](https://plasmacat420.github.io/llm-observability-dashboard/)
[![Docker](https://img.shields.io/badge/Docker-GHCR-2496ED.svg)](https://github.com/plasmacat420/llm-observability-dashboard/pkgs/container/llm-observability-dashboard)

---

## The Problem

You're burning money on LLM tokens and have no idea where — which model, which feature, which prompt. Latency spikes at 2am and you find out from users complaining. Error rates climb and you only know after someone files a ticket. Flying blind is expensive.

## The Solution

LLM Observatory gives you full visibility into every LLM call your application makes. One SDK decorator logs everything automatically — model, tokens, cost, latency, errors. The dashboard shows the rest: real-time cost trends, latency percentiles, model usage breakdown, and configurable alert rules.

Think: Datadog meets OpenAI usage dashboard — but open source, self-hostable, and free.

---

## Screenshots

<!-- screenshot: dashboard overview -->
<!-- screenshot: traces explorer -->
<!-- screenshot: analytics charts -->

---

## Features

### Logging
- **One-line SDK integration** — wrap any async function with `@obs.trace()`
- **Batch ingestion** — up to 100 logs per request
- **Automatic cost calculation** — 6 major models with current pricing, auto-fallback for unknowns
- **Tag and metadata support** — attach arbitrary context to every call
- **Multi-app support** — separate tracking per `app_name`

### Analytics
- **Cost trends** — daily cost line chart across 30 days
- **Latency percentiles** — P50 / P95 / P99 per model as grouped bar chart
- **Model usage distribution** — pie chart with call counts and cost breakdown
- **Error rate tracking** — error % per day as area chart
- **Token burn analysis** — prompt vs completion token stacks per day

### Traces
- **Full prompt/response explorer** — every call, searchable and filterable
- **Filter by** model, provider, status, app name, date range, and free-text search
- **Side panel trace detail** — cost breakdown, tags, metadata, copy buttons
- **Pagination** — handles millions of logs gracefully

### Alerts
- **Rule-based alerting** on: cost per hour, error rate %, P95 latency, total tokens
- **Configurable time windows** — 15min / 30min / 1h / 2h / 24h
- **Live evaluation** — check current metric values against thresholds on demand
- **Enable/disable rules** without deleting them

---

## Quick Start

### Option 1: Docker Compose (Recommended)

```bash
git clone https://github.com/plasmacat420/llm-observability-dashboard
cd llm-observability-dashboard
docker compose up -d
```

Seed 200 demo logs:
```bash
cd sdk && pip install httpx && python examples/seed_data.py
```

Open [http://localhost:5173](http://localhost:5173)

---

### Option 2: Manual Setup

**Backend:**
```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
# API running at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
# Dashboard at http://localhost:5173
```

**Seed data:**
```bash
cd sdk
python examples/seed_data.py
```

---

### Option 3: One-Click Deploy on Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/plasmacat420/llm-observability-dashboard)

Uses `render.yaml` — deploys the API with persistent SQLite storage automatically.

---

## SDK Usage

Install:
```bash
pip install httpx  # SDK only requires httpx
# Copy sdk/llm_obs/ into your project, or install locally:
pip install -e ./sdk
```

### Basic Usage

```python
from llm_obs import ObservabilityClient

obs = ObservabilityClient(
    api_url="https://your-instance.onrender.com",
    app_name="my-chatbot"
)

@obs.trace(tags=["production", "gpt-4o"])
async def generate_response(prompt: str):
    return await openai.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )
```

That's it. Every call is now logged, costed, and visible in your dashboard.

### Manual Logging

```python
await obs.log({
    "model": "gpt-4o",
    "provider": "openai",
    "prompt": "Summarize this document",
    "response": "This document covers...",
    "prompt_tokens": 1200,
    "completion_tokens": 300,
    "latency_ms": 842,
    "status": "success",
    "tags": ["summariser", "v2"],
    "metadata": {"user_id": "u_123", "tier": "pro"},
    "app_name": "document-assistant"
})
```

---

## Supported Models & Pricing

| Model | Provider | Prompt $/1k | Completion $/1k |
|-------|----------|-------------|-----------------|
| gpt-4o | OpenAI | $0.005 | $0.015 |
| gpt-4o-mini | OpenAI | $0.00015 | $0.0006 |
| gpt-3.5-turbo | OpenAI | $0.0005 | $0.0015 |
| claude-3-5-sonnet | Anthropic | $0.003 | $0.015 |
| claude-3-haiku | Anthropic | $0.00025 | $0.00125 |
| llama-3.3-70b | Groq | $0.00059 | $0.00079 |
| *other* | — | $0.002 | $0.002 |

> Pricing is approximate and updated periodically. Always verify against [OpenAI](https://openai.com/pricing), [Anthropic](https://www.anthropic.com/pricing), and [Groq](https://console.groq.com/settings/billing) pricing pages.

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/logs` | Log a single LLM call |
| `POST` | `/api/logs/batch` | Batch log up to 100 calls |
| `GET` | `/api/logs` | List logs with filters + pagination |
| `GET` | `/api/logs/{id}` | Get single log detail |
| `DELETE` | `/api/logs/purge` | Delete logs older than retention period |
| `GET` | `/api/analytics/summary` | Key metrics summary |
| `GET` | `/api/analytics/cost` | Daily cost breakdown |
| `GET` | `/api/analytics/latency` | P50/P95/P99 per model |
| `GET` | `/api/analytics/models` | Model usage distribution |
| `GET` | `/api/analytics/errors` | Error rate by day |
| `GET` | `/api/analytics/tokens` | Token usage by day |
| `GET` | `/api/alerts` | List alert rules |
| `POST` | `/api/alerts` | Create alert rule |
| `PUT` | `/api/alerts/{id}` | Update alert rule |
| `DELETE` | `/api/alerts/{id}` | Delete alert rule |
| `GET` | `/api/alerts/evaluate` | Evaluate all enabled alerts |
| `GET` | `/health` | Health check |

Full interactive docs at `/docs` (Swagger UI).

---

## Cost Calculation

Costs are auto-calculated from token counts using the built-in pricing table when `cost_usd` is not provided:

```
cost = (prompt_tokens / 1000 × prompt_rate) + (completion_tokens / 1000 × completion_rate)
```

For unknown models, a default rate of `$0.002/1k` tokens is applied for both prompt and completion. Override by passing `cost_usd` explicitly.

---

## Self-Hosting

### SQLite (default — perfect for <10M logs)

Works out of the box. Data stored at `DB_PATH` (default: `./llm_obs.db`). For Docker, mount a volume to persist data across restarts.

### Configuration

```env
DB_PATH=./data/llm_obs.db
CORS_ORIGINS=["http://localhost:5173", "https://yourdomain.com"]
LOG_RETENTION_DAYS=30
ALERT_CHECK_INTERVAL_SECONDS=60
```

### Postgres Upgrade Path

For scale beyond ~10M logs, swap aiosqlite for asyncpg by updating `database.py`. The SQL is ANSI-compatible — no dialect changes needed for the core queries.

---

## Architecture

```
┌─────────────────┐     HTTP     ┌──────────────────┐
│   Your App      │ ──────────▶  │  FastAPI Backend  │
│  (SDK wrapped)  │              │  (Python 3.11)    │
└─────────────────┘              │  aiosqlite/SQLite │
                                 └────────┬─────────┘
┌─────────────────┐                       │
│ React Dashboard │ ◀──── REST API ───────┘
│ Vite + Tailwind │
│ Recharts        │
└─────────────────┘
```

---

## Development

```bash
# Run all tests
cd backend && pytest -v --cov=app

# Lint
cd backend && ruff check . && ruff format .

# Frontend type check / lint
cd frontend && npm run lint
```

---

## Roadmap

- [ ] PostgreSQL support for high-volume deployments
- [ ] Slack / email alert notifications
- [ ] OpenTelemetry integration (OTLP ingest)
- [ ] Multi-user with API key authentication
- [ ] LLM provider webhook ingestion
- [ ] Prompt template tracking and diffing
- [ ] Cost budget forecasting

---

## License

MIT — use it, fork it, build on it. Contributions welcome.

---

<p align="center">Built with FastAPI, React, and SQLite. No vendor lock-in.</p>
