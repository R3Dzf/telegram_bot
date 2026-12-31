from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional, Sequence

from sqlalchemy import and_, case, delete, desc, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from bot.db.models import (
    Campaign,
    CampaignStatus,
    CompletionStatus,
    ManagedChat,
    PointTransaction,
    PromoCode,
    PromoRedemption,
    TaskActionSignal,
    TaskCompletion,
    TaskReport,
    TaskSkip,
    TaskType,
    TopUpMethod,
    TopUpRequest,
    TopUpStatus,
    TransactionType,
    User,
    utcnow,
)


def _as_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class Repository:
    """High-level transactional data access layer."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # ─────────────────────────── Users & Referrals ───────────────────────────

    async def get_user(self, user_id: int) -> Optional[User]:
        return await self.session.get(User, user_id)

    async def get_user_by_username(self, username: str) -> Optional[User]:
        clean = username.lstrip("@").strip().lower()
        stmt = select(User).where(func.lower(User.username) == clean)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()

    async def get_or_create_user(
        self,
        user_id: int,
        username: Optional[str],
        full_name: str,
        default_lang: str = "ar",
        referrer_id: Optional[int] = None,
    ) -> tuple[User, bool]:
        user = await self.session.get(User, user_id)
        now = utcnow()
        if user is not None:
            changed = False
            if user.username != username:
                user.username = username
                changed = True
            if full_name and user.full_name != full_name:
                user.full_name = full_name
                changed = True
            user.last_active_at = now
            if changed:
                await self.session.flush()
            return user, False

        valid_referrer_id: Optional[int] = None
        if referrer_id and referrer_id != user_id:
            ref_user = await self.session.get(User, referrer_id)
            if ref_user is not None:
                valid_referrer_id = ref_user.id

        user = User(
            id=user_id,
            username=username,
            full_name=full_name or str(user_id),
            language=default_lang,
            language_selected=False,
            referred_by_id=valid_referrer_id,
            last_active_at=now,
            created_at=now,
        )
        try:
            async with self.session.begin_nested():
                self.session.add(user)
                await self.session.flush()
            return user, True
        except IntegrityError:
            existing = await self.session.get(User, user_id)
            if existing is not None:
                existing.last_active_at = now
                return existing, False
            raise

    async def set_user_language(self, user: User, lang: str) -> None:
        user.language = lang
        user.language_selected = True
        await self.session.flush()

    async def add_points(
        self,
        user_id: int,
        amount: int,
        tx_type: TransactionType,
        description: str = "",
        reference_id: Optional[str] = None,
        count_as_deducted: bool = False,
    ) -> User:
        user = await self.session.get(User, user_id)
        if user is None:
            raise ValueError(f"User {user_id} not found")

        user.points += amount
        if amount > 0:
            user.total_earned += amount
        elif amount < 0:
            if count_as_deducted:
                user.deducted_points += abs(amount)
            else:
                user.total_spent += abs(amount)

        tx = PointTransaction(
            user_id=user_id,
            amount=amount,
            tx_type=tx_type.value,
            description=description[:255],
            reference_id=reference_id,
            created_at=utcnow(),
        )
        self.session.add(tx)
        await self.session.flush()
        return user

    async def claim_daily_bonus(self, user: User, bonus_points: int) -> tuple[bool, Optional[timedelta]]:
        now = utcnow()
        last = _as_utc(user.last_daily_bonus_at)
        if last is not None:
            elapsed = now - last
            if elapsed < timedelta(hours=24):
                return False, timedelta(hours=24) - elapsed
            if elapsed <= timedelta(hours=48):
                user.daily_streak += 1
            else:
                user.daily_streak = 1
        else:
            user.daily_streak = 1

        user.last_daily_bonus_at = now
        await self.add_points(
            user.id,
            bonus_points,
            TransactionType.DAILY_BONUS,
            description=f"Daily bonus (streak {user.daily_streak})",
        )
        return True, None

    async def get_recent_transactions(self, user_id: int, limit: int = 10) -> Sequence[PointTransaction]:
        stmt = (
            select(PointTransaction)
            .where(PointTransaction.user_id == user_id)
            .order_by(desc(PointTransaction.created_at), desc(PointTransaction.id))
            .limit(limit)
        )
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def get_referral_stats(self, user_id: int) -> dict[str, int]:
        total_stmt = select(func.count(User.id)).where(User.referred_by_id == user_id)
        active_stmt = select(func.count(User.id)).where(
            and_(User.referred_by_id == user_id, User.referral_rewarded.is_(True))
        )
        earned_stmt = select(func.coalesce(func.sum(PointTransaction.amount), 0)).where(
            and_(
                PointTransaction.user_id == user_id,
                PointTransaction.tx_type.in_(
                    [TransactionType.REFERRAL_BONUS.value, TransactionType.REFERRAL_COMMISSION.value]
                ),
            )
        )
        total = (await self.session.execute(total_stmt)).scalar_one()
        active = (await self.session.execute(active_stmt)).scalar_one()
        earned = (await self.session.execute(earned_stmt)).scalar_one()
        return {"total": int(total), "active": int(active), "earned": int(earned)}

    # ─────────────────────────── Managed Chats ───────────────────────────

    async def upsert_managed_chat(
        self,
        chat_id: int,
        owner_id: int,
        title: str,
        chat_type: str,
        username: Optional[str],
        invite_link: Optional[str],
        bot_is_admin: bool = True,
    ) -> ManagedChat:
        stmt = select(ManagedChat).where(ManagedChat.chat_id == chat_id)
        chat = (await self.session.execute(stmt)).scalar_one_or_none()
        if chat is None:
            chat = ManagedChat(
                chat_id=chat_id,
                owner_id=owner_id,
                title=title[:255],
                chat_type=chat_type,
                username=username,
                invite_link=invite_link,
                bot_is_admin=bot_is_admin,
            )
            self.session.add(chat)
        else:
            chat.owner_id = owner_id
            chat.title = title[:255]
            chat.chat_type = chat_type
            chat.username = username
            if invite_link:
                chat.invite_link = invite_link
            chat.bot_is_admin = bot_is_admin
            chat.updated_at = utcnow()
        await self.session.flush()
        return chat

    async def get_managed_chat_by_chat_id(self, chat_id: int) -> Optional[ManagedChat]:
        stmt = select(ManagedChat).where(ManagedChat.chat_id == chat_id)
        return (await self.session.execute(stmt)).scalar_one_or_none()

    async def get_managed_chat(self, managed_chat_id: int) -> Optional[ManagedChat]:
        return await self.session.get(ManagedChat, managed_chat_id)

    async def list_user_managed_chats(self, owner_id: int, only_admin: bool = True) -> Sequence[ManagedChat]:
        conds = [ManagedChat.owner_id == owner_id]
        if only_admin:
            conds.append(ManagedChat.bot_is_admin.is_(True))
        stmt = select(ManagedChat).where(and_(*conds)).order_by(desc(ManagedChat.updated_at))
        return (await self.session.execute(stmt)).scalars().all()

    async def mark_chat_admin_removed(self, chat_id: int) -> list[Campaign]:
        chat = await self.get_managed_chat_by_chat_id(chat_id)
        if chat is not None:
            chat.bot_is_admin = False
            chat.updated_at = utcnow()

        stmt = select(Campaign).where(
            and_(
                Campaign.target_chat_id == chat_id,
                Campaign.status == CampaignStatus.ACTIVE.value,
            )
        )
        campaigns = list((await self.session.execute(stmt)).scalars().all())
        for camp in campaigns:
            camp.status = CampaignStatus.ADMIN_REMOVED.value
            camp.updated_at = utcnow()
        await self.session.flush()
        return campaigns

    # ─────────────────────────── Campaigns & Tasks ───────────────────────────

    async def create_campaign(
        self,
        owner_id: int,
        managed_chat_id: Optional[int],
        target_chat_id: int,
        target_title: str,
        target_url: str,
        task_type: TaskType,
        target_count: int,
        advertiser_unit_price: int,
        executor_reward: int,
        is_vip: bool = False,
        vip_fee: int = 0,
        target_message_id: Optional[int] = None,
        target_poll_id: Optional[str] = None,
    ) -> Campaign:
        user = await self.session.get(User, owner_id)
        if user is None:
            raise ValueError("Owner not found")

        base_cost = target_count * advertiser_unit_price
        total_cost = base_cost + (vip_fee if is_vip else 0)
        if user.points < total_cost:
            raise ValueError("INSUFFICIENT_POINTS")

        campaign = Campaign(
            owner_id=owner_id,
            managed_chat_id=managed_chat_id,
            target_chat_id=target_chat_id,
            target_title=target_title[:255],
            target_url=target_url[:512],
            target_message_id=target_message_id,
            target_poll_id=target_poll_id,
            task_type=task_type.value,
            target_count=target_count,
            completed_count=0,
            advertiser_unit_price=advertiser_unit_price,
            executor_reward=executor_reward,
            total_cost=total_cost,
            remaining_budget=base_cost,
            is_vip=is_vip,
            vip_fee_paid=vip_fee if is_vip else 0,
            status=CampaignStatus.ACTIVE.value,
        )
        self.session.add(campaign)
        await self.session.flush()

        await self.add_points(
            owner_id,
            -base_cost,
            TransactionType.CAMPAIGN_CREATE,
            description=f"Campaign #{campaign.id} ({task_type.value} x{target_count})",
            reference_id=str(campaign.id),
        )
        if is_vip and vip_fee > 0:
            await self.add_points(
                owner_id,
                -vip_fee,
                TransactionType.CAMPAIGN_VIP,
                description=f"VIP priority for campaign #{campaign.id}",
                reference_id=str(campaign.id),
            )
        return campaign

    async def get_campaign(self, campaign_id: int) -> Optional[Campaign]:
        return await self.session.get(Campaign, campaign_id)

    async def list_user_campaigns(self, owner_id: int, limit: int = 20) -> Sequence[Campaign]:
        stmt = (
            select(Campaign)
            .where(Campaign.owner_id == owner_id)
            .order_by(desc(Campaign.created_at), desc(Campaign.id))
            .limit(limit)
        )
        return (await self.session.execute(stmt)).scalars().all()

    async def list_available_tasks(
        self,
        user_id: int,
        task_type: Optional[str] = None,
        offset: int = 0,
        limit: int = 1,
    ) -> Sequence[Campaign]:
        completed_subq = select(TaskCompletion.campaign_id).where(TaskCompletion.user_id == user_id)
        skipped_subq = select(TaskSkip.campaign_id).where(TaskSkip.user_id == user_id)
        reported_subq = select(TaskReport.campaign_id).where(TaskReport.user_id == user_id)

        conds = [
            Campaign.status == CampaignStatus.ACTIVE.value,
            Campaign.owner_id != user_id,
            Campaign.completed_count < Campaign.target_count,
            Campaign.id.notin_(completed_subq),
            Campaign.id.notin_(skipped_subq),
            Campaign.id.notin_(reported_subq),
        ]
        if task_type and task_type != "all":
            conds.append(Campaign.task_type == task_type)

        stmt = (
            select(Campaign)
            .where(and_(*conds))
            .order_by(desc(Campaign.is_vip), desc(Campaign.executor_reward), Campaign.created_at)
            .offset(offset)
            .limit(limit)
        )
        return (await self.session.execute(stmt)).scalars().all()

    async def count_available_tasks(self, user_id: int, task_type: Optional[str] = None) -> int:
        completed_subq = select(TaskCompletion.campaign_id).where(TaskCompletion.user_id == user_id)
        skipped_subq = select(TaskSkip.campaign_id).where(TaskSkip.user_id == user_id)
        reported_subq = select(TaskReport.campaign_id).where(TaskReport.user_id == user_id)

        conds = [
            Campaign.status == CampaignStatus.ACTIVE.value,
            Campaign.owner_id != user_id,
            Campaign.completed_count < Campaign.target_count,
            Campaign.id.notin_(completed_subq),
            Campaign.id.notin_(skipped_subq),
            Campaign.id.notin_(reported_subq),
        ]
        if task_type and task_type != "all":
            conds.append(Campaign.task_type == task_type)

        stmt = select(func.count(Campaign.id)).where(and_(*conds))
        return int((await self.session.execute(stmt)).scalar_one())

    async def has_completed_campaign(self, user_id: int, campaign_id: int) -> bool:
        stmt = select(TaskCompletion.id).where(
            and_(TaskCompletion.user_id == user_id, TaskCompletion.campaign_id == campaign_id)
        )
        return (await self.session.execute(stmt)).scalar_one_or_none() is not None

    async def complete_task(
        self,
        user_id: int,
        campaign: Campaign,
        early_leave_days: int,
        referral_first_task_bonus: int,
        referral_percent: int,
    ) -> dict:
        """Atomically record task completion, credit executor, and pay referral rewards."""
        if campaign.status != CampaignStatus.ACTIVE.value or campaign.completed_count >= campaign.target_count:
            return {"ok": False, "reason": "campaign_inactive"}

        now = utcnow()
        needs_leave_check = campaign.task_type in {
            TaskType.CHANNEL_JOIN.value,
            TaskType.GROUP_JOIN.value,
            TaskType.BOOST.value,
        }
        check_until = now + timedelta(days=early_leave_days) if needs_leave_check and early_leave_days > 0 else None

        try:
            async with self.session.begin_nested():
                completion = TaskCompletion(
                    user_id=user_id,
                    campaign_id=campaign.id,
                    reward_points=campaign.executor_reward,
                    status=CompletionStatus.VERIFIED.value,
                    completed_at=now,
                    check_until=check_until,
                )
                self.session.add(completion)
                await self.session.flush()
        except IntegrityError:
            return {"ok": False, "reason": "already_completed"}

        campaign.completed_count += 1
        campaign.remaining_budget = max(0, campaign.remaining_budget - campaign.advertiser_unit_price)
        campaign_just_completed = False
        if campaign.completed_count >= campaign.target_count:
            campaign.status = CampaignStatus.COMPLETED.value
            campaign_just_completed = True
        campaign.updated_at = now

        user = await self.add_points(
            user_id,
            campaign.executor_reward,
            TransactionType.TASK_REWARD,
            description=f"Task #{campaign.id} ({campaign.task_type})",
            reference_id=str(campaign.id),
        )

        # Referral rewards
        referrer_notify: Optional[dict] = None
        if user.referred_by_id:
            ref_id = user.referred_by_id
            bonus_paid = 0
            commission_paid = 0

            if not user.referral_rewarded and referral_first_task_bonus > 0:
                user.referral_rewarded = True
                bonus_paid = referral_first_task_bonus
                await self.add_points(
                    ref_id,
                    bonus_paid,
                    TransactionType.REFERRAL_BONUS,
                    description=f"Referral first-task bonus from user {user.id}",
                    reference_id=str(user.id),
                )

            if referral_percent > 0:
                commission_paid = (campaign.executor_reward * referral_percent) // 100
                if commission_paid > 0:
                    await self.add_points(
                        ref_id,
                        commission_paid,
                        TransactionType.REFERRAL_COMMISSION,
                        description=f"Referral commission ({referral_percent}%) from user {user.id}",
                        reference_id=str(campaign.id),
                    )

            if bonus_paid > 0 or commission_paid > 0:
                ref_user = await self.session.get(User, ref_id)
                if ref_user:
                    referrer_notify = {
                        "referrer_id": ref_id,
                        "referrer_lang": ref_user.language,
                        "bonus": bonus_paid,
                        "commission": commission_paid,
                    }

        owner_completed_notify: Optional[dict] = None
        if campaign_just_completed:
            owner = await self.session.get(User, campaign.owner_id)
            if owner:
                owner_completed_notify = {
                    "owner_id": owner.id,
                    "owner_lang": owner.language,
                    "campaign_id": campaign.id,
                    "title": campaign.target_title,
                    "target_count": campaign.target_count,
                }

        await self.session.flush()
        return {
            "ok": True,
            "reward": campaign.executor_reward,
            "new_balance": user.points,
            "referrer_notify": referrer_notify,
            "owner_completed_notify": owner_completed_notify,
        }

    async def skip_task(self, user_id: int, campaign_id: int) -> None:
        exists = (
            await self.session.execute(
                select(TaskSkip.id).where(and_(TaskSkip.user_id == user_id, TaskSkip.campaign_id == campaign_id))
            )
        ).scalar_one_or_none()
        if exists is None:
            self.session.add(TaskSkip(user_id=user_id, campaign_id=campaign_id))
            await self.session.flush()

    async def report_task(self, user_id: int, campaign_id: int, reason: str) -> Optional[Campaign]:
        exists = (
            await self.session.execute(
                select(TaskReport.id).where(
                    and_(TaskReport.user_id == user_id, TaskReport.campaign_id == campaign_id)
                )
            )
        ).scalar_one_or_none()
        camp = await self.session.get(Campaign, campaign_id)
        if exists is None and camp is not None:
            self.session.add(TaskReport(user_id=user_id, campaign_id=campaign_id, reason=reason[:64]))
            camp.reports_count += 1
            await self.session.flush()
        return camp

    async def cancel_campaign_and_refund(
        self,
        campaign: Campaign,
        refund: bool = True,
        new_status: CampaignStatus = CampaignStatus.CANCELLED,
    ) -> int:
        if campaign.status in {CampaignStatus.CANCELLED.value, CampaignStatus.COMPLETED.value, CampaignStatus.FROZEN.value}:
            return 0
        remaining_units = max(0, campaign.target_count - campaign.completed_count)
        refund_amount = remaining_units * campaign.advertiser_unit_price if refund else 0
        campaign.status = new_status.value
        campaign.remaining_budget = 0
        campaign.updated_at = utcnow()
        if refund_amount > 0:
            await self.add_points(
                campaign.owner_id,
                refund_amount,
                TransactionType.CAMPAIGN_REFUND,
                description=f"Refund for campaign #{campaign.id} ({remaining_units} remaining)",
                reference_id=str(campaign.id),
            )
        await self.session.flush()
        return refund_amount

    # ─────────────────────────── Passive Action Signals ───────────────────────────

    async def record_action_signal(
        self,
        user_id: int,
        action_type: str,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        poll_id: Optional[str] = None,
    ) -> None:
        self.session.add(
            TaskActionSignal(
                user_id=user_id,
                action_type=action_type,
                chat_id=chat_id,
                message_id=message_id,
                poll_id=poll_id,
            )
        )
        await self.session.flush()

    async def has_action_signal(
        self,
        user_id: int,
        action_type: str,
        chat_id: Optional[int] = None,
        message_id: Optional[int] = None,
        poll_id: Optional[str] = None,
    ) -> bool:
        conds = [
            TaskActionSignal.user_id == user_id,
            TaskActionSignal.action_type == action_type,
        ]
        if chat_id is not None:
            conds.append(TaskActionSignal.chat_id == chat_id)
        if message_id is not None:
            conds.append(TaskActionSignal.message_id == message_id)
        if poll_id is not None:
            conds.append(TaskActionSignal.poll_id == poll_id)
        stmt = select(TaskActionSignal.id).where(and_(*conds)).limit(1)
        return (await self.session.execute(stmt)).scalar_one_or_none() is not None

    # ─────────────────────────── Anti-Cheat & Early Leave ───────────────────────────

    async def count_recent_completions(self, user_id: int, window_seconds: int) -> int:
        since = utcnow() - timedelta(seconds=window_seconds)
        stmt = select(func.count(TaskCompletion.id)).where(
            and_(TaskCompletion.user_id == user_id, TaskCompletion.completed_at >= since)
        )
        return int((await self.session.execute(stmt)).scalar_one())

    async def get_completions_due_for_leave_check(self, batch_limit: int = 100) -> Sequence[tuple[TaskCompletion, Campaign]]:
        now = utcnow()
        recheck_cutoff = now - timedelta(hours=6)
        stmt = (
            select(TaskCompletion, Campaign)
            .join(Campaign, TaskCompletion.campaign_id == Campaign.id)
            .where(
                and_(
                    TaskCompletion.status == CompletionStatus.VERIFIED.value,
                    TaskCompletion.check_until.is_not(None),
                    TaskCompletion.check_until >= now,
                    or_(
                        TaskCompletion.last_checked_at.is_(None),
                        TaskCompletion.last_checked_at <= recheck_cutoff,
                    ),
                )
            )
            .limit(batch_limit)
        )
        res = await self.session.execute(stmt)
        return res.all()

    async def apply_early_leave_penalty(
        self,
        completion: TaskCompletion,
        campaign: Campaign,
        max_warnings_before_ban: int,
        temp_ban_hours: int,
    ) -> tuple[User, bool]:
        """Deduct earned points, increment warnings, and temp-ban repeat offenders."""
        completion.status = CompletionStatus.PENALIZED.value
        completion.last_checked_at = utcnow()

        user = await self.add_points(
            completion.user_id,
            -completion.reward_points,
            TransactionType.EARLY_LEAVE_PENALTY,
            description=f"Early leave penalty for campaign #{campaign.id}",
            reference_id=str(campaign.id),
            count_as_deducted=True,
        )
        user.warnings_count += 1
        was_temp_banned = False
        if max_warnings_before_ban > 0 and user.warnings_count >= max_warnings_before_ban:
            user.banned_until = utcnow() + timedelta(hours=temp_ban_hours)
            user.ban_reason = "Repeated early leave"
            was_temp_banned = True

        await self.session.flush()
        return user, was_temp_banned

    # ─────────────────────────── Top-Ups & Payments ───────────────────────────

    async def create_topup_request(
        self,
        user_id: int,
        method: TopUpMethod,
        points_amount: int,
        price_label: str,
        price_numeric: int,
        receipt_file_id: Optional[str] = None,
        telegram_charge_id: Optional[str] = None,
        status: TopUpStatus = TopUpStatus.PENDING,
    ) -> TopUpRequest:
        req = TopUpRequest(
            user_id=user_id,
            method=method.value,
            points_amount=points_amount,
            price_label=price_label,
            price_numeric=price_numeric,
            receipt_file_id=receipt_file_id,
            telegram_charge_id=telegram_charge_id,
            status=status.value,
        )
        self.session.add(req)
        await self.session.flush()
        return req

    async def approve_topup(self, topup_id: int, reviewer_id: Optional[int]) -> Optional[TopUpRequest]:
        req = await self.session.get(TopUpRequest, topup_id)
        if req is None or req.status != TopUpStatus.PENDING.value:
            return None
        req.status = TopUpStatus.APPROVED.value
        req.reviewed_by = reviewer_id
        req.reviewed_at = utcnow()
        tx_type = (
            TransactionType.TOPUP_STARS
            if req.method == TopUpMethod.STARS.value
            else TransactionType.TOPUP_LOCAL
        )
        await self.add_points(
            req.user_id,
            req.points_amount,
            tx_type,
            description=f"Top-up #{req.id} via {req.method}",
            reference_id=str(req.id),
        )
        await self.session.flush()
        return req

    async def reject_topup(self, topup_id: int, reviewer_id: int) -> Optional[TopUpRequest]:
        req = await self.session.get(TopUpRequest, topup_id)
        if req is None or req.status != TopUpStatus.PENDING.value:
            return None
        req.status = TopUpStatus.REJECTED.value
        req.reviewed_by = reviewer_id
        req.reviewed_at = utcnow()
        await self.session.flush()
        return req

    async def list_pending_topups(self, limit: int = 20) -> Sequence[TopUpRequest]:
        stmt = (
            select(TopUpRequest)
            .where(TopUpRequest.status == TopUpStatus.PENDING.value)
            .order_by(TopUpRequest.created_at)
            .limit(limit)
        )
        return (await self.session.execute(stmt)).scalars().all()

    # ─────────────────────────── Admin Analytics & Queries ───────────────────────────

    async def get_admin_stats(self) -> dict[str, int]:
        now = utcnow()
        day_ago = now - timedelta(hours=24)

        total_users = int((await self.session.execute(select(func.count(User.id)))).scalar_one())
        active_today = int(
            (await self.session.execute(select(func.count(User.id)).where(User.last_active_at >= day_ago))).scalar_one()
        )
        active_campaigns = int(
            (
                await self.session.execute(
                    select(func.count(Campaign.id)).where(Campaign.status == CampaignStatus.ACTIVE.value)
                )
            ).scalar_one()
        )
        points_in_circulation = int(
            (await self.session.execute(select(func.coalesce(func.sum(User.points), 0)))).scalar_one()
        )
        total_completions = int((await self.session.execute(select(func.count(TaskCompletion.id)))).scalar_one())
        pending_topups = int(
            (
                await self.session.execute(
                    select(func.count(TopUpRequest.id)).where(TopUpRequest.status == TopUpStatus.PENDING.value)
                )
            ).scalar_one()
        )
        sales_stmt = select(
            func.coalesce(
                func.sum(case((TopUpRequest.method == TopUpMethod.STARS.value, TopUpRequest.price_numeric), else_=0)),
                0,
            ),
            func.coalesce(
                func.sum(case((TopUpRequest.method != TopUpMethod.STARS.value, TopUpRequest.price_numeric), else_=0)),
                0,
            ),
        ).where(TopUpRequest.status == TopUpStatus.APPROVED.value)
        stars_sales, local_sales = (await self.session.execute(sales_stmt)).one()

        return {
            "total_users": total_users,
            "active_today": active_today,
            "active_campaigns": active_campaigns,
            "points_in_circulation": points_in_circulation,
            "total_completions": total_completions,
            "pending_topups": pending_topups,
            "stars_sales": int(stars_sales or 0),
            "local_sales": int(local_sales or 0),
        }

    async def list_all_campaigns_for_admin(self, limit: int = 20) -> Sequence[Campaign]:
        stmt = (
            select(Campaign)
            .where(Campaign.status.in_([CampaignStatus.ACTIVE.value, CampaignStatus.PAUSED.value, CampaignStatus.ADMIN_REMOVED.value]))
            .order_by(desc(Campaign.reports_count), desc(Campaign.created_at))
            .limit(limit)
        )
        return (await self.session.execute(stmt)).scalars().all()

    async def list_all_user_ids(self) -> list[int]:
        stmt = select(User.id).where(User.is_banned.is_(False))
        return list((await self.session.execute(stmt)).scalars().all())

    async def list_top_users_for_export(self, limit: int = 500) -> Sequence[User]:
        stmt = select(User).order_by(desc(User.points), desc(User.total_earned)).limit(limit)
        return (await self.session.execute(stmt)).scalars().all()

    # ─────────────────────────── Promo / Gift Codes ───────────────────────────

    async def create_promo_code(
        self,
        code: str,
        points_reward: int,
        max_uses: int,
        created_by: Optional[int] = None,
    ) -> PromoCode:
        normalized = code.strip().upper()
        promo = PromoCode(
            code=normalized,
            points_reward=points_reward,
            max_uses=max_uses,
            used_count=0,
            is_active=True,
            created_by=created_by,
        )
        self.session.add(promo)
        await self.session.flush()
        return promo

    async def list_promo_codes(self, limit: int = 15) -> Sequence[PromoCode]:
        stmt = select(PromoCode).order_by(desc(PromoCode.created_at)).limit(limit)
        return (await self.session.execute(stmt)).scalars().all()

    async def redeem_promo_code(self, user_id: int, code: str) -> dict:
        normalized = code.strip().upper()
        stmt = select(PromoCode).where(PromoCode.code == normalized)
        promo = (await self.session.execute(stmt)).scalar_one_or_none()
        if promo is None or not promo.is_active:
            return {"ok": False, "reason": "invalid"}
        if promo.used_count >= promo.max_uses:
            promo.is_active = False
            await self.session.flush()
            return {"ok": False, "reason": "exhausted"}

        try:
            async with self.session.begin_nested():
                self.session.add(PromoRedemption(promo_id=promo.id, user_id=user_id))
                await self.session.flush()
        except IntegrityError:
            return {"ok": False, "reason": "already_used"}

        promo.used_count += 1
        if promo.used_count >= promo.max_uses:
            promo.is_active = False

        user = await self.add_points(
            user_id,
            promo.points_reward,
            TransactionType.PROMO_CODE,
            description=f"Promo code {promo.code}",
            reference_id=str(promo.id),
        )
        await self.session.flush()
        return {"ok": True, "reward": promo.points_reward, "new_balance": user.points, "code": promo.code}

    # ─────────────────────────── P2P Points Transfer ───────────────────────────

    async def transfer_points_p2p(
        self,
        sender_id: int,
        recipient_id: int,
        amount: int,
        fee_percent: int,
        min_amount: int,
    ) -> dict:
        if sender_id == recipient_id:
            return {"ok": False, "reason": "self_transfer"}
        if amount < min_amount:
            return {"ok": False, "reason": "below_min", "min_amount": min_amount}

        sender = await self.session.get(User, sender_id)
        recipient = await self.session.get(User, recipient_id)
        if sender is None or recipient is None:
            return {"ok": False, "reason": "not_found"}

        pct = max(0, min(50, fee_percent))
        fee = (amount * pct) // 100
        net_received = amount - fee
        if net_received <= 0:
            return {"ok": False, "reason": "below_min", "min_amount": min_amount}
        if sender.points < amount:
            return {"ok": False, "reason": "insufficient", "balance": sender.points}

        await self.add_points(
            sender_id,
            -amount,
            TransactionType.P2P_SEND,
            description=f"Sent to {recipient_id} (fee {fee})",
            reference_id=str(recipient_id),
        )
        await self.add_points(
            recipient_id,
            net_received,
            TransactionType.P2P_RECEIVE,
            description=f"Received from {sender_id}",
            reference_id=str(sender_id),
        )
        await self.session.flush()
        return {
            "ok": True,
            "sent": amount,
            "fee": fee,
            "received": net_received,
            "sender_balance": sender.points,
            "recipient_balance": recipient.points,
            "recipient_lang": recipient.language,
        }

    # ─────────────────────────── Tiers, Leaderboard & Skips ───────────────────────────

    async def get_user_completed_tasks_count(self, user_id: int) -> int:
        stmt = select(func.count(TaskCompletion.id)).where(
            and_(
                TaskCompletion.user_id == user_id,
                TaskCompletion.status == CompletionStatus.VERIFIED.value,
            )
        )
        return int((await self.session.execute(stmt)).scalar_one())

    @staticmethod
    def compute_tier_info(completed_tasks: int) -> dict:
        """Return user tier code, icon, daily bonus multiplier, and next threshold."""
        if completed_tasks >= 250:
            return {"tier": "diamond", "icon": "💎", "bonus_mult": 2.0, "next_at": None}
        if completed_tasks >= 100:
            return {"tier": "gold", "icon": "🥇", "bonus_mult": 1.5, "next_at": 250}
        if completed_tasks >= 25:
            return {"tier": "silver", "icon": "🥈", "bonus_mult": 1.25, "next_at": 100}
        return {"tier": "bronze", "icon": "🥉", "bonus_mult": 1.0, "next_at": 25}

    async def get_leaderboard_top_earners(self, limit: int = 10) -> Sequence[User]:
        stmt = (
            select(User)
            .where(User.is_banned.is_(False))
            .order_by(desc(User.total_earned), desc(User.points))
            .limit(limit)
        )
        return (await self.session.execute(stmt)).scalars().all()

    async def get_leaderboard_top_referrers(self, limit: int = 10) -> list[tuple[User, int]]:
        subq = (
            select(User.referred_by_id.label("ref_id"), func.count(User.id).label("cnt"))
            .where(User.referred_by_id.is_not(None))
            .group_by(User.referred_by_id)
            .subquery()
        )
        stmt = (
            select(User, subq.c.cnt)
            .join(subq, User.id == subq.c.ref_id)
            .where(User.is_banned.is_(False))
            .order_by(desc(subq.c.cnt))
            .limit(limit)
        )
        rows = (await self.session.execute(stmt)).all()
        return [(u, int(cnt)) for u, cnt in rows]

    async def clear_skipped_tasks(self, user_id: int) -> int:
        res = await self.session.execute(delete(TaskSkip).where(TaskSkip.user_id == user_id))
        await self.session.flush()
        return int(res.rowcount or 0)
