from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db.models import BotSetting, TaskType

# Default dynamic settings editable live from the in-bot Admin Panel
DEFAULT_BOT_SETTINGS: dict[str, str] = {
    "commission_percent": "20",          # Bot spread: advertiser pays 10, executor gets 8
    "daily_bonus_points": "15",          # Daily check-in bonus
    "referral_first_task_bonus": "30",   # One-time reward when referred user completes 1st task
    "referral_percent": "5",             # Ongoing % share of referred user's task earnings
    "vip_priority_fee": "100",           # Extra points to pin campaign at top of list
    "min_campaign_count": "10",          # Minimum target count per campaign
    "max_campaign_count": "50000",       # Maximum target count per campaign
    "min_price_channel_join": "10",
    "min_price_group_join": "10",
    "min_price_reaction": "5",
    "min_price_poll_vote": "6",
    "min_price_comment": "12",
    "min_price_boost": "50",
    "early_leave_days": "5",             # Retention check period in days (e.g. 3 or 7)
    "max_warnings_before_ban": "3",      # Warnings before temporary ban
    "temp_ban_hours": "48",              # Temp ban duration in hours
    "max_tasks_per_minute": "5",         # Anti-cheat rate limit per minute
    "max_tasks_per_hour": "60",          # Anti-cheat rate limit per hour
    "vodafone_cash_number": "01000000000",
    "instapay_address": "yourname@instapay",
    "stars_packages": json.dumps(
        [
            {"id": "s1", "points": 250, "stars": 25},
            {"id": "s2", "points": 600, "stars": 50},
            {"id": "s3", "points": 1500, "stars": 100},
            {"id": "s4", "points": 4000, "stars": 250},
        ]
    ),
    "local_packages": json.dumps(
        [
            {"id": "l1", "points": 500, "egp": 50},
            {"id": "l2", "points": 1200, "egp": 100},
            {"id": "l3", "points": 3200, "egp": 250},
            {"id": "l4", "points": 7000, "egp": 500},
        ]
    ),
    "force_sub_channels": "",            # Comma-separated @channel or chat_id (e.g. @mychannel)
    "ad_reward_points": "10",            # Optional Adsgram Mini App reward
    "p2p_fee_percent": "5",              # Fee % on user-to-user point transfers
    "p2p_min_amount": "20",              # Minimum points per P2P transfer
}

EDITABLE_SETTING_KEYS: list[str] = [
    "commission_percent",
    "daily_bonus_points",
    "referral_first_task_bonus",
    "referral_percent",
    "vip_priority_fee",
    "early_leave_days",
    "max_warnings_before_ban",
    "temp_ban_hours",
    "max_tasks_per_minute",
    "max_tasks_per_hour",
    "p2p_fee_percent",
    "p2p_min_amount",
    "vodafone_cash_number",
    "instapay_address",
    "force_sub_channels",
    "ad_reward_points",
    "stars_packages",
    "local_packages",
]


class SettingsService:
    """Reads and writes dynamic bot configuration stored in SQL."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_all(self) -> dict[str, str]:
        result = dict(DEFAULT_BOT_SETTINGS)
        rows = (await self.session.execute(select(BotSetting))).scalars().all()
        for row in rows:
            result[row.key] = row.value
        return result

    async def get_str(self, key: str) -> str:
        row = await self.session.get(BotSetting, key)
        if row is not None:
            return row.value
        return DEFAULT_BOT_SETTINGS.get(key, "")

    async def get_int(self, key: str, default: int = 0) -> int:
        raw = await self.get_str(key)
        try:
            return int(raw)
        except (TypeError, ValueError):
            return default

    async def get_json(self, key: str, fallback: Any = None) -> Any:
        raw = await self.get_str(key)
        try:
            return json.loads(raw)
        except (TypeError, ValueError):
            return fallback if fallback is not None else []

    async def set_value(self, key: str, value: str) -> None:
        row = await self.session.get(BotSetting, key)
        if row is None:
            self.session.add(BotSetting(key=key, value=value))
        else:
            row.value = value
        await self.session.flush()

    async def get_min_price_for_task(self, task_type: TaskType) -> int:
        return await self.get_int(f"min_price_{task_type.value}", default=10)

    async def get_force_sub_channels(self) -> list[str]:
        raw = await self.get_str("force_sub_channels")
        return [ch.strip() for ch in raw.split(",") if ch.strip()]
