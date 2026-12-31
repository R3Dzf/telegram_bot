from __future__ import annotations

RLM = "\u200f"

STRINGS: dict[str, str] = {
    # ─── Language & Onboarding ───
    "choose_language": (
        f"{RLM}🌐 <b>اختر لغتك المفضلة</b>\n"
        "Choose your preferred language\n"
        "Choisissez votre langue préférée"
    ),
    "lang_saved": f"{RLM}✅ تم حفظ اللغة العربية بنجاح.",
    "welcome_new": (
        f"{RLM}👋 <b>أهلاً بك يا { '{name}' }!</b>\n\n"
        f"{RLM}تم إنشاء حسابك ومحفظة النقط الخاصة بك فوراً.\n"
        f"{RLM}💰 رصيدك الحالي: <b>{ '{points}' }</b> نقطة\n\n"
        f"{RLM}اختر من القائمة بالأسفل للبدء في جمع النقط أو إطلاق حملتك الإعلانية:"
    ),
    "welcome_back": (
        f"{RLM}👋 <b>أهلاً بعودتك يا { '{name}' }!</b>\n\n"
        f"{RLM}💰 رصيدك الحالي: <b>{ '{points}' }</b> نقطة\n"
        f"{RLM}اختر ما تريد فعله من القائمة:"
    ),
    "referral_bound": f"{RLM}🎁 تم ربط حسابك بدعوة صديقك بنجاح! عند إتمامك أول مهمة سيحصل على مكافأته.",
    "banned_notice": f"{RLM}🚫 حسابك محظور حالياً.\n{RLM}السبب: { '{reason}' }",
    "temp_banned_notice": f"{RLM}⏳ حسابك محظور مؤقتاً حتى: { '{until}' }\n{RLM}السبب: { '{reason}' }",
    "force_sub_required": (
        f"{RLM}📢 <b>يرجى الاشتراك في القنوات التالية أولاً لاستخدام البوت:</b>\n\n"
        "{channels}\n\n"
        f"{RLM}بعد الاشتراك، اضغط على زر التحقق بالأسفل."
    ),
    "force_sub_not_joined": f"{RLM}❌ لم يتم التحقق من اشتراكك في جميع القنوات المطلوبة بعد.",
    "btn_check_force_sub": f"{RLM}✅ تحققت من الاشتراك",

    # ─── Main Menu Buttons ───
    "btn_earn": f"{RLM}🎯 كسب النقط (المهام)",
    "btn_advertise": f"{RLM}📢 المعلن (حملاتي)",
    "btn_wallet": f"{RLM}💰 المحفظة والسجل",
    "btn_daily": f"{RLM}🎁 البونص اليومي",
    "btn_referrals": f"{RLM}🤝 نظام الإحالة",
    "btn_buy_points": f"{RLM}💳 شراء نقط",
    "btn_watch_ad": f"{RLM}🎬 شاهد إعلان واكسب",
    "btn_language": f"{RLM}🌐 اللغة",
    "btn_admin": f"{RLM}🛡️ لوحة الأدمن",
    "btn_back_main": f"{RLM}🏠 القائمة الرئيسية",
    "btn_cancel": f"{RLM}❌ إلغاء",
    "action_cancelled": f"{RLM}❎ تم إلغاء العملية.",

    # ─── Daily Bonus ───
    "daily_claimed": (
        f"{RLM}🎉 <b>مبروك! حصلت على البونص اليومي</b>\n"
        f"{RLM}➕ النقط المضافة: <b>+{ '{points}' }</b> نقطة\n"
        f"{RLM}🔥 سلسلة الدخول المتتالية: <b>{ '{streak}' }</b> يوم\n"
        f"{RLM}💰 رصيدك الجديد: <b>{ '{balance}' }</b> نقطة"
    ),
    "daily_already_claimed": (
        f"{RLM}⏳ لقد حصلت على البونص اليومي بالفعل.\n"
        f"{RLM}عد بعد: <b>{ '{hours}' }</b> ساعة و <b>{ '{minutes}' }</b> دقيقة."
    ),

    # ─── Tasks (Normal User) ───
    "task_type_all": f"{RLM}📋 جميع المهام",
    "task_type_channel_join": f"{RLM}📢 اشتراك قناة",
    "task_type_group_join": f"{RLM}👥 انضمام لجروب",
    "task_type_reaction": f"{RLM}❤️ ريأكشن على بوست",
    "task_type_poll_vote": f"{RLM}📊 تصويت في استفتاء",
    "task_type_comment": f"{RLM}💬 تعليق في جروب",
    "task_type_boost": f"{RLM}⚡ تعزيز قناة (Boost)",

    "tasks_filter_header": (
        f"{RLM}🎯 <b>المهام المتاحة حالياً</b>\n"
        f"{RLM}اختر نوع المهام التي تريد تنفيذها، أو تصفح الجميع:"
    ),
    "no_tasks_available": (
        f"{RLM}😴 لا توجد مهام متاحة لك حالياً في هذا القسم.\n"
        f"{RLM}عد لاحقاً أو جرّب قسماً آخر أو ادعُ أصدقاءك لكسب النقط!"
    ),
    "task_card": (
        f"{RLM}{ '{vip_badge}' }<b>مهمة #{ '{campaign_id}' }</b>\n"
        f"{RLM}📌 النوع: <b>{ '{task_type}' }</b>\n"
        f"{RLM}🏷️ الهدف: <b>{ '{title}' }</b>\n"
        f"{RLM}💎 المكافأة: <b>+{ '{reward}' }</b> نقطة\n"
        f"{RLM}📊 التقدم: <b>{ '{completed}' } / { '{target}' }</b>\n\n"
        f"{RLM}📝 <b>المطلوب:</b> { '{instruction}' }"
    ),
    "vip_badge": f"{RLM}⭐ [حملة VIP مميزة] ",
    "instr_channel_join": f"{RLM}اشترك في القناة عبر الزر بالأسفل، ثم اضغط «تحقق» لاستلام النقط فوراً.",
    "instr_group_join": f"{RLM}انضم للجروب عبر الزر بالأسفل، ثم اضغط «تحقق» لاستلام النقط فوراً.",
    "instr_reaction": f"{RLM}تفاعل بريأكشن (إيموجي) على البوست المحدد عبر الزر، ثم اضغط «تحقق» فوراً.",
    "instr_poll_vote": f"{RLM}صوّت في الاستفتاء غير المجهول عبر الزر، ثم اضغط «تحقق» فوراً.",
    "instr_comment": f"{RLM}أرسل تعليقاً مناسباً داخل الجروب عبر الزر، ثم اضغط «تحقق» فوراً.",
    "instr_boost": f"{RLM}قم بعمل Boost للقناة (لمشتركي Premium) عبر الزر، ثم اضغط «تحقق» فوراً.",

    "btn_open_task": f"{RLM}🔗 فتح الرابط وتنفيذ المهمة",
    "btn_verify_task": f"{RLM}✅ تحقق واستلم النقط",
    "btn_skip_task": f"{RLM}⏭️ تخطي",
    "btn_report_task": f"{RLM}🚨 إبلاغ",
    "btn_next_task": f"{RLM}➡️ المهمة التالية",

    "verify_success": (
        f"{RLM}🎉 <b>تم التحقق بنجاح!</b>\n"
        f"{RLM}➕ أُضيف لرصيدك: <b>+{ '{reward}' }</b> نقطة\n"
        f"{RLM}💰 رصيدك الحالي: <b>{ '{balance}' }</b> نقطة"
    ),
    "verify_failed": f"{RLM}❌ لم يتم رصد التنفيذ بعد! تأكد من إتمام المطلوب بالكامل ثم أعد المحاولة.",
    "verify_bot_not_admin": (
        f"{RLM}⚠️ تم إيقاف هذه الحملة تلقائياً لأن البوت لم يعد أدمن في القناة/الجروب.\n"
        f"{RLM}يمكنك الانتقال للمهمة التالية."
    ),
    "verify_already_done": f"{RLM}ℹ️ لقد نفّذت هذه المهمة بالفعل من قبل.",
    "verify_campaign_ended": f"{RLM}ℹ️ هذه الحملة اكتملت أو تم إيقافها.",
    "rate_limit_minute": f"{RLM}⏱️ لقد وصلت للحد الأقصى للمهام في الدقيقة ({ '{limit}' }). انتظر لحظة وحاول مجدداً.",
    "rate_limit_hour": f"{RLM}⏱️ لقد وصلت للحد الأقصى للمهام في الساعة ({ '{limit}' }). عد لاحقاً.",
    "task_skipped": f"{RLM}⏭️ تم تخطي المهمة.",
    "report_choose_reason": f"{RLM}🚨 <b>اختر سبب الإبلاغ عن المهمة #{ '{campaign_id}' }:</b>",
    "report_reason_deleted": f"{RLM}🗑️ القناة محذوفة أو غير موجودة",
    "report_reason_broken": f"{RLM}🔗 الرابط لا يعمل",
    "report_reason_no_admin": f"{RLM}🤖 تم إزالة البوت من الأدمن",
    "report_reason_spam": f"{RLM}🚫 محتوى مخالف أو احتيالي",
    "report_submitted": f"{RLM}✅ شكراً لك! تم استلام بلاغك ومراجعته تلقائياً، ولن تظهر لك هذه المهمة مجدداً.",

    # ─── Referrals ───
    "referral_panel": (
        f"{RLM}🤝 <b>نظام الإحالة ودعوة الأصدقاء</b>\n\n"
        f"{RLM}🔗 رابط الدعوة الخاص بك:\n<code>{ '{ref_link}' }</code>\n\n"
        f"{RLM}🎁 مكافأة أول مهمة لكل صديق: <b>+{ '{first_bonus}' }</b> نقطة\n"
        f"{RLM}📈 نسبتك من أرباح أصدقائك: <b>{ '{percent}' }%</b>\n\n"
        f"{RLM}👥 إجمالي المدعوين: <b>{ '{total}' }</b>\n"
        f"{RLM}✅ المدعوون النشطون: <b>{ '{active}' }</b>\n"
        f"{RLM}💰 إجمالي أرباحك من الإحالات: <b>{ '{earned}' }</b> نقطة"
    ),
    "referral_reward_notify": (
        f"{RLM}🎉 <b>مكافأة إحالة جديدة!</b>\n"
        f"{RLM}أكمل أحد أصدقائك مهمة وحصلت على <b>+{ '{amount}' }</b> نقطة!"
    ),

    # ─── Wallet & Ledger ───
    "wallet_summary": (
        f"{RLM}💰 <b>محفظتك وسجل المعاملات</b>\n\n"
        f"{RLM}🟢 الرصيد المتاح: <b>{ '{points}' }</b> نقطة\n"
        f"{RLM}🟡 النقط المعلقة: <b>{ '{pending}' }</b> نقطة\n"
        f"{RLM}🔴 النقط المخصومة (مخالفات): <b>{ '{deducted}' }</b> نقطة\n"
        f"{RLM}📈 إجمالي المكتسب: <b>{ '{earned}' }</b> | 📉 المصروف: <b>{ '{spent}' }</b>\n\n"
        f"{RLM}📜 <b>آخر المعاملات:</b>\n{ '{history}' }"
    ),
    "wallet_no_history": f"{RLM}لا توجد معاملات مسجلة بعد.",
    "tx_task_reward": f"{RLM}🎯 مكافأة مهمة",
    "tx_daily_bonus": f"{RLM}🎁 بونص يومي",
    "tx_referral_bonus": f"{RLM}🤝 مكافأة إحالة",
    "tx_referral_commission": f"{RLM}📈 عمولة إحالة",
    "tx_campaign_create": f"{RLM}📢 إنشاء حملة",
    "tx_campaign_vip": f"{RLM}⭐ تثبيت VIP",
    "tx_campaign_refund": f"{RLM}↩️ استرداد حملة",
    "tx_topup_stars": f"{RLM}⭐ شحن Telegram Stars",
    "tx_topup_local": f"{RLM}💳 شحن محلي",
    "tx_early_leave_penalty": f"{RLM}⚠️ خصم مغادرة مبكرة",
    "tx_admin_adjust": f"{RLM}🛠️ تعديل من الإدارة",
    "tx_ad_reward": f"{RLM}🎬 مكافأة إعلان",

    # ─── Buy Points (Monetization) ───
    "buy_points_menu": (
        f"{RLM}💳 <b>شراء نقط لتشغيل حملاتك</b>\n\n"
        f"{RLM}اختر وسيلة الدفع المناسبة لك:\n"
        f"{RLM}• ⭐ <b>Telegram Stars</b>: دفع فوري وأوتوماتيك داخل تيليجرام.\n"
        f"{RLM}• 📱 <b>فودافون كاش / إنستاباي</b>: تحويل محلي مع تفعيل سريع بعد رفع الإيصال."
    ),
    "btn_pay_stars": f"{RLM}⭐ شراء بـ Telegram Stars",
    "btn_pay_vfcash": f"{RLM}📱 فودافون كاش",
    "btn_pay_instapay": f"{RLM}🏦 إنستاباي (InstaPay)",
    "choose_package": f"{RLM}📦 <b>اختر الباقة المناسبة:</b>",
    "stars_invoice_title": f"{RLM}شحن { '{points}' } نقطة",
    "stars_invoice_desc": f"{RLM}إضافة فورية لـ { '{points}' } نقطة إلى محفظتك داخل البوت.",
    "stars_payment_success": (
        f"{RLM}✅ <b>تم الدفع بنجاح عبر Telegram Stars!</b>\n"
        f"{RLM}➕ أُضيف لرصيدك: <b>+{ '{points}' }</b> نقطة\n"
        f"{RLM}💰 رصيدك الجديد: <b>{ '{balance}' }</b> نقطة"
    ),
    "local_payment_instructions": (
        f"{RLM}💳 <b>تعليمات الدفع عبر { '{method}' }</b>\n\n"
        f"{RLM}📦 الباقة: <b>{ '{points}' }</b> نقطة\n"
        f"{RLM}💵 المبلغ المطلوب: <b>{ '{price}' }</b>\n"
        f"{RLM}📌 بيانات التحويل:\n<code>{ '{account}' }</code>\n\n"
        f"{RLM}📸 بعد التحويل، أرسل <b>صورة إيصال التحويل (Screenshot)</b> هنا مباشرة."
    ),
    "local_receipt_received": (
        f"{RLM}✅ <b>تم استلام إيصال الدفع بنجاح!</b>\n"
        f"{RLM}رقم الطلب: <b>#{ '{req_id}' }</b>\n"
        f"{RLM}سيقوم الأدمن بمراجعته وتفعيل النقط فوراً."
    ),
    "local_receipt_need_photo": f"{RLM}📸 يرجى إرسال صورة الإيصال (Photo) وليس نصاً، أو اضغط إلغاء.",
    "topup_approved_user": (
        f"{RLM}🎉 <b>تمت الموافقة على طلب الشحن #{ '{req_id}' }!</b>\n"
        f"{RLM}➕ أُضيف لرصيدك: <b>+{ '{points}' }</b> نقطة\n"
        f"{RLM}💰 رصيدك الحالي: <b>{ '{balance}' }</b> نقطة"
    ),
    "topup_rejected_user": (
        f"{RLM}❌ <b>تم رفض طلب الشحن #{ '{req_id}' }.</b>\n"
        f"{RLM}يرجى التأكد من صحة الإيصال والمحاولة مجدداً أو التواصل مع الإدارة."
    ),
    "watch_ad_info": (
        f"{RLM}🎬 <b>شاهد إعلان واكسب نقط</b>\n\n"
        f"{RLM}احصل على <b>+{ '{reward}' }</b> نقطة مقابل كل إعلان تشاهده عبر واجهة Mini App (Adsgram)."
    ),
    "watch_ad_unavailable": f"{RLM}ℹ️ ميزة مشاهدة الإعلانات غير مفعّلة حالياً من الإدارة.",
    "btn_open_mini_app": f"{RLM}🚀 فتح واجهة الإعلانات",

    # ─── Advertiser Panel & Auto-Link ───
    "advertiser_menu": (
        f"{RLM}📢 <b>لوحة المعلن وإدارة الحملات</b>\n\n"
        f"{RLM}💰 رصيدك الحالي: <b>{ '{points}' }</b> نقطة\n"
        f"{RLM}📡 قنواتك وجروباتك المربوطة: <b>{ '{chats_count}' }</b>\n\n"
        f"{RLM}يمكنك ربط قناتك أو جروبك بضغطتين فقط دون نسخ أي IDs!"
    ),
    "btn_link_channel": f"{RLM}➕ ربط قناة (بضغطتين)",
    "btn_link_group": f"{RLM}➕ ربط جروب (بضغطتين)",
    "btn_create_campaign": f"{RLM}🚀 إنشاء حملة جديدة",
    "btn_my_campaigns": f"{RLM}📊 إدارة حملاتي",
    "btn_my_chats": f"{RLM}📡 قنواتي المربوطة",

    "chat_linked_notify": (
        f"{RLM}✅ <b>تم ربط { '{title}' } بنجاح تلقائياً!</b>\n"
        f"{RLM}الرابط: { '{url}' }\n"
        f"{RLM}يمكنك الآن إنشاء حملة إعلانية لها من قائمة «المعلن»."
    ),
    "chat_admin_removed_notify": (
        f"{RLM}⚠️ <b>تنبيه مهم!</b>\n"
        f"{RLM}تمت إزالة البوت من قائمة الأدمن في <b>{ '{title}' }</b>.\n"
        f"{RLM}تم إيقاف الحملات النشطة عليها تلقائياً ({ '{count}' } حملة) لحماية رصيدك."
    ),
    "no_linked_chats": (
        f"{RLM}📡 ليس لديك أي قنوات أو جروبات مربوطة بعد.\n"
        f"{RLM}اضغط على «ربط قناة» أو «ربط جروب» لإضافة البوت كأدمن وسيلتقطها تلقائياً!"
    ),
    "linked_chats_list": f"{RLM}📡 <b>قنواتك وجروباتك المربوطة:</b>\n\n{ '{items}' }",

    # ─── Create Campaign Wizard ───
    "camp_choose_chat": f"{RLM}1️⃣ <b>اختر القناة أو الجروب المستهدف للحملة:</b>",
    "camp_choose_type": f"{RLM}2️⃣ <b>اختر نوع المهمة المطلوبة لـ { '{title}' }:</b>",
    "camp_ask_post_link": (
        f"{RLM}📎 <b>أرسل رابط البوست أو الرسالة المستهدفة</b>\n"
        f"{RLM}(مثال: <code>https://t.me/channel/123</code>)\n"
        f"{RLM}أو قم بعمل Forward للبوست/الاستفتاء هنا مباشرة."
    ),
    "camp_invalid_post": f"{RLM}❌ لم نتمكن من قراءة رقم البوست. أرسل رابط رسالة صحيح أو أعد توجيه البوست هنا.",
    "camp_ask_count": (
        f"{RLM}3️⃣ <b>أدخل العدد المطلوب تنفيذه</b>\n"
        f"{RLM}(الحد الأدنى: <b>{ '{min_count}' }</b> | الحد الأقصى: <b>{ '{max_count}' }</b>)"
    ),
    "camp_invalid_count": f"{RLM}❌ يرجى إدخال رقم صحيح بين { '{min_count}' } و { '{max_count}' }.",
    "camp_ask_price": (
        f"{RLM}4️⃣ <b>أدخل سعر المهمة الواحدة (بالنقط)</b>\n"
        f"{RLM}الحد الأدنى لهذا النوع: <b>{ '{min_price}' }</b> نقطة.\n"
        f"{RLM}عمولة البوت الحالية: <b>{ '{commission}' }%</b> (كلما رفعت السعر زادت سرعة التنفيذ)."
    ),
    "camp_invalid_price": f"{RLM}❌ يرجى إدخال سعر صحيح لا يقل عن { '{min_price}' } نقطة.",
    "camp_ask_vip": (
        f"{RLM}5️⃣ <b>هل تريد تثبيت الحملة في أول القائمة (VIP Priority)؟</b>\n"
        f"{RLM}تكلفة التثبيت الإضافية: <b>+{ '{vip_fee}' }</b> نقطة (تُظهر حملتك أولاً وتنتهي أسرع)."
    ),
    "btn_vip_yes": f"{RLM}⭐ نعم، تثبيت VIP (+{ '{vip_fee}' } نقطة)",
    "btn_vip_no": f"{RLM}عادي (بدون تثبيت)",
    "camp_confirm": (
        f"{RLM}📋 <b>مراجعة تفاصيل الحملة قبل التأكيد</b>\n\n"
        f"{RLM}🏷️ القناة/الجروب: <b>{ '{title}' }</b>\n"
        f"{RLM}📌 نوع المهمة: <b>{ '{task_type}' }</b>\n"
        f"{RLM}🔢 العدد المطلوب: <b>{ '{count}' }</b>\n"
        f"{RLM}💵 سعر المعلن للواحدة: <b>{ '{unit_price}' }</b> نقطة\n"
        f"{RLM}💎 مكافأة المنفّذ للواحدة: <b>{ '{reward}' }</b> نقطة\n"
        f"{RLM}⭐ تثبيت VIP: <b>{ '{vip_text}' }</b>\n"
        f"{RLM}━━━━━━━━━━━━━━\n"
        f"{RLM}💰 <b>التكلفة الإجمالية: { '{total_cost}' } نقطة</b>\n"
        f"{RLM}👛 رصيدك الحالي: <b>{ '{balance}' }</b> نقطة"
    ),
    "yes": f"{RLM}نعم",
    "no": f"{RLM}لا",
    "btn_confirm_launch": f"{RLM}✅ تأكيد وخصم النقط وإطلاق الحملة",
    "camp_insufficient_balance": (
        f"{RLM}❌ رصيدك غير كافٍ لإطلاق هذه الحملة!\n"
        f"{RLM}المطلوب: <b>{ '{total_cost}' }</b> نقطة | رصيدك: <b>{ '{balance}' }</b> نقطة.\n"
        f"{RLM}يمكنك جمع نقط من المهام أو شراء نقط مباشرة."
    ),
    "camp_created_success": (
        f"{RLM}🚀 <b>تم إطلاق الحملة #{ '{campaign_id}' } بنجاح!</b>\n"
        f"{RLM}ستظهر الآن للمستخدمين فوراً ويمكنك متابعة تقدمها من «إدارة حملاتي»."
    ),

    # ─── Manage Advertiser Campaigns ───
    "no_campaigns": f"{RLM}📭 ليس لديك أي حملات حالياً.",
    "my_campaigns_header": f"{RLM}📊 <b>حملاتك الإعلانية:</b>\nاختر حملة لعرض التفاصيل أو التحكم بها:",
    "campaign_detail": (
        f"{RLM}📢 <b>حملة #{ '{campaign_id}' }</b> { '{vip_badge}' }\n"
        f"{RLM}🏷️ الهدف: <b>{ '{title}' }</b>\n"
        f"{RLM}📌 النوع: <b>{ '{task_type}' }</b>\n"
        f"{RLM}📍 الحالة: <b>{ '{status}' }</b>\n"
        f"{RLM}📈 المنفّذ: <b>{ '{completed}' } / { '{target}' }</b> (المتبقي: <b>{ '{remaining}' }</b>)\n"
        f"{RLM}💰 المتبقي من الميزانية: <b>{ '{budget}' }</b> نقطة"
    ),
    "status_active": f"{RLM}🟢 نشطة",
    "status_paused": f"{RLM}🟡 متوقفة مؤقتاً",
    "status_completed": f"{RLM}✅ مكتملة",
    "status_cancelled": f"{RLM}❌ ملغاة",
    "status_admin_removed": f"{RLM}⚠️ متوقفة (البوت ليس أدمن)",
    "status_frozen": f"{RLM}🧊 مجمدة من الإدارة",
    "btn_pause_camp": f"{RLM}⏸️ إيقاف مؤقت",
    "btn_resume_camp": f"{RLM}▶️ استئناف",
    "btn_cancel_camp": f"{RLM}🗑️ إلغاء واسترداد المتبقي",
    "camp_paused_ok": f"{RLM}⏸️ تم إيقاف الحملة مؤقتاً.",
    "camp_resumed_ok": f"{RLM}▶️ تم استئناف الحملة بنجاح.",
    "camp_cancelled_refund": (
        f"{RLM}✅ تم إلغاء الحملة #{ '{campaign_id}' }.\n"
        f"{RLM}↩️ تم استرداد <b>+{ '{refund}' }</b> نقطة إلى رصيدك تلقائياً."
    ),

    # ─── Anti-Cheat / Early Leave ───
    "early_leave_penalty_notify": (
        f"{RLM}⚠️ <b>تنبيه مخالفة: مغادرة مبكرة!</b>\n\n"
        f"{RLM}تم رصد مغادرتك لـ <b>{ '{title}' }</b> قبل انتهاء المدة المطلوبة.\n"
        f"{RLM}🔻 تم خصم: <b>-{ '{points}' }</b> نقطة من رصيدك.\n"
        f"{RLM}⚠️ عدد التحذيرات الحالية: <b>{ '{warnings}' } / { '{max_warnings}' }</b>"
    ),
    "early_leave_banned_notify": (
        f"{RLM}🚫 <b>تم حظرك مؤقتاً لمدة { '{hours}' } ساعة</b> بسبب تكرار المغادرة المبكرة للقنوات."
    ),

    # ─── Admin Panel ───
    "admin_only": f"{RLM}🚫 هذا القسم مخصص للأدمن فقط.",
    "admin_dashboard": (
        f"{RLM}🛡️ <b>لوحة تحكم الأدمن</b>\n\n"
        f"{RLM}👥 إجمالي المستخدمين: <b>{ '{total_users}' }</b>\n"
        f"{RLM}🟢 النشطون آخر 24 ساعة: <b>{ '{active_today}' }</b>\n"
        f"{RLM}📢 الحملات الجارية: <b>{ '{active_campaigns}' }</b>\n"
        f"{RLM}✅ إجمالي المهام المنفّذة: <b>{ '{total_completions}' }</b>\n"
        f"{RLM}💰 النقط المتداولة: <b>{ '{points_in_circulation}' }</b>\n"
        f"{RLM}⭐ مبيعات Telegram Stars: <b>{ '{stars_sales}' }</b> نجمة\n"
        f"{RLM}💵 المبيعات المحلية: <b>{ '{local_sales}' }</b> جنيه\n"
        f"{RLM}⏳ طلبات شحن معلقة: <b>{ '{pending_topups}' }</b>"
    ),
    "btn_admin_topups": f"{RLM}💳 طلبات الشحن ({ '{count}' })",
    "btn_admin_users": f"{RLM}👤 إدارة المستخدمين",
    "btn_admin_campaigns": f"{RLM}📢 إدارة الحملات",
    "btn_admin_broadcast": f"{RLM}📣 رسالة جماعية",
    "btn_admin_settings": f"{RLM}⚙️ إعدادات البوت",
    "btn_admin_refresh": f"{RLM}🔄 تحديث الإحصائيات",

    "admin_new_topup_alert": (
        f"{RLM}🔔 <b>طلب شحن محلي جديد #{ '{req_id}' }</b>\n"
        f"{RLM}👤 المستخدم: <code>{ '{user_id}' }</code> ({ '{name}' })\n"
        f"{RLM}💳 الطريقة: <b>{ '{method}' }</b>\n"
        f"{RLM}📦 النقط: <b>{ '{points}' }</b> نقطة\n"
        f"{RLM}💵 المبلغ: <b>{ '{price}' }</b>"
    ),
    "btn_approve_topup": f"{RLM}✅ موافقة وإضافة النقط",
    "btn_reject_topup": f"{RLM}❌ رفض الطلب",
    "admin_no_pending_topups": f"{RLM}✅ لا توجد طلبات شحن معلقة حالياً.",
    "admin_topup_approved_done": f"{RLM}✅ تمت الموافقة على الطلب #{ '{req_id}' } وإضافة { '{points}' } نقطة.",
    "admin_topup_rejected_done": f"{RLM}❌ تم رفض الطلب #{ '{req_id}' }.",

    "admin_ask_user_query": f"{RLM}👤 أرسل <b>معرّف المستخدم (ID)</b> أو <b>@username</b> للفحص والإدارة:",
    "admin_user_not_found": f"{RLM}❌ لم يتم العثور على مستخدم بهذا المعرف.",
    "admin_user_card": (
        f"{RLM}👤 <b>ملف المستخدم</b>\n\n"
        f"{RLM}🆔 المعرف: <code>{ '{user_id}' }</code>\n"
        f"{RLM}📛 الاسم: <b>{ '{name}' }</b> ({ '{username}' })\n"
        f"{RLM}🌐 اللغة: <b>{ '{lang}' }</b>\n"
        f"{RLM}💰 الرصيد: <b>{ '{points}' }</b> نقطة (مخصوم: { '{deducted}' })\n"
        f"{RLM}⚠️ التحذيرات: <b>{ '{warnings}' }</b>\n"
        f"{RLM}🚫 محظور: <b>{ '{banned}' }</b>"
    ),
    "btn_admin_ban": f"{RLM}🚫 حظر المستخدم",
    "btn_admin_unban": f"{RLM}✅ فك الحظر",
    "btn_admin_adjust_pts": f"{RLM}💰 تعديل الرصيد (+/-)",
    "admin_ask_adjust_amount": f"{RLM}💰 أرسل عدد النقط للإضافة (مثل <code>500</code>) أو للخصم (مثل <code>-200</code>):",
    "admin_invalid_number": f"{RLM}❌ يرجى إدخال رقم صحيح.",
    "admin_user_updated": f"{RLM}✅ تم تحديث حساب المستخدم بنجاح. الرصيد الحالي: <b>{ '{points}' }</b> نقطة.",

    "admin_campaigns_header": f"{RLM}📢 <b>إدارة الحملات (مرتبة حسب البلاغات والأحدث):</b>",
    "btn_admin_stop_refund": f"{RLM}↩️ إيقاف وإرجاع الرصيد",
    "btn_admin_freeze": f"{RLM}🧊 حذف وتجميد الرصيد",
    "admin_camp_action_done": f"{RLM}✅ تم تنفيذ الإجراء على الحملة #{ '{campaign_id}' } (المسترد: { '{refund}' } نقطة).",

    "admin_ask_broadcast": f"{RLM}📣 أرسل الرسالة الجماعية التي تريد إرسالها لجميع المستخدمين (نص أو صورة مع وصف):",
    "admin_broadcast_started": f"{RLM}🚀 جارٍ إرسال الرسالة الجماعية إلى <b>{ '{total}' }</b> مستخدم...",
    "admin_broadcast_done": f"{RLM}✅ اكتمل الإرسال الجماعي!\n{RLM}📨 نجح: <b>{ '{sent}' }</b> | ❌ فشل: <b>{ '{failed}' }</b>",

    "admin_settings_header": (
        f"{RLM}⚙️ <b>إعدادات البوت الديناميكية (بدون تعديل الكود)</b>\n"
        f"{RLM}اضغط على أي إعداد لتعديل قيمته فوراً:"
    ),
    "admin_setting_ask_value": (
        f"{RLM}✏️ <b>تعديل الإعداد:</b> <code>{ '{key}' }</code>\n"
        f"{RLM}القيمة الحالية: <code>{ '{current}' }</code>\n\n"
        f"{RLM}أرسل القيمة الجديدة الآن:"
    ),
    "admin_setting_saved": f"{RLM}✅ تم تحديث الإعداد <code>{ '{key}' }</code> إلى <code>{ '{value}' }</code> بنجاح!",

    # ─── New Growth & Power Features ───
    "btn_promo_code": f"{RLM}🎟️ كود هدية",
    "btn_leaderboard": f"{RLM}🏆 المتصدرون",
    "btn_p2p_transfer": f"{RLM}💸 تحويل نقط",
    "btn_reset_skipped": f"{RLM}🔄 إظهار المهام المتخطاة",
    "reset_skipped_done": f"{RLM}✅ تم إعادة إظهار <b>{ '{count}' }</b> مهمة متخطاة.",

    "tx_promo_code": f"{RLM}🎟️ كود هدية",
    "tx_p2p_send": f"{RLM}💸 تحويل صادر",
    "tx_p2p_receive": f"{RLM}📥 تحويل وارد",

    "promo_ask_code": f"{RLM}🎟️ <b>أدخل كود الهدية أو الكود الترويجي الآن:</b>",
    "promo_redeem_ok": (
        f"{RLM}🎉 <b>تم تفعيل الكود <code>{ '{code}' }</code> بنجاح!</b>\n"
        f"{RLM}➕ أُضيف لرصيدك: <b>+{ '{reward}' }</b> نقطة\n"
        f"{RLM}💰 رصيدك الجديد: <b>{ '{balance}' }</b> نقطة"
    ),
    "promo_invalid": f"{RLM}❌ الكود غير صحيح أو منتهي الصلاحية.",
    "promo_exhausted": f"{RLM}⚠️ تم استنفاد الحد الأقصى لاستخدام هذا الكود.",
    "promo_already_used": f"{RLM}ℹ️ لقد استخدمت هذا الكود بالفعل من قبل.",

    "p2p_ask_recipient": (
        f"{RLM}💸 <b>تحويل نقط لصديق</b>\n\n"
        f"{RLM}💰 رصيدك المتاح: <b>{ '{balance}' }</b> نقطة\n"
        f"{RLM}📊 عمولة التحويل: <b>{ '{fee_percent}' }%</b> | الحد الأدنى: <b>{ '{min_amount}' }</b> نقطة\n\n"
        f"{RLM}أرسل <b>معرّف المستخدم (ID)</b> أو <b>@username</b> للمستلم:"
    ),
    "p2p_ask_amount": (
        f"{RLM}👤 المستلم: <b>{ '{name}' }</b>\n"
        f"{RLM}أدخل عدد النقط التي تريد تحويلها (الحد الأدنى: <b>{ '{min_amount}' }</b>):"
    ),
    "p2p_self_error": f"{RLM}❌ لا يمكنك تحويل نقط لنفسك.",
    "p2p_below_min": f"{RLM}❌ الحد الأدنى للتحويل هو <b>{ '{min_amount}' }</b> نقطة.",
    "p2p_insufficient": f"{RLM}❌ رصيدك غير كافٍ. رصيدك الحالي: <b>{ '{balance}' }</b> نقطة.",
    "p2p_success_sender": (
        f"{RLM}✅ <b>تم التحويل بنجاح!</b>\n"
        f"{RLM}👤 إلى: <b>{ '{name}' }</b>\n"
        f"{RLM}💸 المبلغ المخصوم: <b>{ '{sent}' }</b> نقطة (العمولة: { '{fee}' })\n"
        f"{RLM}📥 وصل للمستلم: <b>{ '{received}' }</b> نقطة\n"
        f"{RLM}💰 رصيدك الجديد: <b>{ '{balance}' }</b> نقطة"
    ),
    "p2p_success_recipient": (
        f"{RLM}📥 <b>استلمت تحويلاً جديداً!</b>\n"
        f"{RLM}👤 من: <b>{ '{name}' }</b>\n"
        f"{RLM}➕ النقط المستلمة: <b>+{ '{received}' }</b> نقطة\n"
        f"{RLM}💰 رصيدك الحالي: <b>{ '{balance}' }</b> نقطة"
    ),

    "tier_bronze": f"{RLM}🥉 برونزي (×1.0 بونص يومي)",
    "tier_silver": f"{RLM}🥈 فضي (×1.25 بونص يومي)",
    "tier_gold": f"{RLM}🥇 ذهبي (×1.5 بونص يومي)",
    "tier_diamond": f"{RLM}💎 ماسي (×2.0 بونص يومي)",
    "leaderboard_header": (
        f"{RLM}🏆 <b>لوحة المتصدرين ومستواك</b>\n\n"
        f"{RLM}🎖️ مستواك الحالي: <b>{ '{tier_label}' }</b>\n"
        f"{RLM}✅ مهامك المكتملة: <b>{ '{completed_tasks}' }</b>{ '{next_info}' }\n\n"
        f"{RLM}🔥 <b>أعلى 10 جامعي نقط:</b>\n{ '{earners}' }\n\n"
        f"{RLM}🤝 <b>أعلى الداعين للأصدقاء:</b>\n{ '{referrers}' }"
    ),
    "leaderboard_next_tier": f" (المستوى التالي عند { '{next_at}' } مهمة)",
    "leaderboard_empty": f"{RLM}لا توجد بيانات بعد.",

    "campaign_completed_alert": (
        f"{RLM}🎉 <b>تهانينا! اكتملت حملتك #{ '{campaign_id}' } بنسبة 100%!</b>\n\n"
        f"{RLM}🏷️ القناة/الجروب: <b>{ '{title}' }</b>\n"
        f"{RLM}✅ تم تنفيذ كامل العدد المطلوب: <b>{ '{target_count}' }</b>\n\n"
        f"{RLM}يمكنك إطلاق حملة جديدة في أي وقت من قائمة «المعلن»."
    ),

    "btn_admin_promos": f"{RLM}🎟️ أكواد الهدايا",
    "btn_admin_backup": f"{RLM}💾 نسخة احتياطية / CSV",
    "admin_promos_header": (
        f"{RLM}🎟️ <b>إدارة أكواد الهدايا والخصم</b>\n\n"
        "{items}\n\n"
        f"{RLM}لإنشاء كود جديد، أرسل بالصيغة:\n<code>CODE POINTS MAX_USES</code>\n"
        f"{RLM}مثال: <code>WELCOME50 50 100</code>"
    ),
    "admin_promo_created": f"{RLM}✅ تم إنشاء كود الهدية <code>{ '{code}' }</code> (+{ '{points}' } نقطة، بحد أقصى { '{max_uses}' } استخدام).",
    "admin_promo_bad_format": f"{RLM}❌ صيغة غير صحيحة. استخدم: <code>CODE POINTS MAX_USES</code> (مثال: <code>GIFT50 50 100</code>).",
    "admin_backup_sent": f"{RLM}💾 تم إرسال تقرير المستخدمين (CSV) والنسخة الاحتياطية لقاعدة البيانات.",
}
