from __future__ import annotations

from typing import Sequence

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.db.models import Campaign, CampaignStatus, ManagedChat, TaskType
from bot.i18n import t


def advertiser_menu_kb(lang: str, bot_username: str) -> InlineKeyboardMarkup:
    # Two-tap deep links adding the bot with minimal required admin permissions
    add_channel_url = f"https://t.me/{bot_username}?startchannel=true&admin=invite_users"
    add_group_url = f"https://t.me/{bot_username}?startgroup=true&admin=invite_users"
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_link_channel"), url=add_channel_url),
                InlineKeyboardButton(text=t(lang, "btn_link_group"), url=add_group_url),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_create_campaign"), callback_data="adv:create")],
            [
                InlineKeyboardButton(text=t(lang, "btn_my_campaigns"), callback_data="adv:campaigns"),
                InlineKeyboardButton(text=t(lang, "btn_my_chats"), callback_data="adv:chats"),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:main")],
        ]
    )


def choose_chat_kb(lang: str, chats: Sequence[ManagedChat]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for ch in chats:
        icon = "📢" if ch.chat_type == "channel" else "👥"
        rows.append([InlineKeyboardButton(text=f"{icon} {ch.title[:40]}", callback_data=f"adv:chat:{ch.id}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def choose_task_type_kb(lang: str, chat_type: str) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if chat_type == "channel":
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_channel_join"), callback_data=f"adv:type:{TaskType.CHANNEL_JOIN.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_reaction"), callback_data=f"adv:type:{TaskType.REACTION.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_poll_vote"), callback_data=f"adv:type:{TaskType.POLL_VOTE.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_boost"), callback_data=f"adv:type:{TaskType.BOOST.value}")])
    else:
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_group_join"), callback_data=f"adv:type:{TaskType.GROUP_JOIN.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_comment"), callback_data=f"adv:type:{TaskType.COMMENT.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_reaction"), callback_data=f"adv:type:{TaskType.REACTION.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_poll_vote"), callback_data=f"adv:type:{TaskType.POLL_VOTE.value}")])
        rows.append([InlineKeyboardButton(text=t(lang, "task_type_boost"), callback_data=f"adv:type:{TaskType.BOOST.value}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def choose_vip_kb(lang: str, vip_fee: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_vip_yes", vip_fee=vip_fee), callback_data="adv:vip:1")],
            [InlineKeyboardButton(text=t(lang, "btn_vip_no"), callback_data="adv:vip:0")],
            [InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")],
        ]
    )


def confirm_campaign_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_confirm_launch"), callback_data="adv:confirm:yes")],
            [InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")],
        ]
    )


def my_campaigns_list_kb(lang: str, campaigns: Sequence[Campaign]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    status_icons = {
        CampaignStatus.ACTIVE.value: "🟢",
        CampaignStatus.PAUSED.value: "🟡",
        CampaignStatus.COMPLETED.value: "✅",
        CampaignStatus.CANCELLED.value: "❌",
        CampaignStatus.ADMIN_REMOVED.value: "⚠️",
        CampaignStatus.FROZEN.value: "🧊",
    }
    for c in campaigns:
        icon = status_icons.get(c.status, "•")
        vip = "⭐" if c.is_vip else ""
        label = f"{icon}{vip} #{c.id} {c.target_title[:22]} ({c.completed_count}/{c.target_count})"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"adv:camp:{c.id}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:advertise")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def manage_campaign_kb(lang: str, campaign: Campaign) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if campaign.status == CampaignStatus.ACTIVE.value:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_pause_camp"), callback_data=f"adv:pause:{campaign.id}")])
    elif campaign.status in {CampaignStatus.PAUSED.value, CampaignStatus.ADMIN_REMOVED.value}:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_resume_camp"), callback_data=f"adv:resume:{campaign.id}")])

    if campaign.status in {
        CampaignStatus.ACTIVE.value,
        CampaignStatus.PAUSED.value,
        CampaignStatus.ADMIN_REMOVED.value,
    }:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_cancel_camp"), callback_data=f"adv:cancel:{campaign.id}")])

    rows.append([InlineKeyboardButton(text=t(lang, "btn_my_campaigns"), callback_data="adv:campaigns")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
