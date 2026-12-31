from __future__ import annotations

import logging

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.db.models import Campaign, CampaignStatus, TaskType, utcnow
from bot.db.repository import Repository
from bot.i18n import escape_html, t
from bot.services.settings_service import SettingsService
from bot.services.verification import is_bot_admin_in_chat, is_user_member_of_chat

logger = logging.getLogger(__name__)


async def run_early_leave_check(
    bot: Bot,
    session_factory: async_sessionmaker[AsyncSession],
) -> int:
    """
    Cron job: verify that users who completed join/boost tasks have not left early.
    Deducts points, increments warnings, and temp-bans repeat offenders.
    Returns number of penalties applied.
    """
    penalties = 0
    async with session_factory() as session:
        repo = Repository(session)
        settings_svc = SettingsService(session)
        max_warnings = await settings_svc.get_int("max_warnings_before_ban", default=3)
        temp_ban_hours = await settings_svc.get_int("temp_ban_hours", default=48)

        due_items = await repo.get_completions_due_for_leave_check(batch_limit=100)
        for completion, campaign in due_items:
            # Ensure bot is still admin before penalizing anyone
            if not await is_bot_admin_in_chat(bot, campaign.target_chat_id):
                await repo.mark_chat_admin_removed(campaign.target_chat_id)
                continue

            still_valid = True
            if campaign.task_type in {TaskType.CHANNEL_JOIN.value, TaskType.GROUP_JOIN.value}:
                still_valid = await is_user_member_of_chat(bot, campaign.target_chat_id, completion.user_id)
            elif campaign.task_type == TaskType.BOOST.value:
                try:
                    boosts = await bot.get_user_chat_boosts(
                        chat_id=campaign.target_chat_id,
                        user_id=completion.user_id,
                    )
                    still_valid = bool(boosts and getattr(boosts, "boosts", None))
                except Exception:
                    still_valid = True

            if still_valid:
                completion.last_checked_at = utcnow()
                continue

            user, was_banned = await repo.apply_early_leave_penalty(
                completion=completion,
                campaign=campaign,
                max_warnings_before_ban=max_warnings,
                temp_ban_hours=temp_ban_hours,
            )
            penalties += 1

            # Notify user in their preferred language
            try:
                msg = t(
                    user.language,
                    "early_leave_penalty_notify",
                    title=escape_html(campaign.target_title),
                    points=completion.reward_points,
                    warnings=user.warnings_count,
                    max_warnings=max_warnings,
                )
                if was_banned:
                    msg += "\n\n" + t(user.language, "early_leave_banned_notify", hours=temp_ban_hours)
                await bot.send_message(chat_id=user.id, text=msg, parse_mode="HTML")
            except Exception as exc:
                logger.debug("Could not notify user %s about early leave: %s", user.id, exc)

        await session.commit()
    return penalties


async def run_active_campaigns_admin_health_check(
    bot: Bot,
    session_factory: async_sessionmaker[AsyncSession],
) -> int:
    """Cron job: ensure bot is still admin in all active campaign chats; pause if removed."""
    paused_count = 0
    async with session_factory() as session:
        repo = Repository(session)
        stmt = select(Campaign.target_chat_id).where(Campaign.status == CampaignStatus.ACTIVE.value).distinct()
        chat_ids = list((await session.execute(stmt)).scalars().all())

        for chat_id in chat_ids:
            if not await is_bot_admin_in_chat(bot, chat_id):
                affected = await repo.mark_chat_admin_removed(chat_id)
                paused_count += len(affected)
                if affected:
                    owner = await repo.get_user(affected[0].owner_id)
                    if owner:
                        try:
                            await bot.send_message(
                                chat_id=owner.id,
                                text=t(
                                    owner.language,
                                    "chat_admin_removed_notify",
                                    title=escape_html(affected[0].target_title),
                                    count=len(affected),
                                ),
                                parse_mode="HTML",
                            )
                        except Exception:
                            pass
        await session.commit()
    return paused_count


def create_scheduler(
    bot: Bot,
    session_factory: async_sessionmaker[AsyncSession],
) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        run_early_leave_check,
        trigger="interval",
        minutes=30,
        args=[bot, session_factory],
        id="early_leave_check",
        replace_existing=True,
    )
    scheduler.add_job(
        run_active_campaigns_admin_health_check,
        trigger="interval",
        minutes=15,
        args=[bot, session_factory],
        id="admin_health_check",
        replace_existing=True,
    )
    return scheduler
