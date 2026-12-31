from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class TaskType(str, Enum):
    CHANNEL_JOIN = "channel_join"
    GROUP_JOIN = "group_join"
    REACTION = "reaction"
    POLL_VOTE = "poll_vote"
    COMMENT = "comment"
    BOOST = "boost"


class CampaignStatus(str, Enum):
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ADMIN_REMOVED = "admin_removed"
    FROZEN = "frozen"


class CompletionStatus(str, Enum):
    VERIFIED = "verified"
    PENALIZED = "penalized"


class TopUpMethod(str, Enum):
    STARS = "stars"
    VODAFONE_CASH = "vodafone_cash"
    INSTAPAY = "instapay"


class TopUpStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class TransactionType(str, Enum):
    TASK_REWARD = "task_reward"
    DAILY_BONUS = "daily_bonus"
    REFERRAL_BONUS = "referral_bonus"
    REFERRAL_COMMISSION = "referral_commission"
    CAMPAIGN_CREATE = "campaign_create"
    CAMPAIGN_VIP = "campaign_vip"
    CAMPAIGN_REFUND = "campaign_refund"
    TOPUP_STARS = "topup_stars"
    TOPUP_LOCAL = "topup_local"
    EARLY_LEAVE_PENALTY = "early_leave_penalty"
    ADMIN_ADJUST = "admin_adjust"
    AD_REWARD = "ad_reward"
    PROMO_CODE = "promo_code"
    P2P_SEND = "p2p_send"
    P2P_RECEIVE = "p2p_receive"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)  # Telegram user ID
    username: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    full_name: Mapped[str] = mapped_column(String(256), default="")
    language: Mapped[str] = mapped_column(String(5), default="ar")
    language_selected: Mapped[bool] = mapped_column(Boolean, default=False)

    points: Mapped[int] = mapped_column(Integer, default=0)
    pending_points: Mapped[int] = mapped_column(Integer, default=0)
    deducted_points: Mapped[int] = mapped_column(Integer, default=0)
    total_earned: Mapped[int] = mapped_column(Integer, default=0)
    total_spent: Mapped[int] = mapped_column(Integer, default=0)

    referred_by_id: Mapped[Optional[int]] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    referral_rewarded: Mapped[bool] = mapped_column(Boolean, default=False)

    last_daily_bonus_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    daily_streak: Mapped[int] = mapped_column(Integer, default=0)

    warnings_count: Mapped[int] = mapped_column(Integer, default=0)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False)
    banned_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    ban_reason: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    last_active_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    managed_chats: Mapped[list["ManagedChat"]] = relationship(back_populates="owner")
    campaigns: Mapped[list["Campaign"]] = relationship(back_populates="owner")


class ManagedChat(Base):
    """Telegram channel or group linked automatically via my_chat_member."""

    __tablename__ = "managed_chats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    owner_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(255))
    chat_type: Mapped[str] = mapped_column(String(32))  # channel, group, supergroup
    username: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    invite_link: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    bot_is_admin: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    owner: Mapped["User"] = relationship(back_populates="managed_chats")
    campaigns: Mapped[list["Campaign"]] = relationship(back_populates="managed_chat")


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    owner_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    managed_chat_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("managed_chats.id", ondelete="SET NULL"), nullable=True
    )
    target_chat_id: Mapped[int] = mapped_column(BigInteger, index=True)
    target_title: Mapped[str] = mapped_column(String(255))
    target_url: Mapped[str] = mapped_column(String(512))
    target_message_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    target_poll_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    task_type: Mapped[str] = mapped_column(String(32), index=True)
    target_count: Mapped[int] = mapped_column(Integer)
    completed_count: Mapped[int] = mapped_column(Integer, default=0)

    advertiser_unit_price: Mapped[int] = mapped_column(Integer)
    executor_reward: Mapped[int] = mapped_column(Integer)
    total_cost: Mapped[int] = mapped_column(Integer)
    remaining_budget: Mapped[int] = mapped_column(Integer)

    is_vip: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    vip_fee_paid: Mapped[int] = mapped_column(Integer, default=0)

    status: Mapped[str] = mapped_column(String(32), default=CampaignStatus.ACTIVE.value, index=True)
    reports_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    owner: Mapped["User"] = relationship(back_populates="campaigns")
    managed_chat: Mapped[Optional["ManagedChat"]] = relationship(back_populates="campaigns")

    __table_args__ = (
        Index("ix_campaigns_status_vip_created", "status", "is_vip", "created_at"),
    )


class TaskCompletion(Base):
    __tablename__ = "task_completions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    campaign_id: Mapped[int] = mapped_column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), index=True)
    reward_points: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32), default=CompletionStatus.VERIFIED.value, index=True)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)
    check_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    last_checked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint("user_id", "campaign_id", name="uq_completion_user_campaign"),
    )


class TaskSkip(Base):
    __tablename__ = "task_skips"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    campaign_id: Mapped[int] = mapped_column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "campaign_id", name="uq_skip_user_campaign"),
    )


class TaskReport(Base):
    __tablename__ = "task_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    campaign_id: Mapped[int] = mapped_column(Integer, ForeignKey("campaigns.id", ondelete="CASCADE"), index=True)
    reason: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (
        UniqueConstraint("user_id", "campaign_id", name="uq_report_user_campaign"),
    )


class TaskActionSignal(Base):
    """Stores passive Telegram update signals (reactions, poll votes, comments, boosts) for instant verification."""

    __tablename__ = "task_action_signals"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    chat_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, index=True)
    message_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    poll_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)
    action_type: Mapped[str] = mapped_column(String(32), index=True)  # reaction, poll_vote, comment, boost
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (
        Index("ix_signal_lookup", "user_id", "action_type", "chat_id", "message_id"),
    )


class PointTransaction(Base):
    __tablename__ = "point_transactions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    amount: Mapped[int] = mapped_column(Integer)  # positive = credit, negative = debit
    tx_type: Mapped[str] = mapped_column(String(32), index=True)
    description: Mapped[str] = mapped_column(String(255), default="")
    reference_id: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class TopUpRequest(Base):
    __tablename__ = "topup_requests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    method: Mapped[str] = mapped_column(String(32), index=True)
    points_amount: Mapped[int] = mapped_column(Integer)
    price_label: Mapped[str] = mapped_column(String(64))
    price_numeric: Mapped[int] = mapped_column(Integer, default=0)  # Stars or EGP amount
    receipt_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    telegram_charge_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default=TopUpStatus.PENDING.value, index=True)
    reviewed_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)


class BotSetting(Base):
    """Dynamic key-value settings editable from the in-bot admin panel without code changes."""

    __tablename__ = "bot_settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class PromoCode(Base):
    """Admin-created gift/promo codes redeemable by users for bonus points."""

    __tablename__ = "promo_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    points_reward: Mapped[int] = mapped_column(Integer)
    max_uses: Mapped[int] = mapped_column(Integer, default=100)
    used_count: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    created_by: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class PromoRedemption(Base):
    __tablename__ = "promo_redemptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    promo_id: Mapped[int] = mapped_column(Integer, ForeignKey("promo_codes.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    redeemed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    __table_args__ = (
        UniqueConstraint("promo_id", "user_id", name="uq_promo_user"),
    )
