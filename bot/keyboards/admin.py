from __future__ import annotations

from typing import Sequence

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.db.models import Campaign, User
from bot.i18n import t
from bot.services.settings_service import EDITABLE_SETTING_KEYS


def admin_dashboard_kb(lang: str, pending_topups: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_admin_topups", count=pending_topups),
                    callback_data="admin:topups",
                )
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_admin_users"), callback_data="admin:users"),
                InlineKeyboardButton(text=t(lang, "btn_admin_campaigns"), callback_data="admin:campaigns"),
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_admin_broadcast"), callback_data="admin:broadcast"),
                InlineKeyboardButton(text=t(lang, "btn_admin_settings"), callback_data="admin:settings"),
            ],
            [
                InlineKeyboardButton(text=t(lang, "btn_admin_promos"), callback_data="admin:promos"),
                InlineKeyboardButton(text=t(lang, "btn_admin_backup"), callback_data="admin:backup"),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_admin_refresh"), callback_data="admin:dashboard")],
            [InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:main")],
        ]
    )


def admin_topup_review_kb(lang: str, req_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t(lang, "btn_approve_topup"), callback_data=f"admin:topup_ok:{req_id}"),
                InlineKeyboardButton(text=t(lang, "btn_reject_topup"), callback_data=f"admin:topup_no:{req_id}"),
            ]
        ]
    )


def admin_user_actions_kb(lang: str, target_user: User) -> InlineKeyboardMarkup:
    ban_btn = (
        InlineKeyboardButton(text=t(lang, "btn_admin_unban"), callback_data=f"admin:unban:{target_user.id}")
        if target_user.is_banned or target_user.banned_until
        else InlineKeyboardButton(text=t(lang, "btn_admin_ban"), callback_data=f"admin:ban:{target_user.id}")
    )
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                ban_btn,
                InlineKeyboardButton(
                    text=t(lang, "btn_admin_adjust_pts"),
                    callback_data=f"admin:adjust:{target_user.id}",
                ),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_admin"), callback_data="admin:dashboard")],
        ]
    )


def admin_campaigns_list_kb(lang: str, campaigns: Sequence[Campaign]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for c in campaigns:
        label = f"#{c.id} {c.target_title[:20]} | 🚨{c.reports_count} | {c.completed_count}/{c.target_count}"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"admin:camp:{c.id}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_admin"), callback_data="admin:dashboard")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_campaign_actions_kb(lang: str, campaign_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_admin_stop_refund"),
                    callback_data=f"admin:camp_refund:{campaign_id}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_admin_freeze"),
                    callback_data=f"admin:camp_freeze:{campaign_id}",
                )
            ],
            [InlineKeyboardButton(text=t(lang, "btn_admin_campaigns"), callback_data="admin:campaigns")],
        ]
    )


def admin_settings_kb(lang: str, current_settings: dict[str, str]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for key in EDITABLE_SETTING_KEYS:
        val = current_settings.get(key, "")
        short_val = val if len(val) <= 18 else val[:15] + "..."
        rows.append([InlineKeyboardButton(text=f"{key}: {short_val}", callback_data=f"admin:set:{key}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_admin"), callback_data="admin:dashboard")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
