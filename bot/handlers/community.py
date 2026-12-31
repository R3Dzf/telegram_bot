from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.db.models import User
from bot.db.repository import Repository
from bot.i18n import escape_html, t
from bot.keyboards.main_menu import back_main_kb, cancel_kb
from bot.services.settings_service import SettingsService

logger = logging.getLogger(__name__)
router = Router(name="community")


class PromoFSM(StatesGroup):
    waiting_code = State()


class P2PTransferFSM(StatesGroup):
    waiting_recipient = State()
    waiting_amount = State()


# ─────────────────────────── Promo / Gift Codes ───────────────────────────


@router.message(Command("promo"), F.chat.type == "private")
async def cmd_promo(message: Message, state: FSMContext, db_user: User) -> None:
    await state.set_state(PromoFSM.waiting_code)
    await message.answer(
        t(db_user.language, "promo_ask_code"),
        reply_markup=cancel_kb(db_user.language),
        parse_mode="HTML",
    )


@router.callback_query(F.data == "menu:promo")
async def cb_promo_start(callback: CallbackQuery, state: FSMContext, db_user: User) -> None:
    await state.set_state(PromoFSM.waiting_code)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "promo_ask_code"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(PromoFSM.waiting_code, F.chat.type == "private")
async def msg_redeem_promo(
    message: Message,
    state: FSMContext,
    repo: Repository,
    db_user: User,
) -> None:
    code = (message.text or "").strip()
    if not code:
        return

    res = await repo.redeem_promo_code(db_user.id, code)
    await state.clear()
    lang = db_user.language

    if res["ok"]:
        text = t(
            lang,
            "promo_redeem_ok",
            code=escape_html(res["code"]),
            reward=res["reward"],
            balance=res["new_balance"],
        )
    else:
        reason_map = {
            "invalid": "promo_invalid",
            "exhausted": "promo_exhausted",
            "already_used": "promo_already_used",
        }
        text = t(lang, reason_map.get(res["reason"], "promo_invalid"))

    await message.answer(text, reply_markup=back_main_kb(lang), parse_mode="HTML")


# ─────────────────────────── Leaderboard & Tiers ───────────────────────────


async def _build_leaderboard_text(repo: Repository, db_user: User) -> str:
    lang = db_user.language
    completed = await repo.get_user_completed_tasks_count(db_user.id)
    tier_info = repo.compute_tier_info(completed)
    tier_label = t(lang, f"tier_{tier_info['tier']}")
    next_info = (
        t(lang, "leaderboard_next_tier", next_at=tier_info["next_at"])
        if tier_info["next_at"] is not None
        else ""
    )

    top_earners = await repo.get_leaderboard_top_earners(limit=10)
    if top_earners:
        earner_lines = []
        for idx, u in enumerate(top_earners, start=1):
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(idx, f"{idx}.")
            earner_lines.append(f"{medal} <b>{escape_html(u.full_name[:20])}</b> — {u.total_earned} pts")
        earners_str = "\n".join(earner_lines)
    else:
        earners_str = t(lang, "leaderboard_empty")

    top_refs = await repo.get_leaderboard_top_referrers(limit=5)
    if top_refs:
        ref_lines = []
        for idx, (u, cnt) in enumerate(top_refs, start=1):
            medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(idx, f"{idx}.")
            ref_lines.append(f"{medal} <b>{escape_html(u.full_name[:20])}</b> — {cnt}")
        refs_str = "\n".join(ref_lines)
    else:
        refs_str = t(lang, "leaderboard_empty")

    return t(
        lang,
        "leaderboard_header",
        tier_label=tier_label,
        completed_tasks=completed,
        next_info=next_info,
        earners=earners_str,
        referrers=refs_str,
    )


@router.message(Command("top"), F.chat.type == "private")
async def cmd_top(message: Message, repo: Repository, db_user: User) -> None:
    text = await _build_leaderboard_text(repo, db_user)
    await message.answer(text, reply_markup=back_main_kb(db_user.language), parse_mode="HTML")


