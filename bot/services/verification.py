from __future__ import annotations

import logging
from typing import Tuple

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from bot.db.models import Campaign, TaskType
from bot.db.repository import Repository

logger = logging.getLogger(__name__)

MEMBER_ACTIVE_STATUSES = {"member", "administrator", "creator"}
ADMIN_STATUSES = {"administrator", "creator"}


async def is_bot_admin_in_chat(bot: Bot, chat_id: int) -> bool:
    """Verify that the bot is still an administrator in the target chat."""
    try:
        me = await bot.get_me()
        member = await bot.get_chat_member(chat_id=chat_id, user_id=me.id)
        return member.status in ADMIN_STATUSES
    except (TelegramBadRequest, TelegramForbiddenError):
        return False
    except Exception as exc:
        logger.warning("Unexpected error checking bot admin status in %s: %s", chat_id, exc)
        return False


async def is_user_member_of_chat(bot: Bot, chat_id: int | str, user_id: int) -> bool:
    """Check if a user is currently a member of a channel or group."""
    try:
        member = await bot.get_chat_member(chat_id=chat_id, user_id=user_id)
        if member.status in MEMBER_ACTIVE_STATUSES:
            return True
        if member.status == "restricted" and getattr(member, "is_member", False):
            return True
        return False
    except (TelegramBadRequest, TelegramForbiddenError):
        return False
    except Exception as exc:
        logger.warning("Unexpected error checking membership for user %s in %s: %s", user_id, chat_id, exc)
        return False


async def verify_task_completion(
    bot: Bot,
    repo: Repository,
    campaign: Campaign,
    user_id: int,
) -> Tuple[bool, str]:
    """
    Instant automated verification for all 6 task types.
    Returns (is_verified, status_code):
      - (True, "ok")
      - (False, "bot_not_admin")
      - (False, "not_completed")
    """
    # Always verify the bot still has admin rights in the target chat
    if not await is_bot_admin_in_chat(bot, campaign.target_chat_id):
        await repo.mark_chat_admin_removed(campaign.target_chat_id)
        return False, "bot_not_admin"

    task_type = campaign.task_type

    if task_type in {TaskType.CHANNEL_JOIN.value, TaskType.GROUP_JOIN.value}:
        joined = await is_user_member_of_chat(bot, campaign.target_chat_id, user_id)
        return (True, "ok") if joined else (False, "not_completed")

    if task_type == TaskType.REACTION.value:
        reacted = await repo.has_action_signal(
            user_id=user_id,
            action_type=TaskType.REACTION.value,
            chat_id=campaign.target_chat_id,
            message_id=campaign.target_message_id,
        )
        return (True, "ok") if reacted else (False, "not_completed")

    if task_type == TaskType.POLL_VOTE.value:
        voted = await repo.has_action_signal(
            user_id=user_id,
            action_type=TaskType.POLL_VOTE.value,
            poll_id=campaign.target_poll_id,
        )
        return (True, "ok") if voted else (False, "not_completed")

    if task_type == TaskType.COMMENT.value:
        commented = await repo.has_action_signal(
            user_id=user_id,
            action_type=TaskType.COMMENT.value,
            chat_id=campaign.target_chat_id,
        )
        return (True, "ok") if commented else (False, "not_completed")

    if task_type == TaskType.BOOST.value:
        # 1) Check direct Bot API get_user_chat_boosts (Bot API 7.2+)
        try:
            boosts = await bot.get_user_chat_boosts(chat_id=campaign.target_chat_id, user_id=user_id)
            if boosts and getattr(boosts, "boosts", None):
                return True, "ok"
        except Exception as exc:
            logger.debug("get_user_chat_boosts fallback to signal: %s", exc)

        # 2) Fallback to passive chat_boost signal
        boosted = await repo.has_action_signal(
            user_id=user_id,
            action_type=TaskType.BOOST.value,
            chat_id=campaign.target_chat_id,
        )
        return (True, "ok") if boosted else (False, "not_completed")

    return False, "not_completed"
