from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from bot.config import get_settings
from bot.db.engine import create_engine_and_sessionmaker, init_db
from bot.handlers import admin, advertiser, community, passive_events, start, tasks, wallet
from bot.middlewares.user_context import UserContextMiddleware
from bot.services.scheduler import create_scheduler

ALLOWED_UPDATES = [
    "message",
    "callback_query",
    "pre_checkout_query",
    "my_chat_member",
    "message_reaction",
    "poll_answer",
    "chat_boost",
]


async def _register_bot_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Start / Main Menu"),
        BotCommand(command="tasks", description="Browse Available Tasks"),
        BotCommand(command="promo", description="Redeem Gift / Promo Code"),
        BotCommand(command="top", description="Leaderboard & Your Tier"),
        BotCommand(command="admin", description="Admin Control Panel"),
    ]
    try:
        await bot.set_my_commands(commands)
    except Exception:
        pass


async def run_bot() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )
    logger = logging.getLogger("bot.main")

    engine, session_factory = create_engine_and_sessionmaker(settings.database_url)
    await init_db(engine)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Register global middleware for DB sessions, auto-registration, ban & force-sub checks
    dp.update.outer_middleware(UserContextMiddleware(session_factory, settings))

    # Register feature routers
    dp.include_router(start.router)
    dp.include_router(tasks.router)
    dp.include_router(advertiser.router)
    dp.include_router(wallet.router)
    dp.include_router(community.router)
    dp.include_router(admin.router)
    dp.include_router(passive_events.router)

    await _register_bot_commands(bot)

    # Start background scheduler (early-leave cron + admin health check)
    scheduler = create_scheduler(bot, session_factory)
    scheduler.start()

    logger.info("Bot starting polling with allowed_updates=%s", ALLOWED_UPDATES)
    try:
        await dp.start_polling(bot, allowed_updates=ALLOWED_UPDATES)
    finally:
        scheduler.shutdown(wait=False)
        await bot.session.close()
        await engine.dispose()


def main() -> None:
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
