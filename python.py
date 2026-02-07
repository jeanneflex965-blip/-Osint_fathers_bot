# ========= FINAL OSINT BOT (ALL FIXED) =========
# python-telegram-bot v20.7

import os, json, time, random, string, requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# ================= CONFIG =================
BOT_TOKEN = "8571225826:AAFOQyfWK0BiBXiYeERxAna2ruYCd03ekEc"
BOT_USERNAME = "All_hacking_gru_bot"
FORCE_CHANNEL = "@hacking_gru"
BUY_CONTACT = "https://t.me/Gru_hackers"
ADMIN_IDS = [8325361096]

INITIAL_CREDITS = 5
SEARCH_COST = 1
DAILY_BONUS = 2
REFERRAL_BONUS = 5
DAILY_COOLDOWN = 86400

USERS_FILE = "users.json"
CODES_FILE = "codes.json"

API = {
    "number": "https://darkie.x10.mx/numapi.php?action=api&key=RANGOUT&number={num}",
    "rc": "https://anupvehicleinfo07.vercel.app/lookup?rc={num}"
}

# ================= JSON =================
def load(file):
    if not os.path.exists(file):
        return {}
    try:
        with open(file, "r") as f:
            return json.load(f)
    except:
        return {}

def save(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=2)

def get_users():
    users = load(USERS_FILE)
    for uid in users:
        users[uid].setdefault("credits", INITIAL_CREDITS)
        users[uid].setdefault("banned", False)
        users[uid].setdefault("last_daily", 0)
        users[uid].setdefault("referred_by", None)
    save(USERS_FILE, users)
    return users

# ================= FORCE JOIN =================
async def is_joined(bot, user_id):
    try:
        m = await bot.get_chat_member(FORCE_CHANNEL, user_id)
        return m.status in ["member", "administrator", "creator"]
    except:
        return False

def join_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔔 Join Channel", url=f"https://t.me/{FORCE_CHANNEL.replace('@','')}")],
        [InlineKeyboardButton("✅ Joined", callback_data="check_join")]
    ])

# ================= KEYBOARDS =================
def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📱 Number Info", callback_data="number"),
         InlineKeyboardButton("🚗 RC Info", callback_data="rc")],
        [InlineKeyboardButton("💳 Credits", callback_data="credits"),
         InlineKeyboardButton("🎁 Daily Bonus", callback_data="daily")],
        [InlineKeyboardButton("🎯 Referral", callback_data="referral"),
         InlineKeyboardButton("🎁 Redeem Code", callback_data="redeem")],
        [InlineKeyboardButton("🛒 Buy Credits", callback_data="buy")],
        [InlineKeyboardButton("👑 Admin Panel", callback_data="admin")]
    ])

def back():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data="menu")]])

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Stats", callback_data="stats"),
         InlineKeyboardButton("🎁 Generate Code", callback_data="gencode")],
        [InlineKeyboardButton("🚫 Ban", callback_data="ban"),
         InlineKeyboardButton("✅ Unban", callback_data="unban")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="broadcast")],
        [InlineKeyboardButton("🔙 Back", callback_data="menu")]
    ])

def is_admin(uid):
    return int(uid) in ADMIN_IDS

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    uid = str(user.id)
    users = get_users()

    if uid not in users:
        users[uid] = {
            "credits": INITIAL_CREDITS,
            "banned": False,
            "last_daily": 0,
            "referred_by": None
        }

        if context.args:
            ref = context.args[0]
            if ref in users and ref != uid:
                users[uid]["referred_by"] = ref
                users[ref]["credits"] += REFERRAL_BONUS

        save(USERS_FILE, users)

    if not await is_joined(context.bot, user.id):
        return await update.message.reply_text(
            "🔒 Join channel first 👇",
            reply_markup=join_kb()
        )

    await update.message.reply_text(
        "🔥 OSINT BOT READY",
        reply_markup=main_menu()
    )

