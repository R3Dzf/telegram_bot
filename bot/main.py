from __future__ import annotations

import asyncio
import logging
import os
import threading

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand, BotCommandScopeChat, BotCommandScopeDefault
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web

from bot.config import get_settings
from bot.db.engine import create_engine_and_sessionmaker, init_db
from bot.handlers import admin, advertiser, community, passive_events, start, tasks, wallet
from bot.middlewares.user_context import UserContextMiddleware
from bot.services.scheduler import (
    create_scheduler,
    run_active_campaigns_admin_health_check,
    run_early_leave_check,
)

ALLOWED_UPDATES = [
    "message",
    "callback_query",
    "pre_checkout_query",
    "my_chat_member",
    "message_reaction",
    "poll_answer",
    "chat_boost",
]


async def _register_bot_commands(bot: Bot, admin_ids: list[int]) -> None:
    """Register localized slash commands for users (hiding /admin) and full commands for admins only."""
    user_commands_en = [
        BotCommand(command="start", description="Start / Main Menu"),
        BotCommand(command="tasks", description="Browse Available Tasks"),
        BotCommand(command="promo", description="Redeem Gift / Promo Code"),
        BotCommand(command="top", description="Leaderboard & Your Tier"),
    ]
    user_commands_ar = [
        BotCommand(command="start", description="القائمة الرئيسية"),
        BotCommand(command="tasks", description="تصفح المهام المتاحة"),
        BotCommand(command="promo", description="تفعيل كود هدية"),
        BotCommand(command="top", description="لوحة المتصدرين ومستواك"),
    ]
    user_commands_fr = [
        BotCommand(command="start", description="Menu principal"),
        BotCommand(command="tasks", description="Tâches disponibles"),
        BotCommand(command="promo", description="Activer un code promo"),
        BotCommand(command="top", description="Classement & niveau"),
    ]
    admin_commands = user_commands_ar + [
        BotCommand(command="admin", description="🛡️ لوحة تحكم الأدمن"),
    ]

    try:
        default_scope = BotCommandScopeDefault()
        await bot.set_my_commands(user_commands_en, scope=default_scope)
        await bot.set_my_commands(user_commands_ar, scope=default_scope, language_code="ar")
        await bot.set_my_commands(user_commands_en, scope=default_scope, language_code="en")
        await bot.set_my_commands(user_commands_fr, scope=default_scope, language_code="fr")

        for admin_id in admin_ids:
            try:
                await bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=admin_id))
            except Exception:
                pass
    except Exception:
        pass


def _resolve_webhook_base_url(configured_url: str) -> str:
    """Use WEBHOOK_URL if set, otherwise auto-detect Render or Hugging Face Spaces host."""
    if os.getenv("FORCE_POLLING", "").strip().lower() in {"1", "true", "yes"}:
        return ""
    raw = (configured_url or os.getenv("RENDER_EXTERNAL_URL") or "").strip()
    if not raw:
        hf_host = (os.getenv("SPACE_HOST") or "").strip()
        if hf_host:
            raw = f"https://{hf_host}"
    return raw.rstrip("/")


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

    await _register_bot_commands(bot, settings.admin_ids)

    # Start background scheduler (early-leave cron + admin health check)
    scheduler = create_scheduler(bot, session_factory)
    scheduler.start()

    webhook_base = _resolve_webhook_base_url(settings.webhook_url)
    if webhook_base:
        # ─── Cloud Webhook Mode (Hugging Face Spaces / Render / Cloud Run) ───
        webhook_path = "/webhook"
        full_webhook_url = f"{webhook_base}{webhook_path}"
        default_port = "7860" if os.getenv("SPACE_HOST") else str(settings.port)
        port = int(os.getenv("PORT", default_port))

        await bot.set_webhook(
            url=full_webhook_url,
            secret_token=settings.webhook_secret,
            allowed_updates=ALLOWED_UPDATES,
            drop_pending_updates=False,
        )
        logger.info("Webhook set to %s; starting aiohttp server on 0.0.0.0:%s", full_webhook_url, port)

        app = web.Application()

        async def handle_health(_request: web.Request) -> web.Response:
            return web.json_response({"status": "ok", "mode": "webhook"})

        async def handle_cron(request: web.Request) -> web.Response:
            if request.query.get("secret") != settings.webhook_secret:
                return web.json_response({"error": "unauthorized"}, status=403)
            penalties = await run_early_leave_check(bot, session_factory)
            paused = await run_active_campaigns_admin_health_check(bot, session_factory)
            return web.json_response({"ok": True, "penalties": penalties, "paused_campaigns": paused})

        app.router.add_get("/", handle_health)
        app.router.add_get("/health", handle_health)
        app.router.add_get("/cron/check", handle_cron)

        SimpleRequestHandler(
            dispatcher=dp,
            bot=bot,
            secret_token=settings.webhook_secret,
        ).register(app, path=webhook_path)
        setup_application(app, dp, bot=bot)

        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, host="0.0.0.0", port=port)
        await site.start()

        try:
            await asyncio.Event().wait()
        finally:
            await runner.cleanup()
            scheduler.shutdown(wait=False)
            await bot.session.close()
            await engine.dispose()
    else:
        # ─── Local / VPS / Gradio Long Polling Mode ───
        await bot.delete_webhook(drop_pending_updates=False)
        is_main_thread = threading.current_thread() is threading.main_thread()
        logger.info("Bot starting polling (main_thread=%s) with allowed_updates=%s", is_main_thread, ALLOWED_UPDATES)
        try:
            await dp.start_polling(
                bot,
                allowed_updates=ALLOWED_UPDATES,
                handle_signals=is_main_thread,
            )
        finally:
            scheduler.shutdown(wait=False)
            await bot.session.close()
            await engine.dispose()


def main() -> None:
    asyncio.run(run_bot())


if __name__ == "__main__":
    main()
