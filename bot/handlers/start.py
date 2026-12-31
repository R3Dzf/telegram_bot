from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import Settings
from bot.db.models import User
from bot.db.repository import Repository
from bot.i18n import SUPPORTED_LANGS, escape_html, t
from bot.keyboards.main_menu import back_main_kb, language_selector_kb, main_menu_kb
from bot.services.settings_service import SettingsService
from bot.services.verification import is_user_member_of_chat

router = Router(name="start")


async def _send_or_edit_main_menu(
    target: Message | CallbackQuery,
    db_user: User,
    is_admin: bool,
    app_settings: Settings,
    is_new: bool = False,
) -> None:
    key = "welcome_new" if is_new else "welcome_back"
    text = t(
        db_user.language,
        key,
        name=escape_html(db_user.full_name),
        points=db_user.points,
    )
    kb = main_menu_kb(db_user.language, is_admin=is_admin, mini_app_url=app_settings.mini_app_url)
    if isinstance(target, CallbackQuery) and target.message:
        try:
            await target.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        except Exception:
            await target.message.answer(text, reply_markup=kb, parse_mode="HTML")
    elif isinstance(target, Message):
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


@router.message(CommandStart(), F.chat.type == "private")
async def cmd_start(
    message: Message,
    state: FSMContext,
    db_user: User,
    is_new_user: bool,
    is_admin: bool,
    app_settings: Settings,
) -> None:
    await state.clear()

    if is_new_user and db_user.referred_by_id:
        await message.answer(t(db_user.language, "referral_bound"), parse_mode="HTML")

    if not db_user.language_selected:
        await message.answer(
            t(db_user.language, "choose_language"),
            reply_markup=language_selector_kb(),
            parse_mode="HTML",
        )
        return

    await _send_or_edit_main_menu(message, db_user, is_admin, app_settings, is_new=is_new_user)


@router.callback_query(F.data == "menu:main")
async def cb_main_menu(
    callback: CallbackQuery,
    state: FSMContext,
    db_user: User,
    is_admin: bool,
    app_settings: Settings,
) -> None:
    await state.clear()
    await callback.answer()
    await _send_or_edit_main_menu(callback, db_user, is_admin, app_settings, is_new=False)


@router.callback_query(F.data == "fsm:cancel")
async def cb_cancel_fsm(
    callback: CallbackQuery,
    state: FSMContext,
    db_user: User,
    is_admin: bool,
    app_settings: Settings,
) -> None:
    await state.clear()
    await callback.answer(t(db_user.language, "action_cancelled"), show_alert=False)
    await _send_or_edit_main_menu(callback, db_user, is_admin, app_settings, is_new=False)


@router.callback_query(F.data == "menu:language")
async def cb_language_menu(callback: CallbackQuery, db_user: User) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "choose_language"),
            reply_markup=language_selector_kb(),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("lang:"))
async def cb_set_language(
    callback: CallbackQuery,
    repo: Repository,
    db_user: User,
    is_admin: bool,
    app_settings: Settings,
) -> None:
    chosen = callback.data.split(":", 1)[1]
    if chosen not in SUPPORTED_LANGS:
        await callback.answer()
        return

    first_time = not db_user.language_selected
    await repo.set_user_language(db_user, chosen)
    await callback.answer(t(chosen, "lang_saved"), show_alert=False)
    await _send_or_edit_main_menu(callback, db_user, is_admin, app_settings, is_new=first_time)


@router.callback_query(F.data == "check_force_sub")
async def cb_check_force_sub(
    callback: CallbackQuery,
    bot: Bot,
    db_user: User,
    is_admin: bool,
    settings_svc: SettingsService,
    app_settings: Settings,
) -> None:
    force_channels = await settings_svc.get_force_sub_channels()
    for ch in force_channels:
        if not await is_user_member_of_chat(bot, ch, db_user.id):
            await callback.answer(t(db_user.language, "force_sub_not_joined"), show_alert=True)
            return

    await callback.answer()
    await _send_or_edit_main_menu(callback, db_user, is_admin, app_settings, is_new=False)


@router.callback_query(F.data == "menu:daily")
async def cb_daily_bonus(
    callback: CallbackQuery,
    repo: Repository,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    base_bonus = await settings_svc.get_int("daily_bonus_points", default=15)
    completed = await repo.get_user_completed_tasks_count(db_user.id)
    tier_info = repo.compute_tier_info(completed)
    bonus_pts = max(1, int(round(base_bonus * tier_info["bonus_mult"])))

    claimed, remaining = await repo.claim_daily_bonus(db_user, bonus_pts)
    await callback.answer()

    if claimed:
        text = t(
            db_user.language,
            "daily_claimed",
            points=bonus_pts,
            streak=db_user.daily_streak,
            balance=db_user.points,
        )
    else:
        total_mins = int(remaining.total_seconds() // 60) if remaining else 0
        hours, minutes = divmod(total_mins, 60)
        text = t(db_user.language, "daily_already_claimed", hours=hours, minutes=minutes)

    if callback.message:
        await callback.message.edit_text(text, reply_markup=back_main_kb(db_user.language), parse_mode="HTML")
