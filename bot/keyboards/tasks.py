from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.db.models import TaskType
from bot.i18n import t


def task_categories_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "task_type_all"), callback_data="tasks:browse:all:0")],
            [
                InlineKeyboardButton(
                    text=t(lang, "task_type_channel_join"),
                    callback_data=f"tasks:browse:{TaskType.CHANNEL_JOIN.value}:0",
                ),
                InlineKeyboardButton(
                    text=t(lang, "task_type_group_join"),
                    callback_data=f"tasks:browse:{TaskType.GROUP_JOIN.value}:0",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "task_type_reaction"),
                    callback_data=f"tasks:browse:{TaskType.REACTION.value}:0",
                ),
                InlineKeyboardButton(
                    text=t(lang, "task_type_poll_vote"),
                    callback_data=f"tasks:browse:{TaskType.POLL_VOTE.value}:0",
                ),
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "task_type_comment"),
                    callback_data=f"tasks:browse:{TaskType.COMMENT.value}:0",
                ),
                InlineKeyboardButton(
                    text=t(lang, "task_type_boost"),
                    callback_data=f"tasks:browse:{TaskType.BOOST.value}:0",
                ),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_reset_skipped"), callback_data="tasks:reset_skipped")],
            [InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:main")],
        ]
    )


def task_action_kb(
    lang: str,
    campaign_id: int,
    target_url: str,
    category: str,
    offset: int,
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if target_url and target_url.startswith(("http://", "https://", "tg://")):
        rows.append([InlineKeyboardButton(text=t(lang, "btn_open_task"), url=target_url)])
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "btn_verify_task"),
                callback_data=f"tasks:verify:{campaign_id}:{category}:{offset}",
            )
        ]
    )
    rows.append(
        [
            InlineKeyboardButton(
                text=t(lang, "btn_skip_task"),
                callback_data=f"tasks:skip:{campaign_id}:{category}:{offset}",
            ),
            InlineKeyboardButton(
                text=t(lang, "btn_report_task"),
                callback_data=f"tasks:report:{campaign_id}:{category}:{offset}",
            ),
        ]
    )
    rows.append([InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:earn")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def after_verify_kb(lang: str, category: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_next_task"), callback_data=f"tasks:browse:{category}:0")],
            [InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:main")],
        ]
    )


def report_reasons_kb(lang: str, campaign_id: int, category: str, offset: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "report_reason_deleted"),
                    callback_data=f"tasks:report_do:{campaign_id}:deleted:{category}:{offset}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "report_reason_broken"),
                    callback_data=f"tasks:report_do:{campaign_id}:broken:{category}:{offset}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "report_reason_no_admin"),
                    callback_data=f"tasks:report_do:{campaign_id}:no_admin:{category}:{offset}",
                )
            ],
            [
                InlineKeyboardButton(
                    text=t(lang, "report_reason_spam"),
                    callback_data=f"tasks:report_do:{campaign_id}:spam:{category}:{offset}",
                )
            ],
            [InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data=f"tasks:browse:{category}:{offset}")],
        ]
    )
