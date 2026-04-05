import asyncio

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.database import init_db
from app.main import app


@pytest.fixture(scope="session")
def event_loop_policy():
    return asyncio.DefaultEventLoopPolicy()


@pytest_asyncio.fixture
async def db_path(tmp_path):
    path = str(tmp_path / "test.db")
    return path


@pytest_asyncio.fixture
async def test_app(tmp_path):
    import app.config as config_module
    import app.database as db_module

    db_file = str(tmp_path / "test.db")
    original_path = db_module.DB_PATH
    original_config_path = config_module.settings.DB_PATH

    db_module.DB_PATH = db_file
    config_module.settings.DB_PATH = db_file

    await init_db()

    yield app

    db_module.DB_PATH = original_path
    config_module.settings.DB_PATH = original_config_path


@pytest_asyncio.fixture
async def client(test_app):
    async with AsyncClient(transport=ASGITransport(app=test_app), base_url="http://test") as ac:
        yield ac
