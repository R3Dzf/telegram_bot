from __future__ import annotations

from pathlib import Path
from typing import AsyncIterator
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from sqlalchemy import event
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from bot.db.models import Base


def normalize_database_url(database_url: str) -> tuple[str, dict]:
    """
    Normalize standard PostgreSQL URLs from Neon/Supabase/Render (postgres:// or postgresql://)
    into asyncpg-compatible URLs and convert sslmode query params into asyncpg connect_args.
    """
    url = database_url.strip()
    connect_args: dict = {}

    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]

    if url.startswith("postgresql+asyncpg://"):
        parsed = urlsplit(url)
        query_items = parse_qsl(parsed.query, keep_blank_values=True)
        filtered_items = []
        for k, v in query_items:
            kl = k.lower()
            if kl == "sslmode":
                if v.lower() in {"require", "verify-ca", "verify-full"}:
                    connect_args["ssl"] = "require"
            elif kl == "channel_binding":
                # asyncpg does not accept channel_binding as a URL query param
                continue
            else:
                filtered_items.append((k, v))
        new_query = urlencode(filtered_items)
        url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, parsed.fragment))

    return url, connect_args


def _ensure_sqlite_dir(database_url: str) -> None:
    if database_url.startswith("sqlite") and ":memory:" not in database_url:
        parts = database_url.split("///", 1)
        if len(parts) == 2 and parts[1]:
            db_path = Path(parts[1])
            db_path.parent.mkdir(parents=True, exist_ok=True)


def create_engine_and_sessionmaker(
    database_url: str,
) -> tuple[AsyncEngine, async_sessionmaker[AsyncSession]]:
    """Create async SQLAlchemy engine supporting SQLite and PostgreSQL (Neon/Supabase/Render)."""
    normalized_url, connect_args = normalize_database_url(database_url)
    _ensure_sqlite_dir(normalized_url)

    engine_kwargs: dict = {"echo": False, "future": True}
    if connect_args:
        engine_kwargs["connect_args"] = connect_args
    if not normalized_url.startswith("sqlite"):
        engine_kwargs.update(
            {
                "pool_pre_ping": True,
                "pool_size": 5,
                "max_overflow": 10,
            }
        )

    engine = create_async_engine(normalized_url, **engine_kwargs)

    if normalized_url.startswith("sqlite"):
        @event.listens_for(engine.sync_engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA foreign_keys=ON;")
            cursor.execute("PRAGMA busy_timeout=5000;")
            cursor.close()

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    return engine, session_factory


async def init_db(engine: AsyncEngine) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session(
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    async with session_factory() as session:
        yield session
