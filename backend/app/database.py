import aiosqlite
from loguru import logger

from .config import settings

DB_PATH = settings.DB_PATH

CREATE_LOGS_TABLE = """
CREATE TABLE IF NOT EXISTS llm_logs (
    id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    model TEXT NOT NULL,
    provider TEXT NOT NULL DEFAULT 'openai',
    prompt TEXT NOT NULL,
    response TEXT NOT NULL DEFAULT '',
    prompt_tokens INTEGER NOT NULL DEFAULT 0,
    completion_tokens INTEGER NOT NULL DEFAULT 0,
    total_tokens INTEGER NOT NULL DEFAULT 0,
    cost_usd REAL NOT NULL DEFAULT 0.0,
    latency_ms INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'success',
    error_message TEXT,
    tags TEXT NOT NULL DEFAULT '[]',
    metadata TEXT NOT NULL DEFAULT '{}',
    app_name TEXT NOT NULL DEFAULT 'default'
)
"""

CREATE_ALERTS_TABLE = """
CREATE TABLE IF NOT EXISTS alert_rules (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    metric TEXT NOT NULL,
    operator TEXT NOT NULL,
    threshold REAL NOT NULL,
    window_minutes INTEGER NOT NULL DEFAULT 60,
    enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL
)
"""

CREATE_INDEX_TIMESTAMP = "CREATE INDEX IF NOT EXISTS idx_logs_timestamp ON llm_logs(timestamp)"
CREATE_INDEX_MODEL = "CREATE INDEX IF NOT EXISTS idx_logs_model ON llm_logs(model)"
CREATE_INDEX_STATUS = "CREATE INDEX IF NOT EXISTS idx_logs_status ON llm_logs(status)"
CREATE_INDEX_APP = "CREATE INDEX IF NOT EXISTS idx_logs_app ON llm_logs(app_name)"


async def get_db() -> aiosqlite.Connection:
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    return db


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_LOGS_TABLE)
        await db.execute(CREATE_ALERTS_TABLE)
        await db.execute(CREATE_INDEX_TIMESTAMP)
        await db.execute(CREATE_INDEX_MODEL)
        await db.execute(CREATE_INDEX_STATUS)
        await db.execute(CREATE_INDEX_APP)
        await db.commit()
    logger.info(f"Database initialized at {DB_PATH}")
