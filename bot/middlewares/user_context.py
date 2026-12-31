from __future__ import annotations

from datetime import timezone
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware, Bot
from aiogram.types import CallbackQuery, Message, TelegramObject
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from bot.config import Settings
from bot.db.models import utcnow
from bot.db.repository import Repository
from bot.i18n import t
from bot.keyboards.main_menu import force_sub_kb
from bot.services.settings_service import SettingsService
from bot.services.verification import is_user_member_of_chat


def _as_utc(dt):
    if dt is None:
        return None
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


class UserContextMiddleware(BaseMiddleware):
    """Injects DB session, repository, dynamic settings, user record, and enforces ban/force-sub."""

    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
        app_settings: Settings,
    ) -> None:
        self.session_factory = session_factory
        self.app_settings = app_settings

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        async with self.session_factory() as session:
            repo = Repository(session)
            settings_svc = SettingsService(session)
            data["session"] = session
            data["repo"] = repo
            data["settings_svc"] = settings_svc
            data["app_settings"] = self.app_settings

            tg_user = data.get("event_from_user")
            chat = data.get("event_chat")
            is_private = chat is not None and getattr(chat, "type", None) == "private"

            if tg_user is not None and not tg_user.is_bot:
                is_admin = tg_user.id in self.app_settings.admin_ids
                data["is_admin"] = is_admin

                # Extract referral code only on /start
                referrer_id = None
                if isinstance(event, Message) and event.text and event.text.startswith("/start"):
                    parts = event.text.split(maxsplit=1)
                    if len(parts) == 2 and parts[1].startswith("ref_"):
                        raw_ref = parts[1][4:].strip()
                        if raw_ref.isdigit():
                            referrer_id = int(raw_ref)

                full_name = " ".join(p for p in [tg_user.first_name, tg_user.last_name] if p) or str(tg_user.id)
                db_user, is_new = await repo.get_or_create_user(
                    user_id=tg_user.id,
                    username=tg_user.username,
                    full_name=full_name,
                    default_lang=self.app_settings.default_lang,
                    referrer_id=referrer_id,
                )
                data["db_user"] = db_user
                data["is_new_user"] = is_new
                data["lang"] = db_user.language

                # Enforce bans only in private chats (never block passive group/channel listeners)
                if is_private and not is_admin:
                    now = utcnow()
                    banned_until = _as_utc(db_user.banned_until)
                    if db_user.is_banned:
                        msg_text = t(db_user.language, "banned_notice", reason=db_user.ban_reason or "-")
                        await self._reply_block(event, msg_text)
                        await session.commit()
                        return None
                    if banned_until and banned_until > now:
                        until_str = banned_until.strftime("%Y-%m-%d %H:%M UTC")
                        msg_text = t(
                            db_user.language,
                            "temp_banned_notice",
                            until=until_str,
                            reason=db_user.ban_reason or "-",
                        )
                        await self._reply_block(event, msg_text)
                        await session.commit()
                        return None

                    # Enforce optional force-subscribe channels
                    skip_force_sub = False
                    if isinstance(event, CallbackQuery) and event.data:
                        if event.data.startswith("lang:") or event.data == "check_force_sub":
                            skip_force_sub = True
                    if not skip_force_sub and isinstance(event, (Message, CallbackQuery)):
                        force_channels = await settings_svc.get_force_sub_channels()
                        if force_channels:
                            bot: Bot = data["bot"]
                            missing: list[str] = []
                            for ch in force_channels:
                                if not await is_user_member_of_chat(bot, ch, tg_user.id):
                                    missing.append(ch)
                            if missing:
                                lines = "\n".join(f"• {c}" for c in missing)
                                text = t(db_user.language, "force_sub_required", channels=lines)
                                kb = force_sub_kb(db_user.language, missing)
                                await self._reply_block(event, text, kb)
                                await session.commit()
                                return None

            try:
                result = await handler(event, data)
                await session.commit()
                return result
            except Exception:
                await session.rollback()
                raise

    @staticmethod
    async def _reply_block(event: TelegramObject, text: str, reply_markup=None) -> None:
        if isinstance(event, CallbackQuery):
            await event.answer()
            if event.message:
                await event.message.answer(text, reply_markup=reply_markup, parse_mode="HTML")
        elif isinstance(event, Message):
            await event.answer(text, reply_markup=reply_markup, parse_mode="HTML")
