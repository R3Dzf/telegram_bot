from __future__ import annotations

from datetime import timedelta

import pytest

from bot.db.models import (
    CampaignStatus,
    CompletionStatus,
    TaskType,
    TopUpMethod,
    TopUpStatus,
    TransactionType,
    utcnow,
)
from bot.services.anti_cheat import check_task_rate_limit
from bot.services.campaign_service import (
    compute_campaign_total_cost,
    compute_executor_reward,
    extract_message_id_from_link,
)


@pytest.mark.asyncio
async def test_registration_referral_and_daily_bonus(repo, db_session):
    alice, is_new_a = await repo.get_or_create_user(101, "alice", "Alice", default_lang="en")
    assert is_new_a is True
    assert alice.points == 0

    bob, is_new_b = await repo.get_or_create_user(102, "bob", "Bob", default_lang="ar", referrer_id=101)
    assert is_new_b is True
    assert bob.referred_by_id == 101

    # Daily bonus claim
    claimed, remaining = await repo.claim_daily_bonus(bob, bonus_points=15)
    assert claimed is True
    assert remaining is None
    assert bob.points == 15
    assert bob.daily_streak == 1

    # Claiming again within 24h is blocked
    claimed2, remaining2 = await repo.claim_daily_bonus(bob, bonus_points=15)
    assert claimed2 is False
    assert remaining2 is not None and remaining2 > timedelta(hours=23)


@pytest.mark.asyncio
async def test_campaign_lifecycle_completion_referral_and_refund(repo, settings_svc, db_session):
    adv, _ = await repo.get_or_create_user(201, "adv", "Advertiser")
    ref, _ = await repo.get_or_create_user(202, "ref", "Referrer")
    worker, _ = await repo.get_or_create_user(203, "worker", "Worker", referrer_id=202)

    # Give advertiser 1000 points
    await repo.add_points(adv.id, 1000, TransactionType.ADMIN_ADJUST)

    # Link channel
    chat = await repo.upsert_managed_chat(
        chat_id=-100123456,
        owner_id=adv.id,
        title="My Test Channel",
        chat_type="channel",
        username="mytestchannel",
        invite_link="https://t.me/mytestchannel",
    )

    # Commission spread: 20% -> advertiser pays 10, executor gets 8
    reward = compute_executor_reward(10, 20)
    assert reward == 8
    total_cost = compute_campaign_total_cost(target_count=10, advertiser_unit_price=10, is_vip=True, vip_fee=50)
    assert total_cost == 150

    camp = await repo.create_campaign(
        owner_id=adv.id,
        managed_chat_id=chat.id,
        target_chat_id=chat.chat_id,
        target_title=chat.title,
        target_url=chat.invite_link,
        task_type=TaskType.CHANNEL_JOIN,
        target_count=10,
        advertiser_unit_price=10,
        executor_reward=reward,
        is_vip=True,
        vip_fee=50,
    )
    assert adv.points == 850
    assert camp.remaining_budget == 100

    # Worker sees the task
    avail = await repo.list_available_tasks(worker.id, task_type="all", limit=5)
    assert len(avail) == 1
    assert avail[0].id == camp.id

    # Worker completes the task -> gets 8 pts; referrer gets 30 first-task bonus + 10% (0 -> test 25% = 2 pts)
    res = await repo.complete_task(
        user_id=worker.id,
        campaign=camp,
        early_leave_days=5,
        referral_first_task_bonus=30,
        referral_percent=25,
    )
    assert res["ok"] is True
    assert res["reward"] == 8
    assert worker.points == 8
    assert ref.points == 32  # 30 first-task bonus + 2 (25% of 8)
    assert camp.completed_count == 1
    assert camp.remaining_budget == 90

    # Duplicate completion is prevented
    res_dup = await repo.complete_task(
        user_id=worker.id,
        campaign=camp,
        early_leave_days=5,
        referral_first_task_bonus=30,
        referral_percent=25,
    )
    assert res_dup["ok"] is False
    assert res_dup["reason"] == "already_completed"

    # Advertiser cancels remaining 9 units -> automatic refund of 90 pts
    refund = await repo.cancel_campaign_and_refund(camp, refund=True)
    assert refund == 90
    assert camp.status == CampaignStatus.CANCELLED.value
    assert adv.points == 940  # 850 + 90


@pytest.mark.asyncio
async def test_rate_limit_early_leave_penalty_and_admin_removal(repo, settings_svc, db_session):
    adv, _ = await repo.get_or_create_user(301, "adv3", "Adv3")
    worker, _ = await repo.get_or_create_user(302, "w3", "Worker3")
    await repo.add_points(adv.id, 1000, TransactionType.ADMIN_ADJUST)

    await settings_svc.set_value("max_tasks_per_minute", "1")

    camp = await repo.create_campaign(
        owner_id=adv.id,
        managed_chat_id=None,
        target_chat_id=-100999,
        target_title="Protected Channel",
        target_url="https://t.me/protected",
        task_type=TaskType.CHANNEL_JOIN,
        target_count=5,
        advertiser_unit_price=10,
        executor_reward=8,
    )

    allowed, _, _ = await check_task_rate_limit(repo, settings_svc, worker.id)
    assert allowed is True

    await repo.complete_task(worker.id, camp, early_leave_days=5, referral_first_task_bonus=0, referral_percent=0)

    # Now per-minute limit (1) is hit
    allowed2, limit_type, limit_val = await check_task_rate_limit(repo, settings_svc, worker.id)
    assert allowed2 is False
    assert limit_type == "minute"
    assert limit_val == 1

    # Early leave check picks up completion and applies penalty + temp ban at 1 warning
    due = await repo.get_completions_due_for_leave_check(batch_limit=10)
    assert len(due) == 1
    completion, c_obj = due[0]
    penalized_user, was_banned = await repo.apply_early_leave_penalty(
        completion=completion,
        campaign=c_obj,
        max_warnings_before_ban=1,
        temp_ban_hours=24,
    )
    assert completion.status == CompletionStatus.PENALIZED.value
    assert penalized_user.points == 0
    assert penalized_user.deducted_points == 8
    assert penalized_user.warnings_count == 1
    assert was_banned is True
    assert penalized_user.banned_until is not None and penalized_user.banned_until > utcnow()

    # Bot removed from admin pauses active campaigns automatically
    affected = await repo.mark_chat_admin_removed(-100999)
    assert len(affected) == 1
    assert affected[0].status == CampaignStatus.ADMIN_REMOVED.value


