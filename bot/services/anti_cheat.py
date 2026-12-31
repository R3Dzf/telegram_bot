from __future__ import annotations

from typing import Optional, Tuple

from bot.db.repository import Repository
from bot.services.settings_service import SettingsService


async def check_task_rate_limit(
    repo: Repository,
    settings_svc: SettingsService,
    user_id: int,
) -> Tuple[bool, Optional[str], int]:
    """
    Returns (allowed, limit_type, limit_value).
    limit_type is None if allowed, or 'minute' / 'hour'.
    """
    max_per_min = await settings_svc.get_int("max_tasks_per_minute", default=5)
    if max_per_min > 0:
        recent_min = await repo.count_recent_completions(user_id, window_seconds=60)
        if recent_min >= max_per_min:
            return False, "minute", max_per_min

    max_per_hour = await settings_svc.get_int("max_tasks_per_hour", default=60)
    if max_per_hour > 0:
        recent_hour = await repo.count_recent_completions(user_id, window_seconds=3600)
        if recent_hour >= max_per_hour:
            return False, "hour", max_per_hour

    return True, None, 0
