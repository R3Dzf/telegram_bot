from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.db.models import User
from bot.db.repository import Repository
from bot.i18n import escape_html, t
from bot.keyboards.main_menu import back_main_kb
from bot.keyboards.tasks import (
    after_verify_kb,
    report_reasons_kb,
    task_action_kb,
    task_categories_kb,
)
from bot.services.anti_cheat import check_task_rate_limit
from bot.services.settings_service import SettingsService
from bot.services.verification import is_bot_admin_in_chat, verify_task_completion

logger = logging.getLogger(__name__)
router = Router(name="tasks")


async def _show_next_task(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
    category: str,
    offset: int = 0,
) -> None:
    lang = db_user.language
    # Find next active task where bot is still admin
    attempts = 0
    chosen = None
    while attempts < 5:
        tasks = await repo.list_available_tasks(db_user.id, task_type=category, offset=offset, limit=1)
        if not tasks:
            break
        candidate = tasks[0]
        if await is_bot_admin_in_chat(bot, candidate.target_chat_id):
            chosen = candidate
            break
        # Bot was removed from admin -> auto-pause campaign immediately!
        affected = await repo.mark_chat_admin_removed(candidate.target_chat_id)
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
        attempts += 1

    if chosen is None:
        if callback.message:
            await callback.message.edit_text(
                t(lang, "no_tasks_available"),
                reply_markup=task_categories_kb(lang),
                parse_mode="HTML",
            )
        return

    vip_badge = t(lang, "vip_badge") if chosen.is_vip else ""
    task_type_label = t(lang, f"task_type_{chosen.task_type}")
    instruction = t(lang, f"instr_{chosen.task_type}")

    text = t(
        lang,
        "task_card",
        vip_badge=vip_badge,
        campaign_id=chosen.id,
        task_type=task_type_label,
        title=escape_html(chosen.target_title),
        reward=chosen.executor_reward,
        completed=chosen.completed_count,
        target=chosen.target_count,
        instruction=instruction,
    )
    kb = task_action_kb(lang, chosen.id, chosen.target_url, category, offset)
    if callback.message:
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


@router.callback_query(F.data == "menu:earn")
async def cb_earn_menu(callback: CallbackQuery, db_user: User) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "tasks_filter_header"),
            reply_markup=task_categories_kb(db_user.language),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("tasks:browse:"))
async def cb_browse_tasks(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
) -> None:
    _, _, category, raw_offset = callback.data.split(":", 3)
    offset = int(raw_offset) if raw_offset.isdigit() else 0
    await callback.answer()
    await _show_next_task(callback, bot, repo, db_user, category, offset)


