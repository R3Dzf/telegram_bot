from __future__ import annotations

import asyncio
import csv
import io
import logging
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery, FSInputFile, Message

from bot.config import Settings
from bot.db.models import CampaignStatus, TransactionType, User
from bot.db.repository import Repository
from bot.i18n import escape_html, t
from bot.keyboards.admin import (
    admin_campaign_actions_kb,
    admin_campaigns_list_kb,
    admin_dashboard_kb,
    admin_settings_kb,
    admin_topup_review_kb,
    admin_user_actions_kb,
)
from bot.keyboards.main_menu import cancel_kb
from bot.services.settings_service import EDITABLE_SETTING_KEYS, SettingsService

logger = logging.getLogger(__name__)
router = Router(name="admin")


class AdminFSM(StatesGroup):
    waiting_user_query = State()
    waiting_adjust_amount = State()
    waiting_broadcast = State()
    waiting_setting_value = State()
    waiting_promo_create = State()


async def _show_dashboard(target: Message | CallbackQuery, repo: Repository, lang: str) -> None:
    stats = await repo.get_admin_stats()
    text = t(lang, "admin_dashboard", **stats)
    kb = admin_dashboard_kb(lang, pending_topups=stats["pending_topups"])
    if isinstance(target, CallbackQuery) and target.message:
        try:
            await target.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        except Exception:
            await target.message.answer(text, reply_markup=kb, parse_mode="HTML")
    elif isinstance(target, Message):
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


