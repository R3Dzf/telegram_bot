from __future__ import annotations

STRINGS: dict[str, str] = {
    # ─── Language & Onboarding ───
    "choose_language": (
        "🌐 <b>Choisissez votre langue préférée</b>\n"
        "Choose your preferred language\n"
        "اختر لغتك المفضلة"
    ),
    "lang_saved": "✅ La langue française a été enregistrée avec succès.",
    "welcome_new": (
        "👋 <b>Bienvenue, {name} !</b>\n\n"
        "Votre compte et votre portefeuille de points ont été créés instantanément.\n"
        "💰 Solde actuel : <b>{points}</b> pts\n\n"
        "Choisissez une option ci-dessous pour gagner des points ou lancer une campagne :"
    ),
    "welcome_back": (
        "👋 <b>Bon retour, {name} !</b>\n\n"
        "💰 Solde actuel : <b>{points}</b> pts\n"
        "Choisissez une option dans le menu :"
    ),
    "referral_bound": "🎁 Votre compte a été lié à l'invitation de votre ami ! Dès votre première tâche terminée, il recevra sa récompense.",
    "banned_notice": "🚫 Votre compte est actuellement banni.\nMotif : {reason}",
    "temp_banned_notice": "⏳ Votre compte est temporairement suspendu jusqu'au : {until}\nMotif : {reason}",
    "force_sub_required": (
        "📢 <b>Veuillez d'abord rejoindre les canaux obligatoires suivants pour utiliser le bot :</b>\n\n"
        "{channels}\n\n"
        "Après avoir rejoint, appuyez sur le bouton de vérification ci-dessous."
    ),
    "force_sub_not_joined": "❌ Vous n'avez pas encore rejoint tous les canaux obligatoires.",
    "btn_check_force_sub": "✅ J'ai rejoint — Vérifier",

    # ─── Main Menu Buttons ───
    "btn_earn": "🎯 Gagner des points (Tâches)",
    "btn_advertise": "📢 Annonceur (Mes campagnes)",
    "btn_wallet": "💰 Portefeuille & Historique",
    "btn_daily": "🎁 Bonus quotidien",
    "btn_referrals": "🤝 Parrainage",
    "btn_buy_points": "💳 Acheter des points",
    "btn_watch_ad": "🎬 Voir une pub & gagner",
    "btn_language": "🌐 Langue",
    "btn_admin": "🛡️ Panneau Admin",
    "btn_back_main": "🏠 Menu principal",
    "btn_cancel": "❌ Annuler",
    "action_cancelled": "❎ Action annulée.",

    # ─── Daily Bonus ───
    "daily_claimed": (
        "🎉 <b>Bonus quotidien récupéré !</b>\n"
        "➕ Crédité : <b>+{points}</b> pts\n"
        "🔥 Série en cours : <b>{streak}</b> jour(s)\n"
        "💰 Nouveau solde : <b>{balance}</b> pts"
    ),
    "daily_already_claimed": (
        "⏳ Vous avez déjà réclamé votre bonus quotidien.\n"
        "Revenez dans : <b>{hours}</b>h <b>{minutes}</b>min."
    ),

    # ─── Tasks (Normal User) ───
    "task_type_all": "📋 Toutes les tâches",
    "task_type_channel_join": "📢 Rejoindre un canal",
    "task_type_group_join": "👥 Rejoindre un groupe",
    "task_type_reaction": "❤️ Réaction sur un post",
    "task_type_poll_vote": "📊 Voter à un sondage",
    "task_type_comment": "💬 Commenter dans un groupe",
    "task_type_boost": "⚡ Booster un canal (Boost)",

    "tasks_filter_header": (
        "🎯 <b>Tâches disponibles</b>\n"
        "Choisissez une catégorie de tâches ou parcourez toutes les tâches actives :"
    ),
    "no_tasks_available": (
        "😴 Aucune tâche n'est disponible pour vous dans cette catégorie pour le moment.\n"
        "Revenez plus tard, essayez une autre catégorie ou invitez des amis !"
    ),
    "task_card": (
        "{vip_badge}<b>Tâche #{campaign_id}</b>\n"
        "📌 Type : <b>{task_type}</b>\n"
        "🏷️ Cible : <b>{title}</b>\n"
        "💎 Récompense : <b>+{reward}</b> pts\n"
        "📊 Progression : <b>{completed} / {target}</b>\n\n"
        "📝 <b>Instructions :</b> {instruction}"
    ),
    "vip_badge": "⭐ [Priorité VIP] ",
    "instr_channel_join": "Rejoignez le canal via le bouton ci-dessous, puis appuyez sur « Vérifier » pour recevoir vos points.",
    "instr_group_join": "Rejoignez le groupe via le bouton ci-dessous, puis appuyez sur « Vérifier » pour recevoir vos points.",
    "instr_reaction": "Réagissez avec un emoji sur la publication via le bouton ci-dessous, puis appuyez sur « Vérifier ».",
    "instr_poll_vote": "Votez au sondage non anonyme via le bouton ci-dessous, puis appuyez sur « Vérifier ».",
    "instr_comment": "Publiez un commentaire pertinent dans le groupe via le bouton ci-dessous, puis appuyez sur « Vérifier ».",
    "instr_boost": "Boostez le canal (Telegram Premium) via le bouton ci-dessous, puis appuyez sur « Vérifier ».",

    "btn_open_task": "🔗 Ouvrir le lien & exécuter",
    "btn_verify_task": "✅ Vérifier & réclamer",
    "btn_skip_task": "⏭️ Passer",
    "btn_report_task": "🚨 Signaler",
    "btn_next_task": "➡️ Tâche suivante",

    "verify_success": (
        "🎉 <b>Vérification réussie !</b>\n"
        "➕ Crédité : <b>+{reward}</b> pts\n"
        "💰 Solde actuel : <b>{balance}</b> pts"
    ),
    "verify_failed": "❌ Action non détectée ! Assurez-vous d'avoir bien complété la tâche puis réessayez.",
    "verify_bot_not_admin": (
        "⚠️ Cette campagne a été mise en pause automatiquement car le bot n'est plus administrateur de ce chat.\n"
        "Vous pouvez passer à la tâche suivante."
    ),
    "verify_already_done": "ℹ️ Vous avez déjà accompli cette tâche.",
    "verify_campaign_ended": "ℹ️ Cette campagne est déjà terminée ou en pause.",
    "rate_limit_minute": "⏱️ Limite de tâches par minute atteinte ({limit}). Patientez un instant et réessayez.",
    "rate_limit_hour": "⏱️ Limite horaire de tâches atteinte ({limit}). Revenez plus tard.",
    "task_skipped": "⏭️ Tâche passée.",
    "report_choose_reason": "🚨 <b>Sélectionnez le motif du signalement pour la tâche #{campaign_id} :</b>",
    "report_reason_deleted": "🗑️ Canal ou groupe supprimé",
    "report_reason_broken": "🔗 Lien invalide ou expiré",
    "report_reason_no_admin": "🤖 Le bot a été retiré des administrateurs",
    "report_reason_spam": "🚫 Contenu abusif ou spam",
    "report_submitted": "✅ Merci ! Votre signalement a été enregistré et cette tâche ne vous sera plus proposée.",

    # ─── Referrals ───
    "referral_panel": (
        "🤝 <b>Programme de parrainage</b>\n\n"
        "🔗 Votre lien d'invitation personnel :\n<code>{ref_link}</code>\n\n"
        "🎁 Bonus 1ʳᵉ tâche par ami : <b>+{first_bonus}</b> pts\n"
        "📈 Commission sur les gains : <b>{percent}%</b>\n\n"
        "👥 Total invités : <b>{total}</b>\n"
        "✅ Filleuls actifs : <b>{active}</b>\n"
        "💰 Gains totaux de parrainage : <b>{earned}</b> pts"
    ),
    "referral_reward_notify": (
        "🎉 <b>Nouvelle récompense de parrainage !</b>\n"
        "Un de vos filleuls a terminé une tâche et vous avez gagné <b>+{amount}</b> pts !"
    ),

    # ─── Wallet & Ledger ───
    "wallet_summary": (
        "💰 <b>Portefeuille & Historique</b>\n\n"
        "🟢 Solde disponible : <b>{points}</b> pts\n"
        "🟡 Points en attente : <b>{pending}</b> pts\n"
        "🔴 Points déduits (pénalités) : <b>{deducted}</b> pts\n"
        "📈 Total gagné : <b>{earned}</b> | 📉 Dépensé : <b>{spent}</b>\n\n"
        "📜 <b>Dernières transactions :</b>\n{history}"
    ),
    "wallet_no_history": "Aucune transaction enregistrée pour le moment.",
    "tx_task_reward": "🎯 Récompense de tâche",
    "tx_daily_bonus": "🎁 Bonus quotidien",
    "tx_referral_bonus": "🤝 Bonus de parrainage",
    "tx_referral_commission": "📈 Commission de parrainage",
    "tx_campaign_create": "📢 Création de campagne",
    "tx_campaign_vip": "⭐ Option VIP",
    "tx_campaign_refund": "↩️ Remboursement campagne",
    "tx_topup_stars": "⭐ Recharge Telegram Stars",
    "tx_topup_local": "💳 Recharge locale",
    "tx_early_leave_penalty": "⚠️ Pénalité départ anticipé",
    "tx_admin_adjust": "🛠️ Ajustement admin",
    "tx_ad_reward": "🎬 Récompense pub",

    # ─── Buy Points (Monetization) ───
    "buy_points_menu": (
        "💳 <b>Acheter des points pour vos campagnes</b>\n\n"
        "Choisissez un mode de paiement :\n"
        "• ⭐ <b>Telegram Stars</b> : paiement intégré et automatique.\n"
        "• 📱 <b>Vodafone Cash / InstaPay</b> : transfert local avec validation rapide après envoi du reçu."
    ),
    "btn_pay_stars": "⭐ Payer avec Telegram Stars",
    "btn_pay_vfcash": "📱 Vodafone Cash",
    "btn_pay_instapay": "🏦 InstaPay",
    "choose_package": "📦 <b>Choisissez un forfait :</b>",
    "stars_invoice_title": "Recharge de {points} points",
    "stars_invoice_desc": "Crédit immédiat de {points} points dans votre portefeuille.",
    "stars_payment_success": (
        "✅ <b>Paiement Telegram Stars réussi !</b>\n"
        "➕ Crédité : <b>+{points}</b> pts\n"
        "💰 Nouveau solde : <b>{balance}</b> pts"
    ),
    "local_payment_instructions": (
        "💳 <b>Instructions de paiement ({method})</b>\n\n"
        "📦 Forfait : <b>{points}</b> pts\n"
        "💵 Montant à régler : <b>{price}</b>\n"
        "📌 Coordonnées de transfert :\n<code>{account}</code>\n\n"
        "📸 Après le transfert, envoyez une <b>capture d'écran du reçu</b> directement ici."
    ),
    "local_receipt_received": (
        "✅ <b>Reçu de paiement bien reçu !</b>\n"
        "Demande n° <b>#{req_id}</b>\n"
        "Un administrateur va la valider et créditer vos points rapidement."
    ),
    "local_receipt_need_photo": "📸 Veuillez envoyer une photo du reçu de transfert, ou appuyez sur Annuler.",
    "topup_approved_user": (
        "🎉 <b>Demande de recharge #{req_id} approuvée !</b>\n"
        "➕ Crédité : <b>+{points}</b> pts\n"
        "💰 Solde actuel : <b>{balance}</b> pts"
    ),
    "topup_rejected_user": (
        "❌ <b>Demande de recharge #{req_id} refusée.</b>\n"
        "Veuillez vérifier les informations du reçu et réessayer ou contacter le support."
    ),
    "watch_ad_info": (
        "🎬 <b>Voir une pub & gagner des points</b>\n\n"
        "Gagnez <b>+{reward}</b> pts pour chaque publicité visionnée dans notre Mini App (Adsgram)."
    ),
    "watch_ad_unavailable": "ℹ️ Les récompenses publicitaires sont actuellement désactivées.",
    "btn_open_mini_app": "🚀 Ouvrir la Mini App",

    # ─── Advertiser Panel & Auto-Link ───
    "advertiser_menu": (
        "📢 <b>Espace Annonceur & Campagnes</b>\n\n"
        "💰 Solde actuel : <b>{points}</b> pts\n"
        "📡 Canaux/groupes liés : <b>{chats_count}</b>\n\n"
        "Liez votre canal ou groupe en deux clics — sans copier aucun identifiant !"
    ),
    "btn_link_channel": "➕ Lier un canal (2 clics)",
    "btn_link_group": "➕ Lier un groupe (2 clics)",
    "btn_create_campaign": "🚀 Créer une campagne",
    "btn_my_campaigns": "📊 Mes campagnes",
    "btn_my_chats": "📡 Mes chats liés",

    "chat_linked_notify": (
        "✅ <b>{title}</b> a été lié automatiquement !\n"
        "Lien : {url}\n"
        "Vous pouvez maintenant lancer une campagne depuis le menu « Annonceur »."
    ),
    "chat_admin_removed_notify": (
        "⚠️ <b>Alerte importante !</b>\n"
        "Le bot a été retiré des administrateurs de <b>{title}</b>.\n"
        "Les campagnes actives ({count}) ont été mises en pause automatiquement pour protéger votre budget."
    ),
    "no_linked_chats": (
        "📡 Vous n'avez encore aucun canal ou groupe lié.\n"
        "Appuyez sur « Lier un canal » ou « Lier un groupe » pour ajouter le bot en tant qu'admin !"
    ),
    "linked_chats_list": "📡 <b>Vos canaux et groupes liés :</b>\n\n{items}",

    # ─── Create Campaign Wizard ───
    "camp_choose_chat": "1️⃣ <b>Sélectionnez le canal ou groupe cible :</b>",
    "camp_choose_type": "2️⃣ <b>Choisissez le type de tâche pour {title} :</b>",
    "camp_ask_post_link": (
        "📎 <b>Envoyez le lien de la publication ou du message cible</b>\n"
        "(Exemple : <code>https://t.me/channel/123</code>)\n"
        "Ou transférez le post / sondage directement ici."
    ),
    "camp_invalid_post": "❌ Impossible d'extraire l'identifiant du message/sondage. Envoyez un lien valide ou transférez le post.",
    "camp_ask_count": (
        "3️⃣ <b>Entrez le nombre d'exécutions souhaité</b>\n"
        "(Min : <b>{min_count}</b> | Max : <b>{max_count}</b>)"
    ),
    "camp_invalid_count": "❌ Veuillez saisir un entier valide entre {min_count} et {max_count}.",
    "camp_ask_price": (
        "4️⃣ <b>Entrez le prix par exécution (en points)</b>\n"
        "Minimum pour ce type : <b>{min_price}</b> pts.\n"
        "Commission actuelle du bot : <b>{commission}%</b> (un prix plus élevé accélère la campagne)."
    ),
    "camp_invalid_price": "❌ Veuillez saisir un prix d'au moins {min_price} pts.",
    "camp_ask_vip": (
        "5️⃣ <b>Épingler la campagne en tête de liste (Priorité VIP) ?</b>\n"
        "Frais supplémentaires : <b>+{vip_fee}</b> pts (affichée en premier et terminée plus vite)."
    ),
    "btn_vip_yes": "⭐ Oui, Priorité VIP (+{vip_fee} pts)",
    "btn_vip_no": "Standard (sans épinglage)",
    "camp_confirm": (
        "📋 <b>Récapitulatif de la campagne</b>\n\n"
        "🏷️ Cible : <b>{title}</b>\n"
        "📌 Type : <b>{task_type}</b>\n"
        "🔢 Objectif : <b>{count}</b>\n"
        "💵 Prix annonceur / unité : <b>{unit_price}</b> pts\n"
        "💎 Récompense exécutant / unité : <b>{reward}</b> pts\n"
        "⭐ Priorité VIP : <b>{vip_text}</b>\n"
        "━━━━━━━━━━━━━━\n"
        "💰 <b>Coût total : {total_cost} pts</b>\n"
        "👛 Votre solde : <b>{balance}</b> pts"
    ),
    "yes": "Oui",
    "no": "Non",
    "btn_confirm_launch": "✅ Confirmer, débiter & lancer",
    "camp_insufficient_balance": (
        "❌ Solde insuffisant pour lancer cette campagne !\n"
        "Requis : <b>{total_cost}</b> pts | Votre solde : <b>{balance}</b> pts.\n"
        "Gagnez des points via les tâches ou achetez-en directement."
    ),
    "camp_created_success": (
        "🚀 <b>Campagne #{campaign_id} lancée avec succès !</b>\n"
        "Elle est désormais visible par les utilisateurs. Suivez-la dans « Mes campagnes »."
    ),

    # ─── Manage Advertiser Campaigns ───
    "no_campaigns": "📭 Vous n'avez aucune campagne pour le moment.",
    "my_campaigns_header": "📊 <b>Vos campagnes :</b>\nSélectionnez une campagne pour voir les détails ou la gérer :",
    "campaign_detail": (
        "📢 <b>Campagne #{campaign_id}</b> {vip_badge}\n"
        "🏷️ Cible : <b>{title}</b>\n"
        "📌 Type : <b>{task_type}</b>\n"
        "📍 Statut : <b>{status}</b>\n"
        "📈 Réalisé : <b>{completed} / {target}</b> (Restant : <b>{remaining}</b>)\n"
        "💰 Budget restant : <b>{budget}</b> pts"
    ),
    "status_active": "🟢 Active",
    "status_paused": "🟡 En pause",
    "status_completed": "✅ Terminée",
    "status_cancelled": "❌ Annulée",
    "status_admin_removed": "⚠️ En pause (Bot non admin)",
    "status_frozen": "🧊 Gelée par l'admin",
    "btn_pause_camp": "⏸️ Mettre en pause",
    "btn_resume_camp": "▶️ Reprendre",
    "btn_cancel_camp": "🗑️ Annuler & rembourser le reste",
    "camp_paused_ok": "⏸️ Campagne mise en pause.",
    "camp_resumed_ok": "▶️ Campagne relancée.",
    "camp_cancelled_refund": (
        "✅ Campagne #{campaign_id} annulée.\n"
        "↩️ <b>+{refund}</b> pts ont été remboursés automatiquement sur votre solde."
    ),

    # ─── Anti-Cheat / Early Leave ───
    "early_leave_penalty_notify": (
        "⚠️ <b>Alerte infraction : départ anticipé !</b>\n\n"
        "Vous avez quitté <b>{title}</b> avant la fin de la période requise.\n"
        "🔻 Déduit : <b>-{points}</b> pts de votre solde.\n"
        "⚠️ Avertissements : <b>{warnings} / {max_warnings}</b>"
    ),
    "early_leave_banned_notify": (
        "🚫 <b>Vous avez été temporairement banni pour {hours} heures</b> suite à des départs anticipés répétés."
    ),

    # ─── Admin Panel ───
    "admin_only": "🚫 Cette section est réservée aux administrateurs.",
    "admin_dashboard": (
        "🛡️ <b>Panneau d'administration</b>\n\n"
        "👥 Utilisateurs totaux : <b>{total_users}</b>\n"
        "🟢 Actifs (24h) : <b>{active_today}</b>\n"
        "📢 Campagnes actives : <b>{active_campaigns}</b>\n"
        "✅ Tâches accomplies : <b>{total_completions}</b>\n"
        "💰 Points en circulation : <b>{points_in_circulation}</b>\n"
        "⭐ Ventes Telegram Stars : <b>{stars_sales}</b> Stars\n"
        "💵 Ventes locales : <b>{local_sales}</b> EGP\n"
        "⏳ Recharges en attente : <b>{pending_topups}</b>"
    ),
    "btn_admin_topups": "💳 Recharges ({count})",
    "btn_admin_users": "👤 Gérer les utilisateurs",
    "btn_admin_campaigns": "📢 Gérer les campagnes",
    "btn_admin_broadcast": "📣 Diffusion globale",
    "btn_admin_settings": "⚙️ Paramètres du bot",
    "btn_admin_refresh": "🔄 Actualiser",

    "admin_new_topup_alert": (
        "🔔 <b>Nouvelle demande de recharge #{req_id}</b>\n"
        "👤 Utilisateur : <code>{user_id}</code> ({name})\n"
        "💳 Méthode : <b>{method}</b>\n"
        "📦 Points : <b>{points}</b> pts\n"
        "💵 Montant : <b>{price}</b>"
    ),
    "btn_approve_topup": "✅ Approuver & créditer",
    "btn_reject_topup": "❌ Refuser",
    "admin_no_pending_topups": "✅ Aucune demande de recharge en attente.",
    "admin_topup_approved_done": "✅ Demande #{req_id} approuvée et +{points} pts crédités.",
    "admin_topup_rejected_done": "❌ Demande #{req_id} refusée.",

    "admin_ask_user_query": "👤 Envoyez l'<b>ID numérique</b> ou le <b>@username</b> de l'utilisateur :",
    "admin_user_not_found": "❌ Aucun utilisateur trouvé.",
    "admin_user_card": (
        "👤 <b>Profil utilisateur</b>\n\n"
        "🆔 ID : <code>{user_id}</code>\n"
        "📛 Nom : <b>{name}</b> ({username})\n"
        "🌐 Langue : <b>{lang}</b>\n"
        "💰 Solde : <b>{points}</b> pts (Déduits : {deducted})\n"
        "⚠️ Avertissements : <b>{warnings}</b>\n"
        "🚫 Banni : <b>{banned}</b>"
    ),
    "btn_admin_ban": "🚫 Bannir",
    "btn_admin_unban": "✅ Débannir",
    "btn_admin_adjust_pts": "💰 Ajuster le solde (+/-)",
    "admin_ask_adjust_amount": "💰 Envoyez les points à ajouter (ex. <code>500</code>) ou retirer (ex. <code>-200</code>) :",
    "admin_invalid_number": "❌ Veuillez saisir un nombre entier valide.",
    "admin_user_updated": "✅ Utilisateur mis à jour. Solde actuel : <b>{points}</b> pts.",

    "admin_campaigns_header": "📢 <b>Gestion des campagnes (par signalements & récentes) :</b>",
    "btn_admin_stop_refund": "↩️ Arrêter & rembourser",
    "btn_admin_freeze": "🧊 Supprimer & geler le budget",
    "admin_camp_action_done": "✅ Action appliquée à la campagne #{campaign_id} (Remboursé : {refund} pts).",

    "admin_ask_broadcast": "📣 Envoyez le message à diffuser à tous les utilisateurs (texte ou photo avec légende) :",
    "admin_broadcast_started": "🚀 Diffusion en cours vers <b>{total}</b> utilisateurs...",
    "admin_broadcast_done": "✅ Diffusion terminée !\n📨 Envoyés : <b>{sent}</b> | ❌ Échecs : <b>{failed}</b>",

    "admin_settings_header": (
        "⚙️ <b>Paramètres dynamiques du bot (sans modifier le code)</b>\n"
        "Appuyez sur un paramètre pour modifier sa valeur en direct :"
    ),
    "admin_setting_ask_value": (
        "✏️ <b>Modifier le paramètre :</b> <code>{key}</code>\n"
        "Valeur actuelle : <code>{current}</code>\n\n"
        "Envoyez la nouvelle valeur maintenant :"
    ),
    "admin_setting_saved": "✅ Paramètre <code>{key}</code> mis à jour vers <code>{value}</code> !",

    # ─── New Growth & Power Features ───
    "btn_promo_code": "🎟️ Code promo",
    "btn_leaderboard": "🏆 Classement",
    "btn_p2p_transfer": "💸 Transférer des points",
    "btn_reset_skipped": "🔄 Afficher les tâches passées",
    "reset_skipped_done": "✅ <b>{count}</b> tâche(s) passée(s) ont été restaurées.",

    "tx_promo_code": "🎟️ Code promo",
    "tx_p2p_send": "💸 Transfert envoyé",
    "tx_p2p_receive": "📥 Transfert reçu",

    "promo_ask_code": "🎟️ <b>Entrez votre code cadeau ou promo maintenant :</b>",
    "promo_redeem_ok": (
        "🎉 <b>Code promo <code>{code}</code> activé !</b>\n"
        "➕ Crédité : <b>+{reward}</b> pts\n"
        "💰 Nouveau solde : <b>{balance}</b> pts"
    ),
    "promo_invalid": "❌ Code promo invalide ou expiré.",
    "promo_exhausted": "⚠️ Ce code promo a atteint sa limite d'utilisations.",
    "promo_already_used": "ℹ️ Vous avez déjà utilisé ce code promo.",

    "p2p_ask_recipient": (
        "💸 <b>Transférer des points à un ami</b>\n\n"
        "💰 Solde disponible : <b>{balance}</b> pts\n"
        "📊 Frais de transfert : <b>{fee_percent}%</b> | Minimum : <b>{min_amount}</b> pts\n\n"
        "Envoyez l'<b>ID numérique</b> ou le <b>@username</b> du destinataire :"
    ),
    "p2p_ask_amount": (
        "👤 Destinataire : <b>{name}</b>\n"
        "Entrez le montant de points à transférer (minimum : <b>{min_amount}</b>) :"
    ),
    "p2p_self_error": "❌ Vous ne pouvez pas vous transférer des points à vous-même.",
    "p2p_below_min": "❌ Le montant minimum de transfert est de <b>{min_amount}</b> pts.",
    "p2p_insufficient": "❌ Solde insuffisant. Solde actuel : <b>{balance}</b> pts.",
    "p2p_success_sender": (
        "✅ <b>Transfert réussi !</b>\n"
        "👤 Destinataire : <b>{name}</b>\n"
        "💸 Débité : <b>{sent}</b> pts (frais : {fee})\n"
        "📥 Reçu par le destinataire : <b>{received}</b> pts\n"
        "💰 Nouveau solde : <b>{balance}</b> pts"
    ),
    "p2p_success_recipient": (
        "📥 <b>Vous avez reçu un transfert !</b>\n"
        "👤 De : <b>{name}</b>\n"
        "➕ Reçu : <b>+{received}</b> pts\n"
        "💰 Solde actuel : <b>{balance}</b> pts"
    ),

    "tier_bronze": "🥉 Bronze (×1.0 Bonus quotidien)",
    "tier_silver": "🥈 Argent (×1.25 Bonus quotidien)",
    "tier_gold": "🥇 Or (×1.5 Bonus quotidien)",
    "tier_diamond": "💎 Diamant (×2.0 Bonus quotidien)",
    "leaderboard_header": (
        "🏆 <b>Classement & Votre niveau</b>\n\n"
        "🎖️ Niveau actuel : <b>{tier_label}</b>\n"
        "✅ Tâches accomplies : <b>{completed_tasks}</b>{next_info}\n\n"
        "🔥 <b>Top 10 des meilleurs gains :</b>\n{earners}\n\n"
        "🤝 <b>Meilleurs parrains :</b>\n{referrers}"
    ),
    "leaderboard_next_tier": " (Niveau suivant à {next_at} tâches)",
    "leaderboard_empty": "Aucune donnée pour le moment.",

    "campaign_completed_alert": (
        "🎉 <b>Félicitations ! Votre campagne #{campaign_id} est terminée à 100 % !</b>\n\n"
        "🏷️ Cible : <b>{title}</b>\n"
        "✅ Les <b>{target_count}</b> actions ont été réalisées.\n\n"
        "Vous pouvez lancer une nouvelle campagne à tout moment depuis « Annonceur »."
    ),

    "btn_admin_promos": "🎟️ Codes promo",
    "btn_admin_backup": "💾 Sauvegarde / Export CSV",
    "admin_promos_header": (
        "🎟️ <b>Gestion des codes promo & cadeaux</b>\n\n"
        "{items}\n\n"
        "Pour créer un nouveau code, envoyez :\n<code>CODE POINTS MAX_USES</code>\n"
        "Exemple : <code>WELCOME50 50 100</code>"
    ),
    "admin_promo_created": "✅ Code promo <code>{code}</code> créé (+{points} pts, max {max_uses} utilisations).",
    "admin_promo_bad_format": "❌ Format invalide. Utilisez : <code>CODE POINTS MAX_USES</code> (ex. <code>GIFT50 50 100</code>).",
    "admin_backup_sent": "💾 L'export CSV des utilisateurs et la sauvegarde de la base de données ont été envoyés.",
}