@router.callback_query(F.data.startswith("tasks:verify:"))
async def cb_verify_task(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    _, _, raw_cid, category, raw_offset = callback.data.split(":", 4)
    campaign_id = int(raw_cid)
    lang = db_user.language

    # Anti-cheat rate limit check
    allowed, limit_type, limit_val = await check_task_rate_limit(repo, settings_svc, db_user.id)
    if not allowed:
        key = "rate_limit_minute" if limit_type == "minute" else "rate_limit_hour"
        await callback.answer(t(lang, key, limit=limit_val), show_alert=True)
        return

    campaign = await repo.get_campaign(campaign_id)
    if campaign is None:
        await callback.answer(t(lang, "verify_campaign_ended"), show_alert=True)
        return

    if await repo.has_completed_campaign(db_user.id, campaign_id):
        await callback.answer(t(lang, "verify_already_done"), show_alert=True)
        return

    ok, status = await verify_task_completion(bot, repo, campaign, db_user.id)
    if status == "bot_not_admin":
        await callback.answer()
        if callback.message:
            await callback.message.edit_text(
                t(lang, "verify_bot_not_admin"),
                reply_markup=after_verify_kb(lang, category),
                parse_mode="HTML",
            )
        return

    if not ok:
        await callback.answer(t(lang, "verify_failed"), show_alert=True)
        return

    early_leave_days = await settings_svc.get_int("early_leave_days", default=5)
    ref_first_bonus = await settings_svc.get_int("referral_first_task_bonus", default=30)
    ref_percent = await settings_svc.get_int("referral_percent", default=5)

    result = await repo.complete_task(
        user_id=db_user.id,
        campaign=campaign,
        early_leave_days=early_leave_days,
        referral_first_task_bonus=ref_first_bonus,
        referral_percent=ref_percent,
    )
    if not result["ok"]:
        reason_key = "verify_already_done" if result["reason"] == "already_completed" else "verify_campaign_ended"
        await callback.answer(t(lang, reason_key), show_alert=True)
        return

    # Notify referrer if they earned a reward
    ref_info = result.get("referrer_notify")
    if ref_info:
        total_ref = ref_info["bonus"] + ref_info["commission"]
        try:
            await bot.send_message(
                chat_id=ref_info["referrer_id"],
                text=t(ref_info["referrer_lang"], "referral_reward_notify", amount=total_ref),
                parse_mode="HTML",
            )
        except Exception as exc:
            logger.debug("Could not notify referrer: %s", exc)

    # Notify advertiser immediately when campaign reaches 100% completion
    owner_done = result.get("owner_completed_notify")
    if owner_done:
        try:
            await bot.send_message(
                chat_id=owner_done["owner_id"],
                text=t(
                    owner_done["owner_lang"],
                    "campaign_completed_alert",
                    campaign_id=owner_done["campaign_id"],
                    title=escape_html(owner_done["title"]),
                    target_count=owner_done["target_count"],
                ),
                parse_mode="HTML",
            )
        except Exception as exc:
            logger.debug("Could not notify campaign owner on completion: %s", exc)

    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(lang, "verify_success", reward=result["reward"], balance=result["new_balance"]),
            reply_markup=after_verify_kb(lang, category),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("tasks:skip:"))
async def cb_skip_task(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
) -> None:
    _, _, raw_cid, category, _ = callback.data.split(":", 4)
    await repo.skip_task(db_user.id, int(raw_cid))
    await callback.answer(t(db_user.language, "task_skipped"), show_alert=False)
    await _show_next_task(callback, bot, repo, db_user, category, offset=0)


@router.callback_query(F.data.startswith("tasks:report:"))
async def cb_report_menu(callback: CallbackQuery, db_user: User) -> None:
    _, _, raw_cid, category, raw_offset = callback.data.split(":", 4)
    campaign_id = int(raw_cid)
    offset = int(raw_offset) if raw_offset.isdigit() else 0
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "report_choose_reason", campaign_id=campaign_id),
            reply_markup=report_reasons_kb(db_user.language, campaign_id, category, offset),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("tasks:report_do:"))
async def cb_report_submit(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
) -> None:
    _, _, raw_cid, reason, category, _ = callback.data.split(":", 5)
    campaign_id = int(raw_cid)
    camp = await repo.report_task(db_user.id, campaign_id, reason)

    # If user reported "no_admin", immediately re-verify bot admin status!
    if camp is not None and reason == "no_admin":
        if not await is_bot_admin_in_chat(bot, camp.target_chat_id):
            await repo.mark_chat_admin_removed(camp.target_chat_id)

    await callback.answer(t(db_user.language, "report_submitted"), show_alert=True)
    await _show_next_task(callback, bot, repo, db_user, category, offset=0)


@router.message(Command("tasks"), F.chat.type == "private")
async def cmd_tasks(message: Message, db_user: User) -> None:
    await message.answer(
        t(db_user.language, "tasks_filter_header"),
        reply_markup=task_categories_kb(db_user.language),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "tasks:reset_skipped")
async def cb_reset_skipped(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    count = await repo.clear_skipped_tasks(db_user.id)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "reset_skipped_done", count=count),
            reply_markup=task_categories_kb(db_user.language),
            parse_mode="HTML",
        )