@pytest.mark.asyncio
async def test_topup_approval_signals_and_admin_stats(repo, db_session):
    user, _ = await repo.get_or_create_user(401, "buyer", "Buyer")
    req = await repo.create_topup_request(
        user_id=user.id,
        method=TopUpMethod.VODAFONE_CASH,
        points_amount=500,
        price_label="50 EGP",
        price_numeric=50,
        receipt_file_id="file_abc",
        status=TopUpStatus.PENDING,
    )
    approved = await repo.approve_topup(req.id, reviewer_id=999)
    assert approved is not None
    assert user.points == 500

    # Passive signals for reaction / poll / comment / boost
    await repo.record_action_signal(user.id, TaskType.REACTION.value, chat_id=-10055, message_id=77)
    assert await repo.has_action_signal(user.id, TaskType.REACTION.value, chat_id=-10055, message_id=77) is True
    assert await repo.has_action_signal(user.id, TaskType.REACTION.value, chat_id=-10055, message_id=78) is False

    # Link parser
    assert extract_message_id_from_link("https://t.me/mychannel/456") == 456
    assert extract_message_id_from_link("https://t.me/c/123456789/99") == 99

    # Admin stats
    stats = await repo.get_admin_stats()
    assert stats["total_users"] == 1
    assert stats["points_in_circulation"] == 500
    assert stats["local_sales"] == 50


@pytest.mark.asyncio
async def test_promo_codes_p2p_tiers_leaderboard_and_reset_skipped(repo, db_session):
    u1, _ = await repo.get_or_create_user(501, "sender", "Sender", default_lang="ar")
    u2, _ = await repo.get_or_create_user(502, "receiver", "Receiver", default_lang="fr", referrer_id=501)

    # Promo code creation & redemption
    promo = await repo.create_promo_code("WELCOME50", points_reward=50, max_uses=1, created_by=999)
    assert promo.code == "WELCOME50"

    r1 = await repo.redeem_promo_code(u1.id, "welcome50")
    assert r1["ok"] is True
    assert r1["reward"] == 50
    assert u1.points == 50

    # Duplicate / exhausted promo rejected
    r_dup = await repo.redeem_promo_code(u1.id, "WELCOME50")
    assert r_dup["ok"] is False
    r_exh = await repo.redeem_promo_code(u2.id, "WELCOME50")
    assert r_exh["ok"] is False

    # P2P transfer with 10% fee
    await repo.add_points(u1.id, 100, TransactionType.ADMIN_ADJUST)  # u1 now has 150
    p2p = await repo.transfer_points_p2p(
        sender_id=u1.id,
        recipient_id=u2.id,
        amount=100,
        fee_percent=10,
        min_amount=20,
    )
    assert p2p["ok"] is True
    assert p2p["fee"] == 10
    assert p2p["received"] == 90
    assert u1.points == 50
    assert u2.points == 90

    # Tiers calculation
    assert repo.compute_tier_info(0)["tier"] == "bronze"
    assert repo.compute_tier_info(25)["tier"] == "silver"
    assert repo.compute_tier_info(100)["tier"] == "gold"
    assert repo.compute_tier_info(250)["tier"] == "diamond"

    # Leaderboard queries
    earners = await repo.get_leaderboard_top_earners(limit=5)
    assert len(earners) == 2
    assert earners[0].id == u1.id

    referrers = await repo.get_leaderboard_top_referrers(limit=5)
    assert len(referrers) == 1
    assert referrers[0][0].id == u1.id and referrers[0][1] == 1

    # Skip and reset skipped + 100% campaign completion alert
    camp = await repo.create_campaign(
        owner_id=u1.id,
        managed_chat_id=None,
        target_chat_id=-100777,
        target_title="One Shot Channel",
        target_url="https://t.me/oneshot",
        task_type=TaskType.CHANNEL_JOIN,
        target_count=1,
        advertiser_unit_price=10,
        executor_reward=8,
    )
    await repo.skip_task(u2.id, camp.id)
    assert len(await repo.list_available_tasks(u2.id)) == 0

    restored = await repo.clear_skipped_tasks(u2.id)
    assert restored == 1
    assert len(await repo.list_available_tasks(u2.id)) == 1

    done = await repo.complete_task(u2.id, camp, early_leave_days=3, referral_first_task_bonus=0, referral_percent=0)
    assert done["ok"] is True
    assert done["owner_completed_notify"] is not None
    assert done["owner_completed_notify"]["campaign_id"] == camp.id
    assert camp.status == CampaignStatus.COMPLETED.value


def test_neon_database_url_normalization():
    from bot.db.engine import normalize_database_url

    raw = "postgresql://user:pass@ep-cool-123.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"
    url, connect_args = normalize_database_url(raw)
    assert url == "postgresql+asyncpg://user:pass@ep-cool-123.us-east-2.aws.neon.tech/neondb"
    assert connect_args == {"ssl": "require"}