@router.callback_query(F.data == "menu:leaderboard")
async def cb_leaderboard(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    await callback.answer()
    text = await _build_leaderboard_text(repo, db_user)
    if callback.message:
        await callback.message.edit_text(text, reply_markup=back_main_kb(db_user.language), parse_mode="HTML")


# ─────────────────────────── P2P Points Transfer ───────────────────────────


@router.callback_query(F.data == "menu:p2p")
async def cb_p2p_start(
    callback: CallbackQuery,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    fee_pct = await settings_svc.get_int("p2p_fee_percent", default=5)
    min_amt = await settings_svc.get_int("p2p_min_amount", default=20)
    await state.set_state(P2PTransferFSM.waiting_recipient)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(
                db_user.language,
                "p2p_ask_recipient",
                balance=db_user.points,
                fee_percent=fee_pct,
                min_amount=min_amt,
            ),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(P2PTransferFSM.waiting_recipient, F.chat.type == "private")
async def msg_p2p_recipient(
    message: Message,
    state: FSMContext,
    repo: Repository,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    q = (message.text or "").strip()
    target = await repo.get_user(int(q)) if q.isdigit() else await repo.get_user_by_username(q)
    if target is None:
        await message.answer(
            t(db_user.language, "admin_user_not_found"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return
    if target.id == db_user.id:
        await message.answer(
            t(db_user.language, "p2p_self_error"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    min_amt = await settings_svc.get_int("p2p_min_amount", default=20)
    await state.update_data(recipient_id=target.id, recipient_name=target.full_name)
    await state.set_state(P2PTransferFSM.waiting_amount)
    await message.answer(
        t(db_user.language, "p2p_ask_amount", name=escape_html(target.full_name), min_amount=min_amt),
        reply_markup=cancel_kb(db_user.language),
        parse_mode="HTML",
    )


@router.message(P2PTransferFSM.waiting_amount, F.chat.type == "private")
async def msg_p2p_amount(
    message: Message,
    state: FSMContext,
    bot: Bot,
    repo: Repository,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer(
            t(db_user.language, "admin_invalid_number"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    amount = int(raw)
    data = await state.get_data()
    recipient_id = int(data["recipient_id"])
    recipient_name = data["recipient_name"]
    fee_pct = await settings_svc.get_int("p2p_fee_percent", default=5)
    min_amt = await settings_svc.get_int("p2p_min_amount", default=20)

    res = await repo.transfer_points_p2p(
        sender_id=db_user.id,
        recipient_id=recipient_id,
        amount=amount,
        fee_percent=fee_pct,
        min_amount=min_amt,
    )
    lang = db_user.language

    if not res["ok"]:
        reason = res["reason"]
        if reason == "below_min":
            err = t(lang, "p2p_below_min", min_amount=min_amt)
        elif reason == "insufficient":
            err = t(lang, "p2p_insufficient", balance=res.get("balance", db_user.points))
        else:
            err = t(lang, "admin_user_not_found")
        await message.answer(err, reply_markup=cancel_kb(lang), parse_mode="HTML")
        return

    await state.clear()
    await message.answer(
        t(
            lang,
            "p2p_success_sender",
            name=escape_html(recipient_name),
            sent=res["sent"],
            fee=res["fee"],
            received=res["received"],
            balance=res["sender_balance"],
        ),
        reply_markup=back_main_kb(lang),
        parse_mode="HTML",
    )

    # Notify recipient in their preferred language
    try:
        await bot.send_message(
            chat_id=recipient_id,
            text=t(
                res["recipient_lang"],
                "p2p_success_recipient",
                name=escape_html(db_user.full_name),
                received=res["received"],
                balance=res["recipient_balance"],
            ),
            parse_mode="HTML",
        )
    except Exception as exc:
        logger.debug("Could not notify P2P recipient %s: %s", recipient_id, exc)