@router.message(Command("admin"), F.chat.type == "private")
async def cmd_admin(message: Message, state: FSMContext, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await message.answer(t(db_user.language, "admin_only"), parse_mode="HTML")
        return
    await state.clear()
    await _show_dashboard(message, repo, db_user.language)


@router.callback_query(F.data == "admin:dashboard")
async def cb_admin_dashboard(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await state.clear()
    await callback.answer()
    await _show_dashboard(callback, repo, db_user.language)


# ─────────────────────────── Manual Top-Up Review ───────────────────────────


@router.callback_query(F.data == "admin:topups")
async def cb_admin_topups(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await callback.answer()
    pending = await repo.list_pending_topups(limit=10)
    if not pending:
        if callback.message:
            await callback.message.answer(t(db_user.language, "admin_no_pending_topups"), parse_mode="HTML")
        return

    for req in pending:
        u = await repo.get_user(req.user_id)
        caption = t(
            db_user.language,
            "admin_new_topup_alert",
            req_id=req.id,
            user_id=req.user_id,
            name=escape_html(u.full_name if u else str(req.user_id)),
            method=req.method,
            points=req.points_amount,
            price=req.price_label,
        )
        kb = admin_topup_review_kb(db_user.language, req.id)
        if req.receipt_file_id:
            await bot.send_photo(
                chat_id=db_user.id,
                photo=req.receipt_file_id,
                caption=caption,
                reply_markup=kb,
                parse_mode="HTML",
            )
        else:
            await bot.send_message(chat_id=db_user.id, text=caption, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data.startswith("admin:topup_ok:"))
async def cb_admin_approve_topup(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    req_id = int(callback.data.split(":", 2)[2])
    req = await repo.approve_topup(req_id, reviewer_id=db_user.id)
    if req is None:
        await callback.answer("Already processed.", show_alert=True)
        return

    target_user = await repo.get_user(req.user_id)
    if target_user:
        try:
            await bot.send_message(
                chat_id=target_user.id,
                text=t(
                    target_user.language,
                    "topup_approved_user",
                    req_id=req.id,
                    points=req.points_amount,
                    balance=target_user.points,
                ),
                parse_mode="HTML",
            )
        except Exception:
            pass

    done_text = t(db_user.language, "admin_topup_approved_done", req_id=req.id, points=req.points_amount)
    await callback.answer(done_text, show_alert=False)
    if callback.message:
        try:
            if callback.message.caption:
                await callback.message.edit_caption(caption=f"{callback.message.caption}\n\n{done_text}", parse_mode="HTML")
            else:
                await callback.message.edit_text(done_text, parse_mode="HTML")
        except Exception:
            pass


@router.callback_query(F.data.startswith("admin:topup_no:"))
async def cb_admin_reject_topup(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    req_id = int(callback.data.split(":", 2)[2])
    req = await repo.reject_topup(req_id, reviewer_id=db_user.id)
    if req is None:
        await callback.answer("Already processed.", show_alert=True)
        return

    target_user = await repo.get_user(req.user_id)
    if target_user:
        try:
            await bot.send_message(
                chat_id=target_user.id,
                text=t(target_user.language, "topup_rejected_user", req_id=req.id),
                parse_mode="HTML",
            )
        except Exception:
            pass

    done_text = t(db_user.language, "admin_topup_rejected_done", req_id=req.id)
    await callback.answer(done_text, show_alert=False)
    if callback.message:
        try:
            if callback.message.caption:
                await callback.message.edit_caption(caption=f"{callback.message.caption}\n\n{done_text}", parse_mode="HTML")
            else:
                await callback.message.edit_text(done_text, parse_mode="HTML")
        except Exception:
            pass


# ─────────────────────────── User Management ───────────────────────────


@router.callback_query(F.data == "admin:users")
async def cb_admin_users(callback: CallbackQuery, state: FSMContext, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await state.set_state(AdminFSM.waiting_user_query)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_ask_user_query"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


async def _send_user_card(target: Message | CallbackQuery, u: User, admin_lang: str) -> None:
    banned_str = t(admin_lang, "yes") if (u.is_banned or u.banned_until) else t(admin_lang, "no")
    text = t(
        admin_lang,
        "admin_user_card",
        user_id=u.id,
        name=escape_html(u.full_name),
        username=f"@{u.username}" if u.username else "-",
        lang=u.language,
        points=u.points,
        deducted=u.deducted_points,
        warnings=u.warnings_count,
        banned=banned_str,
    )
    kb = admin_user_actions_kb(admin_lang, u)
    if isinstance(target, CallbackQuery) and target.message:
        await target.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    elif isinstance(target, Message):
        await target.answer(text, reply_markup=kb, parse_mode="HTML")


@router.message(AdminFSM.waiting_user_query, F.chat.type == "private")
async def msg_admin_lookup_user(
    message: Message,
    state: FSMContext,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        return
    q = (message.text or "").strip()
    target = await repo.get_user(int(q)) if q.isdigit() else await repo.get_user_by_username(q)
    if target is None:
        await message.answer(
            t(db_user.language, "admin_user_not_found"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return
    await state.clear()
    await _send_user_card(message, target, db_user.language)


@router.callback_query(F.data.startswith("admin:ban:"))
async def cb_admin_ban(callback: CallbackQuery, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    uid = int(callback.data.split(":", 2)[2])
    target = await repo.get_user(uid)
    if target:
        target.is_banned = True
        target.ban_reason = "Banned by administrator"
        await callback.answer()
        await _send_user_card(callback, target, db_user.language)


@router.callback_query(F.data.startswith("admin:unban:"))
async def cb_admin_unban(callback: CallbackQuery, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    uid = int(callback.data.split(":", 2)[2])
    target = await repo.get_user(uid)
    if target:
        target.is_banned = False
        target.banned_until = None
        target.ban_reason = None
        await callback.answer()
        await _send_user_card(callback, target, db_user.language)


@router.callback_query(F.data.startswith("admin:adjust:"))
async def cb_admin_adjust_start(
    callback: CallbackQuery,
    state: FSMContext,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    uid = int(callback.data.split(":", 2)[2])
    await state.update_data(target_uid=uid)
    await state.set_state(AdminFSM.waiting_adjust_amount)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_ask_adjust_amount"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(AdminFSM.waiting_adjust_amount, F.chat.type == "private")
async def msg_admin_adjust_amount(
    message: Message,
    state: FSMContext,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        return
    raw = (message.text or "").strip()
    try:
        delta = int(raw)
    except ValueError:
        await message.answer(t(db_user.language, "admin_invalid_number"), parse_mode="HTML")
        return

    data = await state.get_data()
    uid = int(data["target_uid"])
    updated = await repo.add_points(
        uid,
        delta,
        TransactionType.ADMIN_ADJUST,
        description=f"Admin adjustment by {db_user.id}",
    )
    await state.clear()
    await message.answer(
        t(db_user.language, "admin_user_updated", points=updated.points),
        parse_mode="HTML",
    )
    await _send_user_card(message, updated, db_user.language)


# ─────────────────────────── Campaign Moderation ───────────────────────────


@router.callback_query(F.data == "admin:campaigns")
async def cb_admin_campaigns(callback: CallbackQuery, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await callback.answer()
    camps = await repo.list_all_campaigns_for_admin(limit=20)
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_campaigns_header"),
            reply_markup=admin_campaigns_list_kb(db_user.language, camps),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("admin:camp:"))
async def cb_admin_campaign_detail(callback: CallbackQuery, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None:
        await callback.answer()
        return
    await callback.answer()
    lang = db_user.language
    text = t(
        lang,
        "campaign_detail",
        campaign_id=camp.id,
        vip_badge="⭐ VIP" if camp.is_vip else "",
        title=escape_html(camp.target_title),
        task_type=t(lang, f"task_type_{camp.task_type}"),
        status=t(lang, f"status_{camp.status}"),
        completed=camp.completed_count,
        target=camp.target_count,
        remaining=max(0, camp.target_count - camp.completed_count),
        budget=camp.remaining_budget,
    )
    if callback.message:
        await callback.message.edit_text(
            text,
            reply_markup=admin_campaign_actions_kb(lang, camp.id),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("admin:camp_refund:"))
async def cb_admin_camp_refund(callback: CallbackQuery, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None:
        await callback.answer()
        return
    refund = await repo.cancel_campaign_and_refund(camp, refund=True, new_status=CampaignStatus.CANCELLED)
    await callback.answer(
        t(db_user.language, "admin_camp_action_done", campaign_id=cid, refund=refund),
        show_alert=True,
    )
    await _show_dashboard(callback, repo, db_user.language)


@router.callback_query(F.data.startswith("admin:camp_freeze:"))
async def cb_admin_camp_freeze(callback: CallbackQuery, repo: Repository, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None:
        await callback.answer()
        return
    refund = await repo.cancel_campaign_and_refund(camp, refund=False, new_status=CampaignStatus.FROZEN)
    await callback.answer(
        t(db_user.language, "admin_camp_action_done", campaign_id=cid, refund=refund),
        show_alert=True,
    )
    await _show_dashboard(callback, repo, db_user.language)


# ─────────────────────────── Broadcast ───────────────────────────


@router.callback_query(F.data == "admin:broadcast")
async def cb_admin_broadcast(callback: CallbackQuery, state: FSMContext, db_user: User, is_admin: bool) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await state.set_state(AdminFSM.waiting_broadcast)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_ask_broadcast"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(AdminFSM.waiting_broadcast, F.chat.type == "private")
async def msg_admin_broadcast_send(
    message: Message,
    state: FSMContext,
    bot: Bot,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        return
    await state.clear()
    user_ids = await repo.list_all_user_ids()
    await message.answer(t(db_user.language, "admin_broadcast_started", total=len(user_ids)), parse_mode="HTML")

    sent = 0
    failed = 0
    for uid in user_ids:
        try:
            await bot.copy_message(chat_id=uid, from_chat_id=message.chat.id, message_id=message.message_id)
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.04)  # Respect Telegram 30 msg/sec broadcast limit

    await message.answer(t(db_user.language, "admin_broadcast_done", sent=sent, failed=failed), parse_mode="HTML")


# ─────────────────────────── Live Dynamic Settings ───────────────────────────


@router.callback_query(F.data == "admin:settings")
async def cb_admin_settings(
    callback: CallbackQuery,
    settings_svc: SettingsService,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await callback.answer()
    current = await settings_svc.get_all()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_settings_header"),
            reply_markup=admin_settings_kb(db_user.language, current),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("admin:set:"))
async def cb_admin_edit_setting(
    callback: CallbackQuery,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    key = callback.data.split(":", 2)[2]
    if key not in EDITABLE_SETTING_KEYS:
        await callback.answer()
        return
    current_val = await settings_svc.get_str(key)
    await state.update_data(setting_key=key)
    await state.set_state(AdminFSM.waiting_setting_value)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_setting_ask_value", key=key, current=escape_html(current_val)),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(AdminFSM.waiting_setting_value, F.chat.type == "private")
async def msg_admin_save_setting(
    message: Message,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        return
    data = await state.get_data()
    key = data["setting_key"]
    new_value = (message.text or "").strip()
    if new_value == "-":
        new_value = ""
    await settings_svc.set_value(key, new_value)
    await state.clear()

    current = await settings_svc.get_all()
    await message.answer(
        t(db_user.language, "admin_setting_saved", key=key, value=escape_html(new_value or "(empty)")),
        reply_markup=admin_settings_kb(db_user.language, current),
        parse_mode="HTML",
    )


# ─────────────────────────── Promo Codes & Backup / CSV ───────────────────────────


@router.callback_query(F.data == "admin:promos")
async def cb_admin_promos(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await state.set_state(AdminFSM.waiting_promo_create)
    await callback.answer()
    promos = await repo.list_promo_codes(limit=15)
    if promos:
        lines = [
            f"• <code>{p.code}</code> — +{p.points_reward} pts ({p.used_count}/{p.max_uses}) {'🟢' if p.is_active else '🔴'}"
            for p in promos
        ]
        items_str = "\n".join(lines)
    else:
        items_str = t(db_user.language, "leaderboard_empty")

    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "admin_promos_header", items=items_str),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(AdminFSM.waiting_promo_create, F.chat.type == "private")
async def msg_admin_create_promo(
    message: Message,
    state: FSMContext,
    repo: Repository,
    db_user: User,
    is_admin: bool,
) -> None:
    if not is_admin:
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer(
            t(db_user.language, "admin_promo_bad_format"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    code, pts, max_uses = parts[0].upper(), int(parts[1]), int(parts[2])
    if pts <= 0 or max_uses <= 0:
        await message.answer(t(db_user.language, "admin_promo_bad_format"), parse_mode="HTML")
        return

    try:
        promo = await repo.create_promo_code(code=code, points_reward=pts, max_uses=max_uses, created_by=db_user.id)
    except Exception:
        await message.answer(t(db_user.language, "admin_promo_bad_format"), parse_mode="HTML")
        return

    await state.clear()
    await message.answer(
        t(db_user.language, "admin_promo_created", code=promo.code, points=promo.points_reward, max_uses=promo.max_uses),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "admin:backup")
async def cb_admin_backup(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    db_user: User,
    is_admin: bool,
    app_settings: Settings,
) -> None:
    if not is_admin:
        await callback.answer(t(db_user.language, "admin_only"), show_alert=True)
        return
    await callback.answer()

    # 1) Generate CSV report of top users
    users = await repo.list_top_users_for_export(limit=500)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "username", "full_name", "language", "points", "total_earned", "total_spent", "warnings", "is_banned"])
    for u in users:
        writer.writerow([u.id, u.username or "", u.full_name, u.language, u.points, u.total_earned, u.total_spent, u.warnings_count, u.is_banned])
    csv_bytes = buf.getvalue().encode("utf-8-sig")
    await bot.send_document(
        chat_id=db_user.id,
        document=BufferedInputFile(csv_bytes, filename="users_export.csv"),
    )

    # 2) If running on SQLite file, also send the raw DB file as an instant backup
    db_url = app_settings.database_url
    if db_url.startswith("sqlite") and ":memory:" not in db_url:
        parts = db_url.split("///", 1)
        if len(parts) == 2:
            db_path = Path(parts[1])
            if db_path.exists():
                await bot.send_document(chat_id=db_user.id, document=FSInputFile(db_path))

    if callback.message:
        await callback.message.answer(t(db_user.language, "admin_backup_sent"), parse_mode="HTML")
