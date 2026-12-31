from __future__ import annotations

STRINGS: dict[str, str] = {
    # ─── Language & Onboarding ───
    "choose_language": (
        "🌐 <b>Choose your preferred language</b>\n"
        "اختر لغتك المفضلة\n"
        "Choisissez votre langue préférée"
    ),
    "lang_saved": "✅ English language has been saved successfully.",
    "welcome_new": (
        "👋 <b>Welcome, {name}!</b>\n\n"
        "Your account and points wallet have been created instantly.\n"
        "💰 Current balance: <b>{points}</b> pts\n\n"
        "Choose an option below to start earning points or launch an ad campaign:"
    ),
    "welcome_back": (
        "👋 <b>Welcome back, {name}!</b>\n\n"
        "💰 Current balance: <b>{points}</b> pts\n"
        "Choose an option from the menu:"
    ),
    "referral_bound": "🎁 Your account was linked to your friend's invite! Once you complete your first task, they'll receive their reward.",
    "banned_notice": "🚫 Your account is currently banned.\nReason: {reason}",
    "temp_banned_notice": "⏳ Your account is temporarily banned until: {until}\nReason: {reason}",
    "force_sub_required": (
        "📢 <b>Please join the following required channels first to use the bot:</b>\n\n"
        "{channels}\n\n"
        "After joining, tap the verify button below."
    ),
    "force_sub_not_joined": "❌ You have not joined all required channels yet.",
    "btn_check_force_sub": "✅ I Joined — Verify",

    # ─── Main Menu Buttons ───
    "btn_earn": "🎯 Earn Points (Tasks)",
    "btn_advertise": "📢 Advertise (My Campaigns)",
    "btn_wallet": "💰 Wallet & History",
    "btn_daily": "🎁 Daily Bonus",
    "btn_referrals": "🤝 Referrals",
    "btn_buy_points": "💳 Buy Points",
    "btn_watch_ad": "🎬 Watch Ad & Earn",
    "btn_language": "🌐 Language",
    "btn_admin": "🛡️ Admin Panel",
    "btn_back_main": "🏠 Main Menu",
    "btn_cancel": "❌ Cancel",
    "action_cancelled": "❎ Action cancelled.",

    # ─── Daily Bonus ───
    "daily_claimed": (
        "🎉 <b>Daily Bonus Claimed!</b>\n"
        "➕ Added: <b>+{points}</b> pts\n"
        "🔥 Current streak: <b>{streak}</b> day(s)\n"
        "💰 New balance: <b>{balance}</b> pts"
    ),
    "daily_already_claimed": (
        "⏳ You have already claimed your daily bonus.\n"
        "Come back in: <b>{hours}</b>h <b>{minutes}</b>m."
    ),

    # ─── Tasks (Normal User) ───
    "task_type_all": "📋 All Tasks",
    "task_type_channel_join": "📢 Channel Join",
    "task_type_group_join": "👥 Group Join",
    "task_type_reaction": "❤️ Post Reaction",
    "task_type_poll_vote": "📊 Poll Vote",
    "task_type_comment": "💬 Group Comment",
    "task_type_boost": "⚡ Channel Boost",

    "tasks_filter_header": (
        "🎯 <b>Available Tasks</b>\n"
        "Pick a task category to work on, or browse all active tasks:"
    ),
    "no_tasks_available": (
        "😴 No tasks are currently available for you in this category.\n"
        "Check back soon, try another category, or invite friends to earn points!"
    ),
    "task_card": (
        "{vip_badge}<b>Task #{campaign_id}</b>\n"
        "📌 Type: <b>{task_type}</b>\n"
        "🏷️ Target: <b>{title}</b>\n"
        "💎 Reward: <b>+{reward}</b> pts\n"
        "📊 Progress: <b>{completed} / {target}</b>\n\n"
        "📝 <b>Instructions:</b> {instruction}"
    ),
    "vip_badge": "⭐ [VIP Priority] ",
    "instr_channel_join": "Join the channel using the button below, then tap «Verify» to receive points instantly.",
    "instr_group_join": "Join the group using the button below, then tap «Verify» to receive points instantly.",
    "instr_reaction": "React with an emoji to the target post using the button below, then tap «Verify».",
    "instr_poll_vote": "Vote in the non-anonymous poll using the button below, then tap «Verify».",
    "instr_comment": "Post a relevant comment in the group using the button below, then tap «Verify».",
    "instr_boost": "Boost the channel (Telegram Premium) using the button below, then tap «Verify».",

    "btn_open_task": "🔗 Open Link & Complete",
    "btn_verify_task": "✅ Verify & Claim",
    "btn_skip_task": "⏭️ Skip",
    "btn_report_task": "🚨 Report",
    "btn_next_task": "➡️ Next Task",

    "verify_success": (
        "🎉 <b>Verified Successfully!</b>\n"
        "➕ Credited: <b>+{reward}</b> pts\n"
        "💰 Current balance: <b>{balance}</b> pts"
    ),
    "verify_failed": "❌ Action not detected yet! Make sure you completed the requirement and try again.",
    "verify_bot_not_admin": (
        "⚠️ This campaign was automatically paused because the bot is no longer an admin in that chat.\n"
        "You can move on to the next task."
    ),
    "verify_already_done": "ℹ️ You have already completed this task.",
    "verify_campaign_ended": "ℹ️ This campaign has already finished or been paused.",
    "rate_limit_minute": "⏱️ You reached the per-minute task limit ({limit}). Please wait a moment and try again.",
    "rate_limit_hour": "⏱️ You reached the hourly task limit ({limit}). Please come back later.",
    "task_skipped": "⏭️ Task skipped.",
    "report_choose_reason": "🚨 <b>Select a reason to report Task #{campaign_id}:</b>",
    "report_reason_deleted": "🗑️ Channel/Group deleted or unavailable",
    "report_reason_broken": "🔗 Broken or expired link",
    "report_reason_no_admin": "🤖 Bot was removed from admins",
    "report_reason_spam": "🚫 Spam or abusive content",
    "report_submitted": "✅ Thank you! Your report has been recorded and this task will no longer be shown to you.",

    # ─── Referrals ───
    "referral_panel": (
        "🤝 <b>Referral Program</b>\n\n"
        "🔗 Your personal invite link:\n<code>{ref_link}</code>\n\n"
        "🎁 First-task bonus per friend: <b>+{first_bonus}</b> pts\n"
        "📈 Lifetime earnings commission: <b>{percent}%</b>\n\n"
        "👥 Total invited: <b>{total}</b>\n"
        "✅ Active referrals: <b>{active}</b>\n"
        "💰 Total referral earnings: <b>{earned}</b> pts"
    ),
    "referral_reward_notify": (
        "🎉 <b>New Referral Reward!</b>\n"
        "One of your invited friends completed a task and you earned <b>+{amount}</b> pts!"
    ),

    # ─── Wallet & Ledger ───
    "wallet_summary": (
        "💰 <b>Wallet & Transaction History</b>\n\n"
        "🟢 Available balance: <b>{points}</b> pts\n"
        "🟡 Pending points: <b>{pending}</b> pts\n"
        "🔴 Deducted (penalties): <b>{deducted}</b> pts\n"
        "📈 Total earned: <b>{earned}</b> | 📉 Spent: <b>{spent}</b>\n\n"
        "📜 <b>Recent Transactions:</b>\n{history}"
    ),
    "wallet_no_history": "No transactions recorded yet.",
    "tx_task_reward": "🎯 Task reward",
    "tx_daily_bonus": "🎁 Daily bonus",
    "tx_referral_bonus": "🤝 Referral bonus",
    "tx_referral_commission": "📈 Referral commission",
    "tx_campaign_create": "📢 Campaign created",
    "tx_campaign_vip": "⭐ VIP priority fee",
    "tx_campaign_refund": "↩️ Campaign refund",
    "tx_topup_stars": "⭐ Telegram Stars top-up",
    "tx_topup_local": "💳 Local top-up",
    "tx_early_leave_penalty": "⚠️ Early-leave penalty",
    "tx_admin_adjust": "🛠️ Admin adjustment",
    "tx_ad_reward": "🎬 Ad reward",

    # ─── Buy Points (Monetization) ───
    "buy_points_menu": (
        "💳 <b>Buy Points for Your Campaigns</b>\n\n"
        "Choose a payment method:\n"
        "• ⭐ <b>Telegram Stars</b>: Instant, built-in automatic payment.\n"
        "• 📱 <b>Vodafone Cash / InstaPay</b>: Local transfer with fast approval after uploading receipt."
    ),
    "btn_pay_stars": "⭐ Pay with Telegram Stars",
    "btn_pay_vfcash": "📱 Vodafone Cash",
    "btn_pay_instapay": "🏦 InstaPay",
    "choose_package": "📦 <b>Select a package:</b>",
    "stars_invoice_title": "Top-up {points} Points",
    "stars_invoice_desc": "Instant credit of {points} points to your bot wallet.",
    "stars_payment_success": (
        "✅ <b>Telegram Stars Payment Successful!</b>\n"
        "➕ Credited: <b>+{points}</b> pts\n"
        "💰 New balance: <b>{balance}</b> pts"
    ),
    "local_payment_instructions": (
        "💳 <b>Payment Instructions ({method})</b>\n\n"
        "📦 Package: <b>{points}</b> pts\n"
        "💵 Amount due: <b>{price}</b>\n"
        "📌 Transfer destination:\n<code>{account}</code>\n\n"
        "📸 After transferring, send a <b>screenshot photo of the receipt</b> right here."
    ),
    "local_receipt_received": (
        "✅ <b>Payment Receipt Received!</b>\n"
        "Request ID: <b>#{req_id}</b>\n"
        "An admin will review it and credit your points shortly."
    ),
    "local_receipt_need_photo": "📸 Please send a photo of your transfer receipt, or tap Cancel.",
    "topup_approved_user": (
        "🎉 <b>Top-Up Request #{req_id} Approved!</b>\n"
        "➕ Credited: <b>+{points}</b> pts\n"
        "💰 Current balance: <b>{balance}</b> pts"
    ),
    "topup_rejected_user": (
        "❌ <b>Top-Up Request #{req_id} Rejected.</b>\n"
        "Please verify your receipt details and try again or contact support."
    ),
    "watch_ad_info": (
        "🎬 <b>Watch Ad & Earn Points</b>\n\n"
        "Earn <b>+{reward}</b> pts for each ad you watch in our Mini App (Adsgram)."
    ),
    "watch_ad_unavailable": "ℹ️ Ad rewards are currently disabled by the administration.",
    "btn_open_mini_app": "🚀 Open Ad Mini App",

    # ─── Advertiser Panel & Auto-Link ───
    "advertiser_menu": (
        "📢 <b>Advertiser & Campaign Manager</b>\n\n"
        "💰 Current balance: <b>{points}</b> pts\n"
        "📡 Linked channels/groups: <b>{chats_count}</b>\n\n"
        "Link your channel or group in two taps — no need to copy chat IDs!"
    ),
    "btn_link_channel": "➕ Link Channel (2 taps)",
    "btn_link_group": "➕ Link Group (2 taps)",
    "btn_create_campaign": "🚀 Create Campaign",
    "btn_my_campaigns": "📊 My Campaigns",
    "btn_my_chats": "📡 Linked Chats",

    "chat_linked_notify": (
        "✅ <b>{title}</b> was automatically linked!\n"
        "Link: {url}\n"
        "You can now launch a campaign for it from the «Advertise» menu."
    ),
    "chat_admin_removed_notify": (
        "⚠️ <b>Important Alert!</b>\n"
        "The bot was removed from admins in <b>{title}</b>.\n"
        "Active campaigns on it ({count}) were automatically paused to protect your budget."
    ),
    "no_linked_chats": (
        "📡 You don't have any linked channels or groups yet.\n"
        "Tap «Link Channel» or «Link Group» to add the bot as admin and it will be detected automatically!"
    ),
    "linked_chats_list": "📡 <b>Your Linked Channels & Groups:</b>\n\n{items}",

    # ─── Create Campaign Wizard ───
    "camp_choose_chat": "1️⃣ <b>Select the target channel or group:</b>",
    "camp_choose_type": "2️⃣ <b>Select the task type for {title}:</b>",
    "camp_ask_post_link": (
        "📎 <b>Send the target post/message link</b>\n"
        "(Example: <code>https://t.me/channel/123</code>)\n"
        "Or forward the post/poll directly here."
    ),
    "camp_invalid_post": "❌ Could not extract a valid message/poll ID. Please send a valid post link or forward it here.",
    "camp_ask_count": (
        "3️⃣ <b>Enter the required target count</b>\n"
        "(Min: <b>{min_count}</b> | Max: <b>{max_count}</b>)"
    ),
    "camp_invalid_count": "❌ Please enter a valid integer between {min_count} and {max_count}.",
    "camp_ask_price": (
        "4️⃣ <b>Enter the price per completion (in points)</b>\n"
        "Minimum for this task type: <b>{min_price}</b> pts.\n"
        "Current bot fee: <b>{commission}%</b> (higher price = faster completion)."
    ),
    "camp_invalid_price": "❌ Please enter a valid price of at least {min_price} pts.",
    "camp_ask_vip": (
        "5️⃣ <b>Pin this campaign at the top (VIP Priority)?</b>\n"
        "Extra fee: <b>+{vip_fee}</b> pts (appears first and completes faster)."
    ),
    "btn_vip_yes": "⭐ Yes, VIP Pin (+{vip_fee} pts)",
    "btn_vip_no": "Standard (No Pin)",
    "camp_confirm": (
        "📋 <b>Review Campaign Summary</b>\n\n"
        "🏷️ Target: <b>{title}</b>\n"
        "📌 Task type: <b>{task_type}</b>\n"
        "🔢 Target count: <b>{count}</b>\n"
        "💵 Advertiser price/unit: <b>{unit_price}</b> pts\n"
        "💎 Executor reward/unit: <b>{reward}</b> pts\n"
        "⭐ VIP Priority: <b>{vip_text}</b>\n"
        "━━━━━━━━━━━━━━\n"
        "💰 <b>Total cost: {total_cost} pts</b>\n"
        "👛 Your balance: <b>{balance}</b> pts"
    ),
    "yes": "Yes",
    "no": "No",
    "btn_confirm_launch": "✅ Confirm, Deduct & Launch",
    "camp_insufficient_balance": (
        "❌ Insufficient balance to launch this campaign!\n"
        "Required: <b>{total_cost}</b> pts | Your balance: <b>{balance}</b> pts.\n"
        "Earn more points from tasks or buy points directly."
    ),
    "camp_created_success": (
        "🚀 <b>Campaign #{campaign_id} Launched Successfully!</b>\n"
        "It is now live for users. Track progress anytime in «My Campaigns»."
    ),

    # ─── Manage Advertiser Campaigns ───
    "no_campaigns": "📭 You don't have any campaigns yet.",
    "my_campaigns_header": "📊 <b>Your Campaigns:</b>\nSelect a campaign to view stats or manage it:",
    "campaign_detail": (
        "📢 <b>Campaign #{campaign_id}</b> {vip_badge}\n"
        "🏷️ Target: <b>{title}</b>\n"
        "📌 Type: <b>{task_type}</b>\n"
        "📍 Status: <b>{status}</b>\n"
        "📈 Completed: <b>{completed} / {target}</b> (Remaining: <b>{remaining}</b>)\n"
        "💰 Remaining budget: <b>{budget}</b> pts"
    ),
    "status_active": "🟢 Active",
    "status_paused": "🟡 Paused",
    "status_completed": "✅ Completed",
    "status_cancelled": "❌ Cancelled",
    "status_admin_removed": "⚠️ Paused (Bot not admin)",
    "status_frozen": "🧊 Frozen by Admin",
    "btn_pause_camp": "⏸️ Pause",
    "btn_resume_camp": "▶️ Resume",
    "btn_cancel_camp": "🗑️ Cancel & Refund Remaining",
    "camp_paused_ok": "⏸️ Campaign paused.",
    "camp_resumed_ok": "▶️ Campaign resumed.",
    "camp_cancelled_refund": (
        "✅ Campaign #{campaign_id} cancelled.\n"
        "↩️ <b>+{refund}</b> pts have been automatically refunded to your balance."
    ),

    # ─── Anti-Cheat / Early Leave ───
    "early_leave_penalty_notify": (
        "⚠️ <b>Violation Alert: Early Leave!</b>\n\n"
        "You left <b>{title}</b> before the required retention period ended.\n"
        "🔻 Deducted: <b>-{points}</b> pts from your balance.\n"
        "⚠️ Warnings: <b>{warnings} / {max_warnings}</b>"
    ),
    "early_leave_banned_notify": (
        "🚫 <b>You have been temporarily banned for {hours} hours</b> due to repeated early leaves."
    ),

    # ─── Admin Panel ───
    "admin_only": "🚫 This section is restricted to bot administrators.",
    "admin_dashboard": (
        "🛡️ <b>Admin Control Panel</b>\n\n"
        "👥 Total users: <b>{total_users}</b>\n"
        "🟢 Active (last 24h): <b>{active_today}</b>\n"
        "📢 Active campaigns: <b>{active_campaigns}</b>\n"
        "✅ Total completions: <b>{total_completions}</b>\n"
        "💰 Points in circulation: <b>{points_in_circulation}</b>\n"
        "⭐ Telegram Stars sales: <b>{stars_sales}</b> Stars\n"
        "💵 Local sales: <b>{local_sales}</b> EGP\n"
        "⏳ Pending top-ups: <b>{pending_topups}</b>"
    ),
    "btn_admin_topups": "💳 Top-Up Requests ({count})",
    "btn_admin_users": "👤 Manage Users",
    "btn_admin_campaigns": "📢 Manage Campaigns",
    "btn_admin_broadcast": "📣 Broadcast",
    "btn_admin_settings": "⚙️ Bot Settings",
    "btn_admin_refresh": "🔄 Refresh Stats",

    "admin_new_topup_alert": (
        "🔔 <b>New Local Top-Up Request #{req_id}</b>\n"
        "👤 User: <code>{user_id}</code> ({name})\n"
        "💳 Method: <b>{method}</b>\n"
        "📦 Points: <b>{points}</b> pts\n"
        "💵 Amount: <b>{price}</b>"
    ),
    "btn_approve_topup": "✅ Approve & Credit",
    "btn_reject_topup": "❌ Reject",
    "admin_no_pending_topups": "✅ There are no pending top-up requests.",
    "admin_topup_approved_done": "✅ Request #{req_id} approved and +{points} pts credited.",
    "admin_topup_rejected_done": "❌ Request #{req_id} rejected.",

    "admin_ask_user_query": "👤 Send the user's <b>numeric ID</b> or <b>@username</b> to inspect/manage:",
    "admin_user_not_found": "❌ No user found matching that query.",
    "admin_user_card": (
        "👤 <b>User Profile</b>\n\n"
        "🆔 ID: <code>{user_id}</code>\n"
        "📛 Name: <b>{name}</b> ({username})\n"
        "🌐 Language: <b>{lang}</b>\n"
        "💰 Balance: <b>{points}</b> pts (Deducted: {deducted})\n"
        "⚠️ Warnings: <b>{warnings}</b>\n"
        "🚫 Banned: <b>{banned}</b>"
    ),
    "btn_admin_ban": "🚫 Ban User",
    "btn_admin_unban": "✅ Unban User",
    "btn_admin_adjust_pts": "💰 Adjust Points (+/-)",
    "admin_ask_adjust_amount": "💰 Send points to add (e.g. <code>500</code>) or deduct (e.g. <code>-200</code>):",
    "admin_invalid_number": "❌ Please enter a valid integer.",
    "admin_user_updated": "✅ User updated successfully. Current balance: <b>{points}</b> pts.",

    "admin_campaigns_header": "📢 <b>Manage Campaigns (sorted by reports & newest):</b>",
    "btn_admin_stop_refund": "↩️ Stop & Refund",
    "btn_admin_freeze": "🧊 Delete & Freeze Budget",
    "admin_camp_action_done": "✅ Action applied to campaign #{campaign_id} (Refunded: {refund} pts).",

    "admin_ask_broadcast": "📣 Send the broadcast message for all users (text or photo with caption):",
    "admin_broadcast_started": "🚀 Sending broadcast to <b>{total}</b> users...",
    "admin_broadcast_done": "✅ Broadcast complete!\n📨 Sent: <b>{sent}</b> | ❌ Failed: <b>{failed}</b>",

    "admin_settings_header": (
        "⚙️ <b>Dynamic Bot Settings (No Code Changes)</b>\n"
        "Tap any setting below to edit its value live:"
    ),
    "admin_setting_ask_value": (
        "✏️ <b>Edit Setting:</b> <code>{key}</code>\n"
        "Current value: <code>{current}</code>\n\n"
        "Send the new value now:"
    ),
    "admin_setting_saved": "✅ Setting <code>{key}</code> updated to <code>{value}</code>!",

    # ─── New Growth & Power Features ───
    "btn_promo_code": "🎟️ Promo Code",
    "btn_leaderboard": "🏆 Leaderboard",
    "btn_p2p_transfer": "💸 Transfer Points",
    "btn_reset_skipped": "🔄 Show Skipped Tasks",
    "reset_skipped_done": "✅ Restored <b>{count}</b> previously skipped task(s).",

    "tx_promo_code": "🎟️ Promo code",
    "tx_p2p_send": "💸 Transfer sent",
    "tx_p2p_receive": "📥 Transfer received",

    "promo_ask_code": "🎟️ <b>Enter your gift or promo code now:</b>",
    "promo_redeem_ok": (
        "🎉 <b>Promo code <code>{code}</code> redeemed!</b>\n"
        "➕ Credited: <b>+{reward}</b> pts\n"
        "💰 New balance: <b>{balance}</b> pts"
    ),
    "promo_invalid": "❌ Invalid or expired promo code.",
    "promo_exhausted": "⚠️ This promo code has reached its maximum usage limit.",
    "promo_already_used": "ℹ️ You have already redeemed this promo code.",

    "p2p_ask_recipient": (
        "💸 <b>Transfer Points to a Friend</b>\n\n"
        "💰 Available balance: <b>{balance}</b> pts\n"
        "📊 Transfer fee: <b>{fee_percent}%</b> | Minimum: <b>{min_amount}</b> pts\n\n"
        "Send the recipient's <b>numeric ID</b> or <b>@username</b>:"
    ),
    "p2p_ask_amount": (
        "👤 Recipient: <b>{name}</b>\n"
        "Enter the amount of points to transfer (minimum: <b>{min_amount}</b>):"
    ),
    "p2p_self_error": "❌ You cannot transfer points to yourself.",
    "p2p_below_min": "❌ Minimum transfer amount is <b>{min_amount}</b> pts.",
    "p2p_insufficient": "❌ Insufficient balance. Current balance: <b>{balance}</b> pts.",
    "p2p_success_sender": (
        "✅ <b>Transfer Successful!</b>\n"
        "👤 To: <b>{name}</b>\n"
        "💸 Deducted: <b>{sent}</b> pts (fee: {fee})\n"
        "📥 Recipient got: <b>{received}</b> pts\n"
        "💰 New balance: <b>{balance}</b> pts"
    ),
    "p2p_success_recipient": (
        "📥 <b>You Received a Transfer!</b>\n"
        "👤 From: <b>{name}</b>\n"
        "➕ Received: <b>+{received}</b> pts\n"
        "💰 Current balance: <b>{balance}</b> pts"
    ),

    "tier_bronze": "🥉 Bronze (×1.0 Daily Bonus)",
    "tier_silver": "🥈 Silver (×1.25 Daily Bonus)",
    "tier_gold": "🥇 Gold (×1.5 Daily Bonus)",
    "tier_diamond": "💎 Diamond (×2.0 Daily Bonus)",
    "leaderboard_header": (
        "🏆 <b>Leaderboard & Your Rank</b>\n\n"
        "🎖️ Current tier: <b>{tier_label}</b>\n"
        "✅ Completed tasks: <b>{completed_tasks}</b>{next_info}\n\n"
        "🔥 <b>Top 10 Point Earners:</b>\n{earners}\n\n"
        "🤝 <b>Top Referrers:</b>\n{referrers}"
    ),
    "leaderboard_next_tier": " (Next tier at {next_at} tasks)",
    "leaderboard_empty": "No data yet.",

    "campaign_completed_alert": (
        "🎉 <b>Congratulations! Your campaign #{campaign_id} is 100% complete!</b>\n\n"
        "🏷️ Target: <b>{title}</b>\n"
        "✅ All <b>{target_count}</b> actions delivered.\n\n"
        "You can launch a new campaign anytime from the «Advertise» menu."
    ),

    "btn_admin_promos": "🎟️ Promo Codes",
    "btn_admin_backup": "💾 Backup / CSV Export",
    "admin_promos_header": (
        "🎟️ <b>Promo & Gift Codes Manager</b>\n\n"
        "{items}\n\n"
        "To create a new code, send:\n<code>CODE POINTS MAX_USES</code>\n"
        "Example: <code>WELCOME50 50 100</code>"
    ),
    "admin_promo_created": "✅ Promo code <code>{code}</code> created (+{points} pts, max {max_uses} uses).",
    "admin_promo_bad_format": "❌ Invalid format. Use: <code>CODE POINTS MAX_USES</code> (e.g. <code>GIFT50 50 100</code>).",
    "admin_backup_sent": "💾 Users CSV export and database backup have been sent.",
}
