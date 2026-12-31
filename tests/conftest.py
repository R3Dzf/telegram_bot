from __future__ import annotations

import pytest_asyncio

from bot.db.engine import create_engine_and_sessionmaker, init_db
from bot.db.repository import Repository
from bot.services.settings_service import SettingsService


@pytest_asyncio.fixture
async def db_session():
    engine, session_factory = create_engine_and_sessionmaker("sqlite+aiosqlite:///:memory:")
    await init_db(engine)
    async with session_factory() as session:
        yield session
    await engine.dispose()


@pytest_asyncio.fixture
async def repo(db_session):
    return Repository(db_session)


@pytest_asyncio.fixture
async def settings_svc(db_session):
    return SettingsService(db_session)
