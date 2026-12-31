from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.db.models import CampaignStatus, TaskType, User
from bot.db.repository import Repository
from bot.i18n import escape_html, t
from bot.keyboards.advertiser import (
    advertiser_menu_kb,
    choose_chat_kb,
    choose_task_type_kb,
    choose_vip_kb,
    confirm_campaign_kb,
    manage_campaign_kb,
    my_campaigns_list_kb,
)
from bot.keyboards.main_menu import back_main_kb, cancel_kb
from bot.services.campaign_service import (
    compute_campaign_total_cost,
    compute_executor_reward,
    extract_message_id_from_link,
)
from bot.services.settings_service import SettingsService
from bot.services.verification import is_bot_admin_in_chat

router = Router(name="advertiser")


class CreateCampaignFSM(StatesGroup):
    choose_chat = State()
    choose_type = State()
    waiting_post = State()
    waiting_count = State()
    waiting_price = State()
    choose_vip = State()
    confirm = State()


@router.callback_query(F.data == "menu:advertise")
async def cb_advertiser_menu(
    callback: CallbackQuery,
    state: FSMContext,
    bot: Bot,
    repo: Repository,
    db_user: User,
) -> None:
    await state.clear()
    await callback.answer()
    me = await bot.get_me()
    chats = await repo.list_user_managed_chats(db_user.id, only_admin=True)
    text = t(
        db_user.language,
        "advertiser_menu",
        points=db_user.points,
        chats_count=len(chats),
    )
    if callback.message:
        await callback.message.edit_text(
            text,
            reply_markup=advertiser_menu_kb(db_user.language, me.username or ""),
            parse_mode="HTML",
        )


@router.callback_query(F.data == "adv:chats")
async def cb_my_chats(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    await callback.answer()
    chats = await repo.list_user_managed_chats(db_user.id, only_admin=True)
    if not chats:
        if callback.message:
            await callback.message.edit_text(
                t(db_user.language, "no_linked_chats"),
                reply_markup=back_main_kb(db_user.language),
                parse_mode="HTML",
            )
        return

    lines = []
    for ch in chats:
        icon = "📢" if ch.chat_type == "channel" else "👥"
        link = ch.invite_link or (f"https://t.me/{ch.username}" if ch.username else "-")
        lines.append(f"{icon} <b>{escape_html(ch.title)}</b>\n{link}")

    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "linked_chats_list", items="\n\n".join(lines)),
            reply_markup=back_main_kb(db_user.language),
            parse_mode="HTML",
            disable_web_page_preview=True,
        )


# ─────────────────────────── Create Campaign Wizard ───────────────────────────


@router.callback_query(F.data == "adv:create")
async def cb_start_create_campaign(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    db_user: User,
) -> None:
    await callback.answer()
    chats = await repo.list_user_managed_chats(db_user.id, only_admin=True)
    if not chats:
        if callback.message:
            await callback.message.edit_text(
                t(db_user.language, "no_linked_chats"),
                reply_markup=back_main_kb(db_user.language),
                parse_mode="HTML",
            )
        return

    await state.set_state(CreateCampaignFSM.choose_chat)
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "camp_choose_chat"),
            reply_markup=choose_chat_kb(db_user.language, chats),
            parse_mode="HTML",
        )


@router.callback_query(CreateCampaignFSM.choose_chat, F.data.startswith("adv:chat:"))
async def cb_choose_chat(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    db_user: User,
) -> None:
    managed_id = int(callback.data.split(":", 2)[2])
    chat = await repo.get_managed_chat(managed_id)
    if chat is None or chat.owner_id != db_user.id:
        await callback.answer()
        return

    await state.update_data(managed_chat_id=chat.id)
    await state.set_state(CreateCampaignFSM.choose_type)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "camp_choose_type", title=escape_html(chat.title)),
            reply_markup=choose_task_type_kb(db_user.language, chat.chat_type),
            parse_mode="HTML",
        )


@router.callback_query(CreateCampaignFSM.choose_type, F.data.startswith("adv:type:"))
async def cb_choose_type(
    callback: CallbackQuery,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    task_type_str = callback.data.split(":", 2)[2]
    await state.update_data(task_type=task_type_str, target_message_id=None, target_poll_id=None, post_url=None)
    await callback.answer()

    if task_type_str in {TaskType.REACTION.value, TaskType.POLL_VOTE.value}:
        await state.set_state(CreateCampaignFSM.waiting_post)
        if callback.message:
            await callback.message.edit_text(
                t(db_user.language, "camp_ask_post_link"),
                reply_markup=cancel_kb(db_user.language),
                parse_mode="HTML",
            )
        return

    min_count = await settings_svc.get_int("min_campaign_count", default=10)
    max_count = await settings_svc.get_int("max_campaign_count", default=50000)
    await state.set_state(CreateCampaignFSM.waiting_count)
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "camp_ask_count", min_count=min_count, max_count=max_count),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )


