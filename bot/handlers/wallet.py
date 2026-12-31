from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, PreCheckoutQuery

from bot.config import Settings
from bot.db.models import TopUpMethod, TopUpStatus, User
from bot.db.repository import Repository
from bot.i18n import escape_html, t
from bot.keyboards.admin import admin_topup_review_kb
from bot.keyboards.main_menu import back_main_kb, cancel_kb
from bot.keyboards.wallet import buy_methods_kb, local_packages_kb, stars_packages_kb
from bot.services.payment_service import (
    find_local_package,
    find_stars_package,
    get_local_packages,
    get_stars_packages,
    send_stars_invoice,
)
from bot.services.settings_service import SettingsService

logger = logging.getLogger(__name__)
router = Router(name="wallet")


class LocalTopUpFSM(StatesGroup):
    waiting_receipt = State()


@router.callback_query(F.data == "menu:wallet")
async def cb_wallet(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    await callback.answer()
    lang = db_user.language
    txs = await repo.get_recent_transactions(db_user.id, limit=10)
    if not txs:
        history = t(lang, "wallet_no_history")
    else:
        lines = []
        for tx in txs:
            sign = "+" if tx.amount > 0 else ""
            label = t(lang, f"tx_{tx.tx_type}")
            ts = tx.created_at.strftime("%m-%d %H:%M")
            lines.append(f"• {label}: <b>{sign}{tx.amount}</b> ({ts})")
        history = "\n".join(lines)

    text = t(
        lang,
        "wallet_summary",
        points=db_user.points,
        pending=db_user.pending_points,
        deducted=db_user.deducted_points,
        earned=db_user.total_earned,
        spent=db_user.total_spent,
        history=history,
    )
    if callback.message:
        await callback.message.edit_text(text, reply_markup=back_main_kb(lang), parse_mode="HTML")


@router.callback_query(F.data == "menu:referrals")
async def cb_referrals(
    callback: CallbackQuery,
    bot: Bot,
    repo: Repository,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    await callback.answer()
    me = await bot.get_me()
    ref_link = f"https://t.me/{me.username}?start=ref_{db_user.id}"
    stats = await repo.get_referral_stats(db_user.id)
    first_bonus = await settings_svc.get_int("referral_first_task_bonus", default=30)
    percent = await settings_svc.get_int("referral_percent", default=5)

    text = t(
        db_user.language,
        "referral_panel",
        ref_link=ref_link,
        first_bonus=first_bonus,
        percent=percent,
        total=stats["total"],
        active=stats["active"],
        earned=stats["earned"],
    )
    if callback.message:
        await callback.message.edit_text(
            text,
            reply_markup=back_main_kb(db_user.language),
            parse_mode="HTML",
            disable_web_page_preview=True,
        )


@router.callback_query(F.data == "menu:watch_ad")
async def cb_watch_ad(
    callback: CallbackQuery,
    settings_svc: SettingsService,
    db_user: User,
    app_settings: Settings,
) -> None:
    await callback.answer()
    reward = await settings_svc.get_int("ad_reward_points", default=10)
    if app_settings.mini_app_url:
        text = t(db_user.language, "watch_ad_info", reward=reward)
    else:
        text = t(db_user.language, "watch_ad_unavailable")
    if callback.message:
        await callback.message.edit_text(text, reply_markup=back_main_kb(db_user.language), parse_mode="HTML")


# ─────────────────────────── Buy Points (Stars & Local) ───────────────────────────


@router.callback_query(F.data == "menu:buy")
async def cb_buy_menu(callback: CallbackQuery, state: FSMContext, db_user: User) -> None:
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "buy_points_menu"),
            reply_markup=buy_methods_kb(db_user.language),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("buy:method:"))
