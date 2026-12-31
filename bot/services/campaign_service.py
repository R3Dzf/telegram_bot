from __future__ import annotations

import re
from typing import Optional


def compute_executor_reward(advertiser_unit_price: int, commission_percent: int) -> int:
    """
    Apply bot spread/commission.
    Example: unit_price=10, commission=20% -> executor gets 8 (bot keeps 2).
    """
    pct = max(0, min(90, commission_percent))
    reward = (advertiser_unit_price * (100 - pct)) // 100
    return max(1, reward)


def compute_campaign_total_cost(
    target_count: int,
    advertiser_unit_price: int,
    is_vip: bool,
    vip_fee: int,
) -> int:
    base = target_count * advertiser_unit_price
    return base + (vip_fee if is_vip else 0)


_POST_LINK_RE = re.compile(r"https?://t\.me/(?:c/\d+|[\w_]+)/(\d+)")


def extract_message_id_from_link(text: str) -> Optional[int]:
    """Extract numeric Telegram message ID from a t.me post URL."""
    if not text:
        return None
    m = _POST_LINK_RE.search(text.strip())
    if m:
        return int(m.group(1))
    return None