@router.message(CreateCampaignFSM.waiting_post, F.chat.type == "private")
async def msg_receive_post(
    message: Message,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    data = await state.get_data()
    task_type_str = data["task_type"]

    target_msg_id = None
    target_poll_id = None
    post_url = None

    if message.poll is not None:
        target_poll_id = message.poll.id
        target_msg_id = message.forward_from_message_id or message.message_id
    elif message.forward_from_message_id:
        target_msg_id = message.forward_from_message_id
    elif message.text:
        extracted = extract_message_id_from_link(message.text)
        if extracted:
            target_msg_id = extracted
            post_url = message.text.strip()

    if task_type_str == TaskType.POLL_VOTE.value and not (target_poll_id or target_msg_id):
        await message.answer(
            t(db_user.language, "camp_invalid_post"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return
    if task_type_str == TaskType.REACTION.value and not target_msg_id:
        await message.answer(
            t(db_user.language, "camp_invalid_post"),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    await state.update_data(target_message_id=target_msg_id, target_poll_id=target_poll_id, post_url=post_url)
    min_count = await settings_svc.get_int("min_campaign_count", default=10)
    max_count = await settings_svc.get_int("max_campaign_count", default=50000)
    await state.set_state(CreateCampaignFSM.waiting_count)
    await message.answer(
        t(db_user.language, "camp_ask_count", min_count=min_count, max_count=max_count),
        reply_markup=cancel_kb(db_user.language),
        parse_mode="HTML",
    )


@router.message(CreateCampaignFSM.waiting_count, F.chat.type == "private")
async def msg_receive_count(
    message: Message,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    min_count = await settings_svc.get_int("min_campaign_count", default=10)
    max_count = await settings_svc.get_int("max_campaign_count", default=50000)

    raw = (message.text or "").strip()
    if not raw.isdigit() or not (min_count <= int(raw) <= max_count):
        await message.answer(
            t(db_user.language, "camp_invalid_count", min_count=min_count, max_count=max_count),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    data = await state.get_data()
    task_type = TaskType(data["task_type"])
    min_price = await settings_svc.get_min_price_for_task(task_type)
    commission = await settings_svc.get_int("commission_percent", default=20)

    await state.update_data(target_count=int(raw))
    await state.set_state(CreateCampaignFSM.waiting_price)
    await message.answer(
        t(db_user.language, "camp_ask_price", min_price=min_price, commission=commission),
        reply_markup=cancel_kb(db_user.language),
        parse_mode="HTML",
    )


@router.message(CreateCampaignFSM.waiting_price, F.chat.type == "private")
async def msg_receive_price(
    message: Message,
    state: FSMContext,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    data = await state.get_data()
    task_type = TaskType(data["task_type"])
    min_price = await settings_svc.get_min_price_for_task(task_type)

    raw = (message.text or "").strip()
    if not raw.isdigit() or int(raw) < min_price:
        await message.answer(
            t(db_user.language, "camp_invalid_price", min_price=min_price),
            reply_markup=cancel_kb(db_user.language),
            parse_mode="HTML",
        )
        return

    vip_fee = await settings_svc.get_int("vip_priority_fee", default=100)
    await state.update_data(unit_price=int(raw))
    await state.set_state(CreateCampaignFSM.choose_vip)
    await message.answer(
        t(db_user.language, "camp_ask_vip", vip_fee=vip_fee),
        reply_markup=choose_vip_kb(db_user.language, vip_fee),
        parse_mode="HTML",
    )


@router.callback_query(CreateCampaignFSM.choose_vip, F.data.startswith("adv:vip:"))
async def cb_choose_vip(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    settings_svc: SettingsService,
    db_user: User,
) -> None:
    is_vip = callback.data.endswith(":1")
    data = await state.get_data()
    chat = await repo.get_managed_chat(data["managed_chat_id"])
    if chat is None:
        await state.clear()
        await callback.answer()
        return

    commission = await settings_svc.get_int("commission_percent", default=20)
    vip_fee = await settings_svc.get_int("vip_priority_fee", default=100)
    unit_price = int(data["unit_price"])
    count = int(data["target_count"])
    reward = compute_executor_reward(unit_price, commission)
    total_cost = compute_campaign_total_cost(count, unit_price, is_vip, vip_fee)

    await state.update_data(is_vip=is_vip, vip_fee=vip_fee, reward=reward, total_cost=total_cost)
    await state.set_state(CreateCampaignFSM.confirm)
    await callback.answer()

    lang = db_user.language
    vip_text = f"{t(lang, 'yes')} (+{vip_fee})" if is_vip else t(lang, "no")
    text = t(
        lang,
        "camp_confirm",
        title=escape_html(chat.title),
        task_type=t(lang, f"task_type_{data['task_type']}"),
        count=count,
        unit_price=unit_price,
        reward=reward,
        vip_text=vip_text,
        total_cost=total_cost,
        balance=db_user.points,
    )
    if callback.message:
        await callback.message.edit_text(text, reply_markup=confirm_campaign_kb(lang), parse_mode="HTML")


@router.callback_query(CreateCampaignFSM.confirm, F.data == "adv:confirm:yes")
async def cb_confirm_campaign(
    callback: CallbackQuery,
    state: FSMContext,
    repo: Repository,
    db_user: User,
) -> None:
    data = await state.get_data()
    chat = await repo.get_managed_chat(data["managed_chat_id"])
    if chat is None:
        await state.clear()
        await callback.answer()
        return

    total_cost = int(data["total_cost"])
    if db_user.points < total_cost:
        await callback.answer()
        if callback.message:
            await callback.message.edit_text(
                t(db_user.language, "camp_insufficient_balance", total_cost=total_cost, balance=db_user.points),
                reply_markup=back_main_kb(db_user.language),
                parse_mode="HTML",
            )
        await state.clear()
        return

    target_url = data.get("post_url") or chat.invite_link or (f"https://t.me/{chat.username}" if chat.username else "")
    if data.get("target_message_id") and chat.username and not data.get("post_url"):
        target_url = f"https://t.me/{chat.username}/{data['target_message_id']}"

    campaign = await repo.create_campaign(
        owner_id=db_user.id,
        managed_chat_id=chat.id,
        target_chat_id=chat.chat_id,
        target_title=chat.title,
        target_url=target_url,
        task_type=TaskType(data["task_type"]),
        target_count=int(data["target_count"]),
        advertiser_unit_price=int(data["unit_price"]),
        executor_reward=int(data["reward"]),
        is_vip=bool(data["is_vip"]),
        vip_fee=int(data["vip_fee"]),
        target_message_id=data.get("target_message_id"),
        target_poll_id=data.get("target_poll_id"),
    )
    await state.clear()
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "camp_created_success", campaign_id=campaign.id),
            reply_markup=manage_campaign_kb(db_user.language, campaign),
            parse_mode="HTML",
        )


# ─────────────────────────── Manage Advertiser Campaigns ───────────────────────────


@router.callback_query(F.data == "adv:campaigns")
async def cb_my_campaigns(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    await callback.answer()
    campaigns = await repo.list_user_campaigns(db_user.id, limit=20)
    if not campaigns:
        if callback.message:
            await callback.message.edit_text(
                t(db_user.language, "no_campaigns"),
                reply_markup=back_main_kb(db_user.language),
                parse_mode="HTML",
            )
        return

    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "my_campaigns_header"),
            reply_markup=my_campaigns_list_kb(db_user.language, campaigns),
            parse_mode="HTML",
        )


async def _render_campaign_detail(callback: CallbackQuery, camp, lang: str) -> None:
    vip_badge = "⭐ VIP" if camp.is_vip else ""
    text = t(
        lang,
        "campaign_detail",
        campaign_id=camp.id,
        vip_badge=vip_badge,
        title=escape_html(camp.target_title),
        task_type=t(lang, f"task_type_{camp.task_type}"),
        status=t(lang, f"status_{camp.status}"),
        completed=camp.completed_count,
        target=camp.target_count,
        remaining=max(0, camp.target_count - camp.completed_count),
        budget=camp.remaining_budget,
    )
    if callback.message:
        await callback.message.edit_text(text, reply_markup=manage_campaign_kb(lang, camp), parse_mode="HTML")


@router.callback_query(F.data.startswith("adv:camp:"))
async def cb_campaign_detail(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None or camp.owner_id != db_user.id:
        await callback.answer()
        return
    await callback.answer()
    await _render_campaign_detail(callback, camp, db_user.language)


@router.callback_query(F.data.startswith("adv:pause:"))
async def cb_pause_campaign(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None or camp.owner_id != db_user.id:
        await callback.answer()
        return
    if camp.status == CampaignStatus.ACTIVE.value:
        camp.status = CampaignStatus.PAUSED.value
    await callback.answer(t(db_user.language, "camp_paused_ok"), show_alert=False)
    await _render_campaign_detail(callback, camp, db_user.language)


@router.callback_query(F.data.startswith("adv:resume:"))
async def cb_resume_campaign(callback: CallbackQuery, bot: Bot, repo: Repository, db_user: User) -> None:
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None or camp.owner_id != db_user.id:
        await callback.answer()
        return
    if not await is_bot_admin_in_chat(bot, camp.target_chat_id):
        await callback.answer(t(db_user.language, "verify_bot_not_admin"), show_alert=True)
        return
    if camp.status in {CampaignStatus.PAUSED.value, CampaignStatus.ADMIN_REMOVED.value}:
        camp.status = CampaignStatus.ACTIVE.value
    await callback.answer(t(db_user.language, "camp_resumed_ok"), show_alert=False)
    await _render_campaign_detail(callback, camp, db_user.language)


@router.callback_query(F.data.startswith("adv:cancel:"))
async def cb_cancel_campaign(callback: CallbackQuery, repo: Repository, db_user: User) -> None:
    cid = int(callback.data.split(":", 2)[2])
    camp = await repo.get_campaign(cid)
    if camp is None or camp.owner_id != db_user.id:
        await callback.answer()
        return
    refund = await repo.cancel_campaign_and_refund(camp, refund=True, new_status=CampaignStatus.CANCELLED)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(db_user.language, "camp_cancelled_refund", campaign_id=camp.id, refund=refund),
            reply_markup=back_main_kb(db_user.language),
            parse_mode="HTML",
        )
