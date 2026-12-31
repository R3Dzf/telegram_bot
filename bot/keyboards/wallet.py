from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from bot.i18n import t


def buy_methods_kb(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_pay_stars"), callback_data="buy:method:stars")],
            [
                InlineKeyboardButton(text=t(lang, "btn_pay_vfcash"), callback_data="buy:method:vodafone_cash"),
                InlineKeyboardButton(text=t(lang, "btn_pay_instapay"), callback_data="buy:method:instapay"),
            ],
            [InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:main")],
        ]
    )


def stars_packages_kb(lang: str, packages: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for pkg in packages:
        label = f"⭐ {pkg['stars']} Stars ➔ {pkg['points']} pts"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"buy:stars:{pkg['id']}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:buy")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def local_packages_kb(lang: str, method: str, packages: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for pkg in packages:
        label = f"💵 {pkg['egp']} EGP ➔ {pkg['points']} pts"
        rows.append([InlineKeyboardButton(text=label, callback_data=f"buy:local:{method}:{pkg['id']}")])
    rows.append([InlineKeyboardButton(text=t(lang, "btn_back_main"), callback_data="menu:buy")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
