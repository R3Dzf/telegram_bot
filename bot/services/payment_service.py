from __future__ import annotations

from typing import Optional

from aiogram import Bot
from aiogram.types import LabeledPrice

from bot.i18n import t
from bot.services.settings_service import SettingsService


async def get_stars_packages(settings_svc: SettingsService) -> list[dict]:
    pkgs = await settings_svc.get_json("stars_packages", fallback=[])
    return [p for p in pkgs if isinstance(p, dict) and "id" in p and "points" in p and "stars" in p]


async def get_local_packages(settings_svc: SettingsService) -> list[dict]:
    pkgs = await settings_svc.get_json("local_packages", fallback=[])
    return [p for p in pkgs if isinstance(p, dict) and "id" in p and "points" in p and "egp" in p]


async def find_stars_package(settings_svc: SettingsService, pkg_id: str) -> Optional[dict]:
    for pkg in await get_stars_packages(settings_svc):
        if str(pkg["id"]) == str(pkg_id):
            return pkg
    return None


async def find_local_package(settings_svc: SettingsService, pkg_id: str) -> Optional[dict]:
    for pkg in await get_local_packages(settings_svc):
        if str(pkg["id"]) == str(pkg_id):
            return pkg
    return None


async def send_stars_invoice(bot: Bot, chat_id: int, lang: str, pkg: dict) -> None:
    """Send native Telegram Stars (XTR) payment invoice."""
    points = int(pkg["points"])
    stars = int(pkg["stars"])
    payload = f"stars:{pkg['id']}:{points}:{stars}"

    await bot.send_invoice(
        chat_id=chat_id,
        title=t(lang, "stars_invoice_title", points=points),
        description=t(lang, "stars_invoice_desc", points=points),
        payload=payload,
        provider_token="",  # Empty string is required for Telegram Stars (XTR)
        currency="XTR",
        prices=[LabeledPrice(label=f"{points} pts", amount=stars)],
    )
