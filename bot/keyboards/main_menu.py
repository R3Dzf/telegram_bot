from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

from bot.i18n import t


def language_selector_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇸🇦 العربية", callback_data="lang:ar"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
                InlineKeyboardButton(text="🇫🇷 Français", callback_data="lang:fr"),
            ]
        ]
    )


def main_menu_kb(lang: str, is_admin: bool = False, mini_app_url: str = "") -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = [
        [InlineKeyboardButton(text=t(lang, "btn_earn"), callback_data="menu:earn")],
        [
            InlineKeyboardButton(text=t(lang, "btn_advertise"), callback_data="menu:advertise"),
            InlineKeyboardButton(text=t(lang, "btn_wallet"), callback_data="menu:wallet"),
        ],
        [
            InlineKeyboardButton(text=t(lang, "btn_daily"), callback_data="menu:daily"),
            InlineKeyboardButton(text=t(lang, "btn_referrals"), callback_data="menu:referrals"),
        ],
        [
            InlineKeyboardButton(text=t(lang, "btn_promo_code"), callback_data="menu:promo"),
            InlineKeyboardButton(text=t(lang, "btn_leaderboard"), callback_data="menu:leaderboard"),
        ],
        [
            InlineKeyboardButton(text=t(lang, "btn_p2p_transfer"), callback_data="menu:p2p"),
            InlineKeyboardButton(text=t(lang, "btn_buy_points"), callback_data="menu:buy"),
        ],
        [InlineKeyboardButton(text=t(lang, "btn_language"), callback_data="menu:language")],
    ]
    if mini_app_url:
        rows.append(
            [InlineKeyboardButton(text=t(lang, "btn_watch_ad"), web_app=WebAppInfo(url=mini_app_url))]
        )
    else:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_watch_ad"), callback_data="menu:watch_ad")])

    if is_admin:
        rows.append([InlineKeyboardButton(text=t(lang, "btn_admin"), callback_data="admin:dashboard")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def back_main_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:main")]]
    )


def cancel_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="fsm:cancel")]]
    )


def force_sub_kb(lang: str, channels: list[str]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for ch in channels:
        if ch.startswith("@"):
            url = f"https://t.me/{ch[1:]}"
            rows.append([InlineKeyboardButton(text=f"📢 {ch}", url=url)])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_check_force_sub"), callback_data="check_force_sub")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