async def cb_buy_method(
    callback: CallbackQuery,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    method = callback.data.split(":", 2)[2]
    await callback.answer()
    lang = db_user.language

    if method == "stars":
        pkgs = await get_stars_packages(settings_svc)
        kb = stars_packages_kb(lang, pkgs)
    else:
        pkgs = await get_local_packages(settings_svc)
        kb = local_packages_kb(lang, method, pkgs)

    if callback.message:
        await callback.message.edit_text(t(lang, "choose_package"), reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data.startswith("buy:stars:"))
async def cb_buy_stars_pkg(
    callback: CallbackQuery,
    bot: Bot,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    pkg_id = callback.data.split(":", 2)[2]
    pkg = await find_stars_package(settings_svc, pkg_id)
    if not pkg:
        await callback.answer()
        return
    await callback.answer()
    await send_stars_invoice(bot, db_user.id, db_user.language, pkg)


@router.pre_checkout_query()
async def on_pre_checkout(query: PreCheckoutQuery) -> None:
    """Approve Telegram Stars pre-checkout immediately."""
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def on_successful_stars_payment(
    message: Message,
    repo: Repository,
    db_user: User,
) -> None:
    """Automatically credit points upon successful Telegram Stars payment."""
    payment = message.successful_payment
    if payment is None or not payment.invoice_payload.startswith("stars:"):
        return

    parts = payment.invoice_payload.split(":")
    if len(parts) < 4:
        return
    points = int(parts[2])
    stars = int(parts[3])

    req = await repo.create_topup_request(
        user_id=db_user.id,
        method=TopUpMethod.STARS,
        points_amount=points,
        price_label=f"{stars} Stars",
        price_numeric=stars,
        telegram_charge_id=payment.telegram_payment_charge_id,
        status=TopUpStatus.PENDING,
    )
    await repo.approve_topup(req.id, reviewer_id=None)
    updated_user = await repo.get_user(db_user.id)

    await message.answer(
        t(
            db_user.language,
            "stars_payment_success",
            points=points,
            balance=updated_user.points if updated_user else db_user.points,
        ),
        reply_markup=back_main_kb(db_user.language),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("buy:local:"))
async def cb_buy_local_pkg(
    callback: CallbackQuery,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    _, _, method, pkg_id = callback.data.split(":", 3)
    pkg = await find_local_package(settings_svc, pkg_id)
    if not pkg:
        await callback.answer()
        return

    if method == TopUpMethod.VODAFONE_CASH.value:
        account = await settings_svc.get_str("vodafone_cash_number")
        method_label = t(db_user.language, "btn_pay_vfcash")
    else:
        account = await settings_svc.get_str("instapay_address")
        method_label = t(db_user.language, "btn_pay_instapay")

    await state.update_data(
        method=method,
        points=int(pkg["points"]),
        egp=int(pkg["egp"]),
        price_label=f"{pkg['egp']} EGP",
    )
    await state.set_state(LocalTopUpFSM.waiting_receipt)
    await callback.answer()

    if callback.message:
        await callback.message.edit_text(
            t(
                db_user.language,
                "local_payment_instructions",
                method=method_label,
                points=pkg["points"],
                price=f"{pkg['egp']} EGP",
                account=account,
            ),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(LocalTopUpFSM.waiting_receipt, F.chat.type == "private")
async def msg_receive_local_receipt(
    message: Message,
    state: FSMContext,
    bot: Bot,
    repo: Repository,
    db_user: User,
    app_settings: Settings,
) -> None:
    if not message.photo:
        await message.answer(
            t(db_user.language, "local_receipt_need_photo"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    data = await state.get_data()
    photo_id = message.photo[-1].file_id
    req = await repo.create_topup_request(
        user_id=db_user.id,
        method=TopUpMethod(data["method"]),
        points_amount=int(data["points"]),
        price_label=data["price_label"],
        price_numeric=int(data["egp"]),
        receipt_file_id=photo_id,
        status=TopUpStatus.PENDING,
    )
    await state.clear()

    await message.answer(
        t(db_user.language, "local_receipt_received", req_id=req.id),
        reply_markup=back_main_kb(db_user.language),
        parse_mode="HTML",
    )

    # Alert all admins with receipt photo + one-click approve/reject buttons
    for admin_id in app_settings.admin_ids:
        admin_user = await repo.get_user(admin_id)
        admin_lang = admin_user.language if admin_user else app_settings.default_lang
        try:
            await bot.send_photo(
                chat_id=admin_id,
                photo=photo_id,
                caption=t(
                    admin_lang,
                    "admin_new_topup_alert",
                    req_id=req.id,
                    user_id=db_user.id,
                    name=escape_html(db_user.full_name),
                    method=req.method,
                    points=req.points_amount,
                    price=req.price_label,
                ),
                reply_markup=admin_topup_review_kb(admin_lang, req.id),
                parse_mode="HTML",
            )
        except Exception as exc:
            logger.debug("Could not notify admin %s of topup #%s: %s", admin_id, req.id, exc)