# ================= BUTTON HANDLER =================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    uid = str(q.from_user.id)
    users = get_users()

    if q.data == "check_join":
        if await is_joined(context.bot, q.from_user.id):
            return await q.edit_message_text("✅ Access Granted", reply_markup=main_menu())
        return

    if users.get(uid, {}).get("banned"):
        return await q.answer("🚫 You are banned", show_alert=True)

    context.user_data.clear()

    if q.data == "menu":
        return await q.edit_message_text("🏠 Menu", reply_markup=main_menu())

    if q.data == "number":
        context.user_data["mode"] = "number"
        return await q.edit_message_text("📱 Send 10 digit mobile number:", reply_markup=back())

    if q.data == "rc":
        context.user_data["mode"] = "rc"
        return await q.edit_message_text("🚗 Send vehicle RC number:", reply_markup=back())

    if q.data == "credits":
        return await q.edit_message_text(f"💳 Credits: {users[uid]['credits']}", reply_markup=back())

    if q.data == "daily":
        now = int(time.time())
        if now - users[uid]["last_daily"] >= DAILY_COOLDOWN:
            users[uid]["credits"] += DAILY_BONUS
            users[uid]["last_daily"] = now
            save(USERS_FILE, users)
            return await q.edit_message_text("🎁 Daily bonus added", reply_markup=back())
        return await q.edit_message_text("⏰ Already claimed today", reply_markup=back())

    if q.data == "referral":
        link = f"https://t.me/{BOT_USERNAME}?start={uid}"
        return await q.edit_message_text(f"🎯 Referral link:\n{link}", reply_markup=back())

    if q.data == "redeem":
        context.user_data["redeem"] = True
        return await q.edit_message_text("🎁 Send redeem code:", reply_markup=back())

    if q.data == "buy":
        return await q.edit_message_text(
            f"🛒 Buy Credits\n\n50 = ₹50\n120 = ₹100\n\nYour ID: `{uid}`",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("💬 Contact Admin", url=BUY_CONTACT)],
                [InlineKeyboardButton("🔙 Back", callback_data="menu")]
            ])
        )

    if q.data == "admin" and is_admin(uid):
        return await q.edit_message_text("👑 Admin Panel", reply_markup=admin_menu())

    if not is_admin(uid):
        return

    if q.data == "stats":
        return await q.edit_message_text(
            f"📊 Users: {len(users)}",
            reply_markup=admin_menu()
        )

    if q.data == "gencode":
        context.user_data["gencode"] = True
        return await q.edit_message_text(
            "Send:\ncredits limit\nExample: 50 10",
            reply_markup=back()
        )

    context.user_data["admin_action"] = q.data
    prompts = {
        "ban": "🚫 Send user ID to BAN:",
        "unban": "✅ Send user ID to UNBAN:",
        "broadcast": "📢 Send broadcast message:"
    }
    if q.data in prompts:
        return await q.edit_message_text(prompts[q.data], reply_markup=back())

# ================= MESSAGE HANDLER =================
async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    uid = str(update.effective_user.id)
    users = get_users()

    # BLOCK BANNED USERS
    if users.get(uid, {}).get("banned"):
        return await update.message.reply_text("🚫 You are banned")

    # BROADCAST
    if context.user_data.get("admin_action") == "broadcast":
        for u in users:
            try:
                await context.bot.send_message(int(u), text)
            except:
                pass
        context.user_data.clear()
        return await update.message.reply_text("✅ Broadcast sent")

    # BAN / UNBAN
    if context.user_data.get("admin_action") in ["ban", "unban"]:
        target = text
        if target in users:
            users[target]["banned"] = (context.user_data["admin_action"] == "ban")
            save(USERS_FILE, users)
            await update.message.reply_text("✅ Action successful")
        else:
            await update.message.reply_text("❌ User not found")
        context.user_data.clear()
        return

    # GENERATE CODE WITH LIMIT
    if context.user_data.get("gencode"):
        try:
            credits, limit = map(int, text.split())
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            codes = load(CODES_FILE)
            codes[code] = {
                "credits": credits,
                "limit": limit,
                "used": []
            }
            save(CODES_FILE, codes)
            await update.message.reply_text(
                f"🎁 Code: `{code}`\nCredits: {credits}\nClaim Limit: {limit}",
                parse_mode="Markdown"
            )
        except:
            await update.message.reply_text("❌ Format: credits limit")
        context.user_data.clear()
        return

    # REDEEM WITH LIMIT
    if context.user_data.get("redeem"):
        codes = load(CODES_FILE)
        code = text.upper()
        if (
            code in codes
            and uid not in codes[code]["used"]
            and len(codes[code]["used"]) < codes[code]["limit"]
        ):
            users[uid]["credits"] += codes[code]["credits"]
            codes[code]["used"].append(uid)
            save(USERS_FILE, users)
            save(CODES_FILE, codes)
            await update.message.reply_text("✅ Redeem successful")
        else:
            await update.message.reply_text("❌ Invalid / Expired code")
        context.user_data.clear()
        return

    # SEARCH
    mode = context.user_data.get("mode")
    if mode:
        context.user_data.clear()
        if users[uid]["credits"] < SEARCH_COST:
            return await update.message.reply_text("❌ Not enough credits")

        users[uid]["credits"] -= SEARCH_COST
        save(USERS_FILE, users)

        try:
            r = requests.get(API[mode].format(num=text), timeout=15)
            await update.message.reply_text(f"<pre>{r.text[:3900]}</pre>", parse_mode="HTML")
        except:
            await update.message.reply_text("❌ API error")

# ================= MAIN =================
def main():
    for f in [USERS_FILE, CODES_FILE]:
        if not os.path.exists(f):
            save(f, {})
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, messages))
    app.run_polling()

if __name__ == "__main__":
    main()
