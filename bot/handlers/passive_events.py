from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.types import (
    ChatBoostUpdated,
    ChatMemberUpdated,
    Message,
    MessageReactionUpdated,
    PollAnswer,
)

from bot.db.models import TaskType
from bot.db.repository import Repository
from bot.i18n import escape_html, t

logger = logging.getLogger(__name__)
router = Router(name="passive_events")

ADMIN_STATUSES = {"administrator", "creator"}


@router.my_chat_member()
async def on_my_chat_member(
    event: ChatMemberUpdated,
    bot: Bot,
    repo: Repository,
) -> None:
    """
    Auto-link channel/group when advertiser adds bot as admin (no ID copying needed!),
    and auto-pause active campaigns if bot is removed from admins.
    """
    chat = event.chat
    actor = event.from_user
    if chat.type not in {"channel", "group", "supergroup"} or actor is None:
        return

    new_status = event.new_chat_member.status
    old_status = event.old_chat_member.status

    if new_status in ADMIN_STATUSES:
        # Ensure actor exists in DB
        full_name = " ".join(p for p in [actor.first_name, actor.last_name] if p) or str(actor.id)
        owner, _ = await repo.get_or_create_user(
            user_id=actor.id,
            username=actor.username,
            full_name=full_name,
        )

        invite_link = f"https://t.me/{chat.username}" if chat.username else None
        if not invite_link:
            try:
                invite_link = await bot.export_chat_invite_link(chat.id)
            except Exception as exc:
                logger.debug("Could not export invite link for %s: %s", chat.id, exc)

        title = chat.title or chat.username or str(chat.id)
        await repo.upsert_managed_chat(
            chat_id=chat.id,
            owner_id=owner.id,
            title=title,
            chat_type=chat.type,
            username=chat.username,
            invite_link=invite_link,
            bot_is_admin=True,
        )

        # Notify the advertiser privately in their chosen language
        try:
            await bot.send_message(
                chat_id=owner.id,
                text=t(
                    owner.language,
                    "chat_linked_notify",
                    title=escape_html(title),
                    url=invite_link or "-",
                ),
                parse_mode="HTML",
                disable_web_page_preview=True,
            )
        except Exception as exc:
            logger.debug("Could not notify owner %s about linked chat: %s", owner.id, exc)

    elif old_status in ADMIN_STATUSES and new_status not in ADMIN_STATUSES:
        affected = await repo.mark_chat_admin_removed(chat.id)
        if affected:
            owner = await repo.get_user(affected[0].owner_id)
            if owner:
                try:
                    await bot.send_message(
                        chat_id=owner.id,
                        text=t(
                            owner.language,
                            "chat_admin_removed_notify",
                            title=escape_html(chat.title or str(chat.id)),
                            count=len(affected),
                        ),
                        parse_mode="HTML",
                    )
                except Exception:
                    pass


@router.message_reaction()
async def on_message_reaction(event: MessageReactionUpdated, repo: Repository) -> None:
    """Record user reaction signal for instant reaction task verification."""
    if event.user is None or event.user.is_bot:
        return
    if event.new_reaction:
        await repo.record_action_signal(
            user_id=event.user.id,
            action_type=TaskType.REACTION.value,
            chat_id=event.chat.id,
            message_id=event.message_id,
        )


@router.poll_answer()
async def on_poll_answer(event: PollAnswer, repo: Repository) -> None:
    """Record non-anonymous poll vote signal for instant poll verification."""
    if event.user is None or event.user.is_bot:
        return
    if event.option_ids:
        await repo.record_action_signal(
            user_id=event.user.id,
            action_type=TaskType.POLL_VOTE.value,
            poll_id=event.poll_id,
        )


@router.chat_boost()
async def on_chat_boost(event: ChatBoostUpdated, repo: Repository) -> None:
    """Record Telegram Premium chat boost signal for instant boost verification."""
    source = getattr(event.boost, "source", None)
    user = getattr(source, "user", None)
    if user is None or user.is_bot:
        return
    await repo.record_action_signal(
        user_id=user.id,
        action_type=TaskType.BOOST.value,
        chat_id=event.chat.id,
    )


@router.message(F.chat.type.in_({"group", "supergroup"}))
async def on_group_comment(message: Message, repo: Repository) -> None:
    """Record user comment in a linked group for instant comment task verification."""
    if message.from_user is None or message.from_user.is_bot:
        return
    if not (message.text or message.caption):
        return
    managed = await repo.get_managed_chat_by_chat_id(message.chat.id)
    if managed is not None:
        await repo.record_action_signal(
            user_id=message.from_user.id,
            action_type=TaskType.COMMENT.value,
            chat_id=message.chat.id,
            message_id=message.message_id,
        )
