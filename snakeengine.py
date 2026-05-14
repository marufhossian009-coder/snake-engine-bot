from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand
)

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    ConversationHandler,
    filters
)

import warnings

from telegram.warnings import PTBUserWarning

warnings.filterwarnings(
    action="ignore",
    message=r".*CallbackQueryHandler.*",
    category=PTBUserWarning
)

import json
import os
import qrcode

from datetime import datetime
from io import BytesIO

# =========================================
# BOT SETTINGS
# =========================================

BOT_TOKEN = "8765454987:AAF11GatnEZieNmL2SXSYpgNrOBAt53-Mdo"

ADMIN_ID = 8515307600

UPI_ID = "mdmaruf009@fam"

BOT_USERNAME = "snakeeengine_bot"

DATA_FILE = "users.json"

# =========================================
# CONVERSATION STATES
# =========================================

WAIT_CUSTOM_AMOUNT = 1
WAIT_UTR = 2

ADD_AMOUNT = 3
ADD_KEYS = 4

WAIT_RESELLER_UTR = 5

# =========================================
# LOAD / SAVE DATABASE
# =========================================

def load_data():

    if not os.path.exists(DATA_FILE):
        return {}

    try:

        with open(DATA_FILE, "r") as f:
            return json.load(f)

    except:
        return {}

def save_data(data):

    try:

        with open(DATA_FILE, "w") as f:

            json.dump(data, f, indent=4)

    except Exception as e:

        print(f"SAVE ERROR : {e}")

# =========================================
# LOAD USERS
# =========================================

users = load_data()

# =========================================
# GET USER
# =========================================

def get_user(uid):

    uid = str(uid)

    if uid not in users:

        users[uid] = {

            "balance": 0,
            "referrals": 0,
            "pending_referrals": 0,

            "keys_bought": 0,
            "total_spent": 0,

            "level": "Bronze",

            "is_reseller": False,
            "reseller_sales": 0,
            "reseller_spent": 0,

            "history": [],

            "join_date": datetime.now().strftime(
                "%d-%m-%Y"
            )

        }

        save_data(users)

    return users[uid]
    
    # =========================================
# AUTO SAVE USER
# =========================================

def update_user(uid, key, value):

    uid = str(uid)

    user = get_user(uid)

    user[key] = value

    save_data(users)

# =========================================
# KEYS DATABASE
# =========================================

KEYS = {

    "8BP": {
        "3": [],
        "10": [],
        "30": [],
        "90": []
    },

    "Carrom": {
        "3": [],
        "10": [],
        "30": [],
        "90": []
    },

    "Soccer": {
        "3": [],
        "10": [],
        "30": [],
        "90": []
    }

}

# =========================================
# USER PRICES
# =========================================

PRICES = {

    "8BP": {
        "3": 400,
        "10": 1000,
        "30": 2000,
        "90": 3500
    },

    "Carrom": {
        "3": 180,
        "10": 380,
        "30": 850,
        "90": 1900
    },

    "Soccer": {
        "3": 140,
        "10": 340,
        "30": 600,
        "90": 1500
    }

}

# =========================================
# RESELLER PRICES
# =========================================

RESELLER_PRICES = {

    "8BP": {
        "3": 350,
        "10": 950,
        "30": 1900,
        "90": 3000
    },

    "Carrom": {
        "3": 145,
        "10": 355,
        "30": 775,
        "90": 2055
    },

    "Soccer": {
        "3": 110,
        "10": 290,
        "30": 500,
        "90": 1000
    }

}

# =========================================
# REFERRAL LEVELS
# =========================================

REFERRAL_LEVELS = {

    "Bronze": {
        "need": 0,
        "reward": 5
    },

    "Silver": {
        "need": 50,
        "reward": 8
    },

    "Gold": {
        "need": 150,
        "reward": 12
    },

    "Diamond": {
        "need": 500,
        "reward": 20
    }

}

# =========================================
# CREATE USER
# =========================================

def create_user(user, ref_by=None):

    uid = str(user.id)

    if uid not in users:

        users[uid] = {

            # BASIC
            "balance": 0,
            "referrals": 0,
            "pending_referrals": 0,

            # LEVEL
            "level": "Bronze",

            # PURCHASE
            "keys_bought": 0,
            "total_spent": 0,

            # HISTORY
            "history": [],
            "transactions": [],
            "my_keys": [],

            # REFERRAL
            "referred_by": ref_by,
            "referral_activated": False,

            # RESELLER
            "is_reseller": False,
            "reseller_sales": 0,
            "reseller_spent": 0,

            # STATS
            "join_date": datetime.today().strftime(
    "%d-%m-%Y"
)

        }

        # PENDING REFERRAL
        if ref_by and ref_by in users:

            users[ref_by]["pending_referrals"] += 1

        save_data(users)

# =========================================
# GET REFERRAL LEVEL
# =========================================

def get_level(total_ref):

    if total_ref >= 500:
        return "Diamond"

    elif total_ref >= 150:
        return "Gold"

    elif total_ref >= 50:
        return "Silver"

    else:
        return "Bronze"

# =========================================
# GET REFERRAL REWARD
# =========================================

def get_reward(level):

    return REFERRAL_LEVELS[level]["reward"]

# =========================================
# GET TIME
# =========================================

def now():

    return datetime.now().strftime(
        "%d %b %Y • %I:%M %p"
    )
    
  # =========================================
# MAIN MENU
# =========================================

def main_menu(user_id):

    keyboard = [

        [
            InlineKeyboardButton(
                "💰 Deposit",
                callback_data="deposit"
            ),

            InlineKeyboardButton(
                "💵 Balance",
                callback_data="balance"
            )
        ],

        [
            InlineKeyboardButton(
                "🛒 Buy Key",
                callback_data="buy"
            )
        ],

        [
            InlineKeyboardButton(
                "📜 Transactions",
                callback_data="transactions"
            ),

            InlineKeyboardButton(
                "🔑 My Keys",
                callback_data="mykeys"
            )
        ],

        [
            InlineKeyboardButton(
                "📦 Stock",
                callback_data="stock"
            )
        ],

        [
            InlineKeyboardButton(
                "👥 Referral",
                callback_data="refer"
            ),

            InlineKeyboardButton(
                "👤 Profile",
                callback_data="profile"
            )
        ],

        [
            InlineKeyboardButton(
                "🏆 Top Buyers",
                callback_data="top_buyers"
            )
        ],

        [
            InlineKeyboardButton(
                "📥 Download",
                callback_data="download"
            ),

            InlineKeyboardButton(
                "🆘 Support",
                callback_data="support"
            )
        ],

        [
            InlineKeyboardButton(
                "♻️ Reseller",
                callback_data="reseller"
            )
        ]

    ]

    # =========================================
    # ADMIN BUTTONS
    # =========================================

    if user_id == ADMIN_ID:

        keyboard.append([

            InlineKeyboardButton(
                "➕ Add Key",
                callback_data="admin_add"
            )
        ])

        keyboard.append([

            InlineKeyboardButton(
                "📊 Dashboard",
                callback_data="dashboard"
            )

        ])

    return InlineKeyboardMarkup(keyboard)

# =========================================
# START COMMAND
# =========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    ref_by = None

    # =========================================
    # REFERRAL START
    # =========================================

    if context.args:

        ref_by = context.args[0]

        if str(user.id) == str(ref_by):
            ref_by = None

    # CREATE USER
    create_user(user, ref_by)

    uid = str(user.id)

    level = get_user(uid).get("level", "Bronze")

    text = f"""
╔════════════════════╗
     🔥 SNAKE ENGINE
╚════════════════════╝

👤 USER :
{user.first_name}

🆔 USER ID :
{user.id}

🏆 LEVEL :
{level}

💰 WALLET :
₹{get_user(uid)['balance']}

━━━━━━━━━━━━━━━━━━

⚡ PREMIUM KEY SHOP
⚡ AUTO DELIVERY SYSTEM
⚡ INSTANT PURCHASE
⚡ FAST SUPPORT

━━━━━━━━━━━━━━━━━━

🔥 WELCOME TO PREMIUM PANEL
"""

    await update.message.reply_text(
        text,
        reply_markup=main_menu(user.id)
    )

# =========================================
# RESTART PANEL
# =========================================

async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    await update.message.reply_text(
        """
🔄 BOT RESTARTED SUCCESSFULLY
"""
    )

    await start(update, context)

# =========================================
# BACK BUTTON
# =========================================

async def back(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    level = get_user(uid).get("level", "Bronze")

    text = f"""
╔════════════════════╗
     🔥 SNAKE ENGINE
╚════════════════════╝

👤 USER :
{query.from_user.first_name}

🏆 LEVEL :
{level}

💰 BALANCE :
₹{get_user(uid)['balance']}

━━━━━━━━━━━━━━━━━━

⚡ PREMIUM MAIN MENU
"""

    await query.message.edit_text(
        text,
        reply_markup=main_menu(query.from_user.id)
    )

# =========================================
# REFERRAL PANEL
# =========================================

async def refer(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    data = get_user(uid)

    # =========================================
    # LEVEL UPDATE
    # =========================================

    level = get_level(data["referrals"])

    get_user(uid)["level"] = level

    reward = get_reward(level)

    save_data(users)

    # =========================================
    # NEXT LEVEL
    # =========================================

    if level == "Bronze":

        next_target = 50
        next_level = "Silver"

    elif level == "Silver":

        next_target = 150
        next_level = "Gold"

    elif level == "Gold":

        next_target = 500
        next_level = "Diamond"

    else:

        next_target = "MAX"
        next_level = "MAX"

    # =========================================
    # REF LINK
    # =========================================

    ref_link = (
        f"https://t.me/"
        f"{BOT_USERNAME}?start={uid}"
    )

    text = f"""
╔════════════════════╗
      👥 REFER & EARN
╚════════════════════╝

🏆 CURRENT LEVEL :
{level}

💸 PER REFERRAL :
₹{reward}

━━━━━━━━━━━━━━━━━━

✅ SUCCESSFUL REFERRALS :
{data['referrals']}

⏳ PENDING REFERRALS :
{data['pending_referrals']}

━━━━━━━━━━━━━━━━━━

🎯 NEXT LEVEL :
{next_level}

📈 TARGET :
{next_target}

━━━━━━━━━━━━━━━━━━

⚠️ Referral Counts Only
After User First Deposit
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "📤 Share Referral",
                url=(
    "https://t.me/share/url?"
    f"url={ref_link}&"
    "text=🔥 Join This Premium Bot And Earn Rewards!"
)
            )
        ],

        [
            InlineKeyboardButton(
                "🏆 Leaderboard",
                callback_data="leaderboard"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# ACTIVATE REFERRAL
# =========================================

async def activate_referral(user_id, amount, context):

    uid = str(user_id)

    if uid not in users:
        return

    # ALREADY ACTIVATED
    if get_user(uid)["referral_activated"]:
        return

    ref_by = get_user(uid)["referred_by"]

    if not ref_by:
        return

    # INVALID REFERRER
    if ref_by not in users:
        return

    # =========================================
    # ACTIVATE
    # =========================================

    get_user(uid)["referral_activated"] = True

    # REMOVE PENDING
    if users[ref_by]["pending_referrals"] > 0:

        users[ref_by]["pending_referrals"] -= 1

    # ADD SUCCESS
    users[ref_by]["referrals"] += 1

    # LEVEL
    level = get_level(
        users[ref_by]["referrals"]
    )

    users[ref_by]["level"] = level

    # REWARD
    reward = get_reward(level)

    # ADD BALANCE
    users[ref_by]["balance"] += reward

    # HISTORY
    users[ref_by]["history"].append(
        f"Referral Bonus ₹{reward}"
    )

    users[ref_by]["transactions"].append(
        f"+₹{reward} Referral Reward • {now()}"
    )

    save_data(users)

    # =========================================
    # SEND MESSAGE
    # =========================================

    try:

        await context.bot.send_message(
            chat_id=int(ref_by),
            text=f"""
╔════════════════════╗
      🎉 NEW REFERRAL
╚════════════════════╝

👤 USER JOINED :
{get_user(uid).get('name', 'New User')}

💰 BONUS EARNED :
₹{reward}

🏆 CURRENT LEVEL :
{level}

⚡ WALLET UPDATED
📈 REFERRAL COUNT INCREASED

━━━━━━━━━━━━━━━━━━

🔥 KEEP INVITING FRIENDS
"""
        )

    except:
        pass
        
        # =========================================
# DEPOSIT MENU
# =========================================

async def deposit(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    text = """
╔════════════════════╗
       💰 DEPOSIT
╚════════════════════╝

✅ Minimum Deposit : ₹10
✅ Maximum Deposit : ₹5000

━━━━━━━━━━━━━━━━━━

⚡ INSTANT PAYMENT
⚡ FAST APPROVAL
⚡ SECURE SYSTEM

━━━━━━━━━━━━━━━━━━

💳 SELECT AMOUNT BELOW
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "₹100",
                callback_data="pay_100"
            ),

            InlineKeyboardButton(
                "₹200",
                callback_data="pay_200"
            )
        ],

        [
            InlineKeyboardButton(
                "₹500",
                callback_data="pay_500"
            ),

            InlineKeyboardButton(
                "₹1000",
                callback_data="pay_1000"
            )
        ],

        [
            InlineKeyboardButton(
                "💵 Custom Amount",
                callback_data="custom_amount"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# GENERATE QR
# =========================================

async def generate_qr(message, amount):

    upi_link = (
        f"upi://pay?pa={UPI_ID}"
        f"&pn=SnakeEngine"
        f"&am={amount}"
        f"&cu=INR"
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=5
    )

    qr.add_data(upi_link)

    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    bio = BytesIO()

    bio.name = "payment.png"

    img.save(bio, "PNG")

    bio.seek(0)

    keyboard = [

        [
            InlineKeyboardButton(
                "✅ I PAID",
                callback_data=f"confirm_{amount}"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="deposit"
            )
        ]

    ]

    caption = f"""
╔════════════════════╗
        💳 PAYMENT QR
╚════════════════════╝

💰 Amount :
₹{amount}

📲 Scan This QR & Pay

━━━━━━━━━━━━━━━━━━

⚠️ AFTER PAYMENT
CLICK ON "I PAID"
"""

    await message.reply_photo(
        photo=bio,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# PAYMENT BUTTONS
# =========================================

async def pay_100(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    await generate_qr(query.message, 100)

async def pay_200(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    await generate_qr(query.message, 200)

async def pay_500(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    await generate_qr(query.message, 500)

async def pay_1000(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    await generate_qr(query.message, 1000)

# =========================================
# CUSTOM AMOUNT
# =========================================

async def custom_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    await query.message.reply_text(
        """
╔════════════════════╗
      💵 CUSTOM AMOUNT
╚════════════════════╝

💬 SEND YOUR AMOUNT

Example :
350
500
1200
"""
    )

    return WAIT_CUSTOM_AMOUNT

# =========================================
# RECEIVE CUSTOM AMOUNT
# =========================================

async def custom_amount_receive(update: Update, context: ContextTypes.DEFAULT_TYPE):

    try:

        amount = int(update.message.text)

    except:

        await update.message.reply_text(
            "❌ SEND VALID NUMBER"
        )

        return WAIT_CUSTOM_AMOUNT

    if amount < 10 or amount > 5000:

        await update.message.reply_text(
            "❌ LIMIT ₹10 - ₹5000"
        )

        return WAIT_CUSTOM_AMOUNT

    await generate_qr(update.message, amount)

    return ConversationHandler.END

# =========================================
# CONFIRM PAYMENT
# =========================================

async def confirm_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    amount = query.data.split("_")[1]

    context.user_data["deposit_amount"] = amount

    await query.message.reply_text(
        """
╔════════════════════╗
       🧾 SEND UTR ID
╚════════════════════╝

📌 PAYMENT SUCCESSFUL?

NOW SEND YOUR
UTR / TRANSACTION ID

━━━━━━━━━━━━━━━━━━

⚠️ Example :

534789654123
TXN784512369

━━━━━━━━━━━━━━━━━━

🔥 YOUR PAYMENT WILL
BE VERIFIED BY ADMIN
"""
    )

    return WAIT_UTR

# =========================================
# RECEIVE UTR
# =========================================

async def receive_utr(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    utr = update.message.text.strip()

    amount = context.user_data.get(
        "deposit_amount"
    )

    if not amount:

        await update.message.reply_text(
            "❌ SESSION EXPIRED"
        )

        return ConversationHandler.END

    # =========================================
    # USER MESSAGE
    # =========================================

    await update.message.reply_text(
        """
╔════════════════════╗
     ✅ PAYMENT SENT
╚════════════════════╝

📤 YOUR PAYMENT HAS BEEN
SUBMITTED SUCCESSFULLY

⏳ ADMIN WILL VERIFY
YOUR PAYMENT SOON

━━━━━━━━━━━━━━━━━━

⚡ PLEASE WAIT...
"""
    )

    # =========================================
    # ADMIN TEXT
    # =========================================

    admin_text = f"""
╔════════════════════╗
    💰 NEW DEPOSIT
╚════════════════════╝

👤 USER :
{user.first_name}

🆔 USER ID :
{user.id}

💵 AMOUNT :
₹{amount}

🧾 UTR :
{utr}

━━━━━━━━━━━━━━━━━━

⚡ WAITING FOR APPROVAL
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "✅ APPROVE",
                callback_data=f"approve_{user.id}_{amount}"
            )
        ]

    ]

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=admin_text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return ConversationHandler.END

# =========================================
# APPROVE PAYMENT
# =========================================

async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    try:

        data = query.data.split("_")

        user_id = str(data[1])

        amount = int(data[2])

        # =========================================
        # ADD BALANCE
        # =========================================

        users[user_id]["balance"] += amount

        # =========================================
        # HISTORY
        # =========================================

        users[user_id]["history"].append(
            f"Deposit ₹{amount}"
        )

        users[user_id]["transactions"].append(
            f"+₹{amount} Deposit • {now()}"
        )

        save_data(users)

        # =========================================
        # ACTIVATE REFERRAL
        # =========================================

        await activate_referral(
            user_id,
            amount,
            context
        )

        # =========================================
        # USER MESSAGE
        # =========================================

        await context.bot.send_message(
            chat_id=int(user_id),
            text=f"""
╔════════════════════╗
    ✅ PAYMENT APPROVED
╚════════════════════╝

💰 ADDED :
₹{amount}

💳 WALLET UPDATED

━━━━━━━━━━━━━━━━━━

🔥 THANK YOU FOR USING
SNAKE ENGINE
"""
        )

        # =========================================
        # ADMIN EDIT
        # =========================================

        await query.message.edit_text(
            f"""
╔════════════════════╗
      ✅ APPROVED
╚════════════════════╝

👤 USER :
{user_id}

💰 AMOUNT :
₹{amount}

⚡ PAYMENT COMPLETED
"""
        )

    except Exception as e:

        print(e)

        await query.message.edit_text(
            f"❌ ERROR\n\n{e}"
        )
        
        # =========================================
# BUY MENU
# =========================================

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    keyboard = [

        [
            InlineKeyboardButton(
                "🎱 8 BALL POOL",
                callback_data="game_8BP"
            )
        ],

        [
            InlineKeyboardButton(
                "🎯 CARROM",
                callback_data="game_Carrom"
            )
        ],

        [
            InlineKeyboardButton(
                "⚽ SOCCER",
                callback_data="game_Soccer"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        """
╔════════════════════╗
        🛒 BUY KEYS
╚════════════════════╝

🎮 SELECT YOUR GAME
""",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# GAME MENU
# =========================================

async def game_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    game = query.data.replace(
        "game_",
        ""
    )

    keyboard = [

        [
            InlineKeyboardButton(
                f"3 Days • ₹{PRICES[game]['3']}",
                callback_data=f"buykey_{game}_3"
            )
        ],

        [
            InlineKeyboardButton(
                f"10 Days • ₹{PRICES[game]['10']}",
                callback_data=f"buykey_{game}_10"
            )
        ],

        [
            InlineKeyboardButton(
                f"30 Days • ₹{PRICES[game]['30']}",
                callback_data=f"buykey_{game}_30"
            )
        ],

        [
            InlineKeyboardButton(
                f"90 Days • ₹{PRICES[game]['90']}",
                callback_data=f"buykey_{game}_90"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="buy"
            )
        ]

    ]

    await query.message.edit_text(
        f"""
╔════════════════════╗
        🎮 {game}
╚════════════════════╝

📦 SELECT VALIDITY PLAN
""",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# BUY KEY
# =========================================

async def buy_key(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    data = query.data.split("_")

    game = data[1]

    days = data[2]

    uid = str(query.from_user.id)

    # =========================================
    # PRICE
    # =========================================

    price = PRICES[game][days]

    # =========================================
    # BALANCE CHECK
    # =========================================

    if get_user(uid)["balance"] < price:

        await query.message.reply_text(
            """
❌ INSUFFICIENT BALANCE

💰 PLEASE DEPOSIT MONEY
"""
        )

        return

    # =========================================
    # STOCK CHECK
    # =========================================

    if len(KEYS[game][days]) == 0:

        await query.message.reply_text(
            """
❌ OUT OF STOCK

⚠️ PLEASE TRY LATER
"""
        )

        return

    # =========================================
    # GET KEY
    # =========================================

    key = KEYS[game][days].pop(0)

    # =========================================
    # CUT BALANCE
    # =========================================

    get_user(uid)["balance"] -= price

    get_user(uid)["keys_bought"] += 1

    get_user(uid)["total_spent"] += price

    # =========================================
    # SAVE KEY HISTORY
    # =========================================

    get_user(uid)["my_keys"].append({

        "game": game,
        "days": days,
        "key": key,
        "date": now()

    })

    # =========================================
    # HISTORY
    # =========================================

    get_user(uid)["history"].append(
        f"Bought {game} {days}D"
    )

    get_user(uid)["transactions"].append(
        f"-₹{price} {game} Key • {now()}"
    )

    save_data(users)

    # =========================================
    # SEND KEY
    # =========================================

    await query.message.reply_text(
        f"""
╔════════════════════╗
    ✅ PURCHASE SUCCESS
╚════════════════════╝

🎮 GAME :
{game}

📅 VALIDITY :
{days} Days

💰 PRICE :
₹{price}

━━━━━━━━━━━━━━━━━━

🔑 YOUR PREMIUM KEY :

`{key}`

━━━━━━━━━━━━━━━━━━

⚠️ DO NOT SHARE THIS KEY
""",
        parse_mode="Markdown"
    )

# =========================================
# MY KEYS
# =========================================

async def mykeys(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    keys = get_user(uid)["my_keys"]

    if len(keys) == 0:

        text = """
╔════════════════════╗
        🔑 MY KEYS
╚════════════════════╝

❌ NO KEYS PURCHASED
"""

    else:

        text = """
╔════════════════════╗
        🔑 MY KEYS
╚════════════════════╝
"""

        count = 1

        for item in reversed(keys[-10:]):

            text += f"""

━━━━━━━━━━━━━━━━━━

📦 KEY #{count}

🎮 GAME :
{item['game']}

📅 VALIDITY :
{item['days']} Days

🗓 PURCHASE DATE :
{item['date']}

🔑 KEY :
`{item['key']}`
"""

            count += 1

    keyboard = [

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# =========================================
# TRANSACTION HISTORY
# =========================================

async def transactions(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    txns = get_user(uid)["transactions"]

    if len(txns) == 0:

        text = """
╔════════════════════╗
    📜 TRANSACTIONS
╚════════════════════╝

❌ NO TRANSACTIONS FOUND
"""

    else:

        text = """
╔════════════════════╗
    📜 TRANSACTIONS
╚════════════════════╝
"""

        for txn in reversed(txns[-15:]):

            text += f"""

━━━━━━━━━━━━━━━━━━

{txn}
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    
    # =========================================
# RESELLER PANEL
# =========================================

async def reseller(update: Update, context: ContextTypes.DEFAULT_TYPE):

    print("RESELLER BUTTON CLICKED")

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    # =========================================
    # FIX MISSING DATA
    # =========================================

    if "is_reseller" not in get_user(uid):

        get_user(uid)["is_reseller"] = False

    if "reseller_sales" not in get_user(uid):

        get_user(uid)["reseller_sales"] = 0

    if "reseller_spent" not in get_user(uid):

        get_user(uid)["reseller_spent"] = 0

    if "level" not in get_user(uid):

        get_user(uid)["level"] = "Bronze"

    # =========================================
    # ALREADY RESELLER
    # =========================================

    if get_user(uid)["is_reseller"]:

        await reseller_dashboard(
            update,
            context
        )

        return

    # =========================================
    # LOCKED PANEL
    # =========================================

    text = """
╔════════════════════╗
      ♻️ RESELLER PANEL
╚════════════════════╝

🔒 YOUR RESELLER PANEL
IS CURRENTLY LOCKED

━━━━━━━━━━━━━━━━━━

💰 RESELLER ACTIVATION :
₹399

✅ INSTANT ACCESS
✅ CHEAPER KEY PRICES
✅ RESELLER DASHBOARD
✅ TOP RESELLER RANK

━━━━━━━━━━━━━━━━━━

⚡ PAY ₹399 TO UNLOCK
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "💳 Activate Now",
                callback_data="activate_reseller"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# =========================================
# RESELLER PAYMENT QR
# =========================================

async def activate_reseller(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    amount = 399

    upi_link = (
        f"upi://pay?pa={UPI_ID}"
        f"&pn=SnakeEngine"
        f"&am={amount}"
        f"&cu=INR"
    )

    qr = qrcode.QRCode(
        version=1,
        box_size=10,
        border=5
    )

    qr.add_data(upi_link)

    qr.make(fit=True)

    img = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    bio = BytesIO()

    bio.name = "reseller.png"

    img.save(bio, "PNG")

    bio.seek(0)

    keyboard = [

        [
            InlineKeyboardButton(
                "✅ I PAID",
                callback_data="reseller_paid"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    caption = """
╔════════════════════╗
    ♻️ RESELLER PAYMENT
╚════════════════════╝

💰 ACTIVATION PRICE :
₹399

📲 SCAN QR & PAY

━━━━━━━━━━━━━━━━━━

⚡ AFTER PAYMENT
CLICK "I PAID"
"""

    await query.message.reply_photo(
        photo=bio,
        caption=caption,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# =========================================
# RESELLER UTR
# =========================================

async def reseller_paid(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    await query.message.reply_text(
        """
╔════════════════════╗
      🧾 SEND UTR ID
╚════════════════════╝

📌 SEND YOUR PAYMENT
UTR / TRANSACTION ID

━━━━━━━━━━━━━━━━━━

⚡ ADMIN WILL VERIFY
YOUR PAYMENT SOON
"""
    )

    return WAIT_RESELLER_UTR


# =========================================
# RECEIVE RESELLER UTR
# =========================================

async def receive_reseller_utr(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    utr = update.message.text.strip()

    await update.message.reply_text(
        """
╔════════════════════╗
    ✅ PAYMENT SUBMITTED
╚════════════════════╝

⏳ YOUR PAYMENT HAS BEEN
SENT FOR VERIFICATION

⚡ ADMIN WILL APPROVE
SOON
"""
    )

    text = f"""
╔════════════════════╗
   ♻️ RESELLER REQUEST
╚════════════════════╝

👤 USER :
{user.first_name}

🆔 USER ID :
{user.id}

💰 AMOUNT :
₹399

🧾 UTR :
{utr}

━━━━━━━━━━━━━━━━━━

⚡ WAITING FOR APPROVAL
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "✅ APPROVE",
                callback_data=f"approve_reseller_{user.id}"
            )
        ]

    ]

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return ConversationHandler.END

# =========================================
# APPROVE RESELLER
# =========================================

async def approve_reseller(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    try:

        print("RESELLER BUTTON CLICKED")

        # approve_reseller_123456
        user_id = query.data.split("_")[2]

        print("USER ID :", user_id)

        # USER CHECK
        if user_id not in users:

            await query.message.reply_text(
                "❌ USER NOT FOUND"
            )

            return

        # ACTIVATE RESELLER
        users[user_id]["is_reseller"] = True

        # SAVE
        save_data(users)

        print("RESELLER ACTIVATED")

        # SEND USER MESSAGE
        await context.bot.send_message(
            chat_id=int(user_id),
            text="""
🎉 RESELLER APPROVED

✅ YOUR RESELLER
HAS BEEN ACTIVATED
"""
        )

        # EDIT ADMIN MESSAGE
        await query.message.edit_text(
            f"""
✅ RESELLER APPROVED

👤 USER ID :
{user_id}

♻️ STATUS :
ACTIVE
"""
        )

    except Exception as e:

        print("ERROR :", e)

        await query.message.reply_text(
            f"❌ ERROR\n\n{e}"
        )

# =========================================
# RESELLER DASHBOARD
# =========================================

async def reseller_dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    data = get_user(uid)

    text = f"""
╔════════════════════╗
    ♻️ RESELLER PANEL
╚════════════════════╝

👤 USER :
{query.from_user.first_name}

💰 WALLET :
₹{data['balance']}

━━━━━━━━━━━━━━━━━━

🛒 TOTAL KEYS BOUGHT :
{data['keys_bought']}

💸 TOTAL SPENT :
₹{data['total_spent']}

━━━━━━━━━━━━━━━━━━

🔥 RESELLER BENEFITS

✅ CHEAPER PRICES
✅ FAST DELIVERY
✅ PREMIUM ACCESS
✅ RESELLER RANK

━━━━━━━━━━━━━━━━━━

⚡ PREMIUM RESELLER
DASHBOARD ACTIVE
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "🛒 Buy Reseller Keys",
                callback_data="reseller_buy"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# =========================================
# RESELLER BUY MENU
# =========================================

async def reseller_buy(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    keyboard = [

        [
            InlineKeyboardButton(
                "🎱 8 BALL POOL",
                callback_data="rgame_8BP"
            )
        ],

        [
            InlineKeyboardButton(
                "🎯 CARROM",
                callback_data="rgame_Carrom"
            )
        ],

        [
            InlineKeyboardButton(
                "⚽ SOCCER",
                callback_data="rgame_Soccer"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="reseller"
            )
        ]

    ]

    text = """
╔════════════════════╗
   🛒 RESELLER BUY
╚════════════════════╝

🔥 SPECIAL RESELLER PRICES
"""

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# =========================================
# RESELLER GAME MENU
# =========================================

async def reseller_game(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    game = query.data.replace(
        "rgame_",
        ""
    )

    keyboard = [

        [
            InlineKeyboardButton(
                f"3 Days • ₹{RESELLER_PRICES[game]['3']}",
                callback_data=f"rbuy_{game}_3"
            )
        ],

        [
            InlineKeyboardButton(
                f"10 Days • ₹{RESELLER_PRICES[game]['10']}",
                callback_data=f"rbuy_{game}_10"
            )
        ],

        [
            InlineKeyboardButton(
                f"30 Days • ₹{RESELLER_PRICES[game]['30']}",
                callback_data=f"rbuy_{game}_30"
            )
        ],

        [
            InlineKeyboardButton(
                f"90 Days • ₹{RESELLER_PRICES[game]['90']}",
                callback_data=f"rbuy_{game}_90"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="reseller_buy"
            )
        ]

    ]

    text = f"""
╔════════════════════╗
     🎮 {game}
╚════════════════════╝

🔥 RESELLER PRICE LIST
"""

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    # =========================================
# RESELLER BUY KEY
# =========================================

async def reseller_buy_key(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    data = query.data.split("_")

    game = data[1]

    days = data[2]

    uid = str(query.from_user.id)

    # =========================================
    # CHECK RESELLER
    # =========================================

    if not get_user(uid)["is_reseller"]:

        await query.message.reply_text(
            """
❌ RESELLER ACCESS REQUIRED
"""
        )

        return

    # =========================================
    # PRICE
    # =========================================

    price = RESELLER_PRICES[game][days]

    # =========================================
    # BALANCE CHECK
    # =========================================

    if get_user(uid)["balance"] < price:

        await query.message.reply_text(
            """
❌ INSUFFICIENT BALANCE

💰 PLEASE DEPOSIT MONEY
"""
        )

        return

    # =========================================
    # STOCK CHECK
    # =========================================

    if len(KEYS[game][days]) == 0:

        await query.message.reply_text(
            """
❌ OUT OF STOCK

⚠️ PLEASE TRY AGAIN LATER
"""
        )

        return

    # =========================================
    # GET KEY
    # =========================================

    key = KEYS[game][days].pop(0)

    # =========================================
    # UPDATE USER DATA
    # =========================================

    get_user(uid)["balance"] -= price

    get_user(uid)["keys_bought"] += 1

    get_user(uid)["total_spent"] += price

    get_user(uid)["reseller_sales"] += 1

    get_user(uid)["reseller_spent"] += price

    # =========================================
    # SAVE KEY
    # =========================================

    get_user(uid)["my_keys"].append({

        "game": game,
        "days": days,
        "key": key,
        "date": now(),
        "is_reseller": True

    })

    # =========================================
    # HISTORY
    # =========================================

    get_user(uid)["history"].append(
        f"Reseller Bought {game} {days}D"
    )

    get_user(uid)["transactions"].append(
        f"-₹{price} Reseller Key • {now()}"
    )

    save_data(users)

    # =========================================
    # SEND KEY
    # =========================================

    await query.message.reply_text(
        f"""
╔════════════════════╗
   ✅ RESELLER PURCHASE
╚════════════════════╝

🎮 GAME :
{game}

📅 VALIDITY :
{days} Days

💰 RESELLER PRICE :
₹{price}

━━━━━━━━━━━━━━━━━━

🔑 YOUR PREMIUM KEY :

`{key}`

━━━━━━━━━━━━━━━━━━

🔥 RESELLER DISCOUNT APPLIED
""",
        parse_mode="Markdown"
    )

# =========================================
# STOCK PANEL
# =========================================

async def stock(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    text = """
╔════════════════════╗
        📦 STOCK
╚════════════════════╝
"""

    for game in KEYS:

        text += f"""

━━━━━━━━━━━━━━━━━━

🎮 {game}

3 DAYS  : {len(KEYS[game]['3'])}
10 DAYS : {len(KEYS[game]['10'])}
30 DAYS : {len(KEYS[game]['30'])}
90 DAYS : {len(KEYS[game]['90'])}
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# BALANCE PANEL
# =========================================

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    bal = get_user(uid)["balance"]

    text = f"""
╔════════════════════╗
      💰 MY BALANCE
╚════════════════════╝

👤 USER :
{query.from_user.first_name}

━━━━━━━━━━━━━━━━━━

💵 AVAILABLE BALANCE :
₹{bal}

━━━━━━━━━━━━━━━━━━

⚡ USE THIS BALANCE
TO BUY PREMIUM KEYS
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "💳 Deposit",
                callback_data="deposit"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        
# =========================================
# PROFILE PANEL
# =========================================

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    # =========================================
    # USER CHECK
    # =========================================

    if uid not in users:

        await query.message.reply_text(
            "❌ USER DATA NOT FOUND"
        )

        return

    data = get_user(uid)

    # =========================================
    # SAFE VALUES
    # =========================================

    level = data.get("level", "Bronze")

    balance = data.get("balance", 0)

    referrals = data.get("referrals", 0)

    pending_referrals = data.get(
        "pending_referrals",
        0
    )

    keys_bought = data.get("keys_bought", 0)

    total_spent = data.get("total_spent", 0)

    reseller_status = (
        "ACTIVE ✅"
        if data.get("is_reseller", False)
        else "DISABLED ❌"
    )

    reseller_sales = data.get(
        "reseller_sales",
        0
    )

    reseller_spent = data.get(
        "reseller_spent",
        0
    )

    join_date = data.get(
        "join_date",
        "Unknown"
    )

    # =========================================
# PROFILE PANEL
# =========================================

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    # =========================================
    # USER EXISTS CHECK
    # =========================================

    if uid not in users:

        users[uid] = {
            "balance": 0,
            "referrals": 0,
            "pending_referrals": 0,
            "keys_bought": 0,
            "total_spent": 0,
            "is_reseller": False,
            "reseller_sales": 0,
            "reseller_spent": 0,
            "join_date": datetime.now().strftime("%d-%m-%Y"),
            "level": "Bronze"
        }

        save_data(users)

    data = get_user(uid)

    # =========================================
    # SAFE DATA GET
    # =========================================

    level = data.get("level", "Bronze")

    balance = data.get("balance", 0)

    referrals = data.get("referrals", 0)

    pending_referrals = data.get(
        "pending_referrals",
        0
    )

    keys_bought = data.get(
        "keys_bought",
        0
    )

    total_spent = data.get(
        "total_spent",
        0
    )

    reseller_sales = data.get(
        "reseller_sales",
        0
    )

    reseller_spent = data.get(
        "reseller_spent",
        0
    )

    join_date = data.get(
        "join_date",
        "Unknown"
    )

    is_reseller = data.get(
        "is_reseller",
        False
    )

    reseller_status = (
        "ACTIVE ✅"
        if is_reseller
        else "NOT ACTIVE ❌"
    )

    # =========================================
    # PROFILE TEXT
    # =========================================

    text = f"""
╔════════════════════╗
       👤 MY PROFILE
╚════════════════════╝

👤 NAME :
{query.from_user.first_name}

🆔 USER ID :
{uid}

🏆 LEVEL :
{level}

💰 WALLET BALANCE :
₹{balance}

━━━━━━━━━━━━━━━━━━

👥 TOTAL REFERRALS :
{referrals}

⏳ PENDING REFERRALS :
{pending_referrals}

━━━━━━━━━━━━━━━━━━

🛒 KEYS PURCHASED :
{keys_bought}

💸 TOTAL SPENT :
₹{total_spent}

━━━━━━━━━━━━━━━━━━

♻️ RESELLER STATUS :
{reseller_status}

🛍 RESELLER SALES :
{reseller_sales}

💵 RESELLER SPENT :
₹{reseller_spent}

━━━━━━━━━━━━━━━━━━

📅 JOIN DATE :
{join_date}

━━━━━━━━━━━━━━━━━━

🔥 PREMIUM USER PROFILE
"""

    # =========================================
    # BUTTONS
    # =========================================

    keyboard = [

        [
            InlineKeyboardButton(
                "💰 Balance",
                callback_data="balance"
            ),

            InlineKeyboardButton(
                "🔑 My Keys",
                callback_data="mykeys"
            )
        ],

        [
            InlineKeyboardButton(
                "📜 Transactions",
                callback_data="transactions"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    # =========================================
    # SAFE MESSAGE EDIT
    # =========================================

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except Exception:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# =========================================
# DOWNLOAD PANEL
# =========================================

async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    text = """
╔════════════════════╗
       📥 DOWNLOAD
╚════════════════════╝

⚡ DOWNLOAD MODS/APPS

━━━━━━━━━━━━━━━━━━

🎮 AVAILABLE DOWNLOADS

✅ 8 BALL POOL
✅ CARROM
✅ SOCCER

━━━━━━━━━━━━━━━━━━

⚠️ CONTACT SUPPORT
FOR DOWNLOAD FILES
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "🆘 Support",
                url="https://t.me/yourusername"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# SUPPORT PANEL
# =========================================

async def support(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    text = """
╔════════════════════╗
         🆘 SUPPORT
╚════════════════════╝

⚡ NEED HELP?

CONTACT OUR SUPPORT TEAM

━━━━━━━━━━━━━━━━━━

✅ PAYMENT ISSUE
✅ KEY ISSUE
✅ LOGIN ISSUE
✅ RESELLER ISSUE

━━━━━━━━━━━━━━━━━━

🔥 FAST REPLY SUPPORT
"""

    keyboard = [

        [
            InlineKeyboardButton(
                "📩 CONTACT ADMIN",
                url="https://t.me/yourusername"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    
    # =========================================
# LEADERBOARD PANEL
# =========================================

async def leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    # =========================================
    # SORT REFERRALS
    # =========================================

    sorted_users = sorted(
        users.items(),
        key=lambda x: x[1]["referrals"],
        reverse=True
    )

    text = """
╔════════════════════╗
      🥇 LEADERBOARD
╚════════════════════╝

🔥 TOP REFERRAL USERS
"""

    rank = 1

    for uid, data in sorted_users[:10]:

        text += f"""

━━━━━━━━━━━━━━━━━━

#{rank}

👤 USER ID :
{uid}

👥 REFERRALS :
{data['referrals']}

🏆 LEVEL :
{data.get("level", "Bronze")}
"""

        rank += 1

    keyboard = [

        [
            InlineKeyboardButton(
                "🏆 Top Buyers",
                callback_data="top_buyers"
            )
        ],

        [
            InlineKeyboardButton(
                "♻️ Top Resellers",
                callback_data="top_resellers"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# TOP BUYERS
# =========================================

async def top_buyers(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    # =========================================
    # SORT USERS
    # =========================================

    sorted_users = sorted(
        users.items(),
        key=lambda x: x[1]["total_spent"],
        reverse=True
    )

    text = """
╔════════════════════╗
        🏆 TOP BUYERS
╚════════════════════╝

🔥 HIGHEST SPENDERS
"""

    rank = 1

    for uid, data in sorted_users[:10]:

        text += f"""

━━━━━━━━━━━━━━━━━━

#{rank}

👤 USER ID :
{uid}

💸 TOTAL SPENT :
₹{data['total_spent']}

🛒 KEYS BOUGHT :
{data['keys_bought']}
"""

        rank += 1

    keyboard = [

        [
            InlineKeyboardButton(
                "🥇 Leaderboard",
                callback_data="leaderboard"
            )
        ],

        [
            InlineKeyboardButton(
                "♻️ Top Resellers",
                callback_data="top_resellers"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# TOP RESELLERS
# =========================================

async def top_resellers(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    # =========================================
    # SAFE FILTER RESELLERS
    # =========================================

    reseller_users = {

        uid: data

        for uid, data in users.items()

        if data.get("is_reseller", False)

    }

    # =========================================
    # NO RESELLERS
    # =========================================

    if len(reseller_users) == 0:

        text = """
╔════════════════════╗
      ♻️ TOP RESELLERS
╚════════════════════╝

❌ NO ACTIVE RESELLERS
FOUND RIGHT NOW
"""

    else:

        # =========================================
        # SORT RESELLERS
        # =========================================

        sorted_resellers = sorted(

            reseller_users.items(),

            key=lambda x: x[1].get(
                "reseller_sales",
                0
            ),

            reverse=True

        )

        text = """
╔════════════════════╗
      ♻️ TOP RESELLERS
╚════════════════════╝

🔥 BEST RESELLERS RANKING
"""

        rank = 1

        # =========================================
        # TOP 10
        # =========================================

        for uid, data in sorted_resellers[:10]:

            sales = data.get(
                "reseller_sales",
                0
            )

            spent = data.get(
                "reseller_spent",
                0
            )

            level = data.get(
                "level",
                "Bronze"
            )

            text += f"""

━━━━━━━━━━━━━━━━━━

🏅 RANK :
#{rank}

👤 USER ID :
{uid}

🏆 LEVEL :
{level}

🛒 TOTAL SALES :
{sales}

💸 TOTAL SPENT :
₹{spent}
"""

            rank += 1

        # =========================================
        # TOTAL RESELLERS
        # =========================================

        text += f"""

━━━━━━━━━━━━━━━━━━

👥 TOTAL ACTIVE RESELLERS :
{len(reseller_users)}

🔥 KEEP SELLING & GROW
YOUR RANK
"""

    # =========================================
    # BUTTONS
    # =========================================

    keyboard = [

        [
            InlineKeyboardButton(
                "🥇 Leaderboard",
                callback_data="leaderboard"
            ),

            InlineKeyboardButton(
                "🏆 Top Buyers",
                callback_data="top_buyers"
            )
        ],

        [
            InlineKeyboardButton(
                "👤 Profile",
                callback_data="profile"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    # =========================================
    # SAFE EDIT
    # =========================================

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    # =========================================
# MY KEYS DETAILS PANEL
# =========================================

async def detailed_mykeys(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    data = get_user(uid)["my_keys"]

    # =========================================
    # NO KEYS
    # =========================================

    if len(data) == 0:

        text = """
╔════════════════════╗
       🔑 MY KEYS
╚════════════════════╝

❌ YOU HAVE NOT
PURCHASED ANY KEYS
"""

    else:

        text = """
╔════════════════════╗
       🔑 MY KEYS
╚════════════════════╝
"""

        total = len(data)

        text += f"""

🛒 TOTAL PURCHASED :
{total}
"""

        count = 1

        for item in reversed(data[-15:]):

            reseller_tag = (
                "YES"
                if item.get("is_reseller")
                else "NO"
            )

            text += f"""

━━━━━━━━━━━━━━━━━━

🔢 KEY NUMBER :
{count}

🎮 GAME :
{item['game']}

📅 VALIDITY :
{item['days']} DAYS

♻️ RESELLER :
{reseller_tag}

🗓 DATE :
{item['date']}

🔑 KEY :

`{item['key']}`
"""

            count += 1

    keyboard = [

        [
            InlineKeyboardButton(
                "📜 Transactions",
                callback_data="transactions"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# ADVANCED TRANSACTIONS
# =========================================

async def advanced_transactions(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    txns = get_user(uid)["transactions"]

    balance = get_user(uid)["balance"]

    # =========================================
    # EMPTY
    # =========================================

    if len(txns) == 0:

        text = """
╔════════════════════╗
     📜 TRANSACTIONS
╚════════════════════╝

❌ NO TRANSACTION FOUND
"""

    else:

        text = f"""
╔════════════════════╗
     📜 TRANSACTIONS
╚════════════════════╝

💰 CURRENT BALANCE :
₹{balance}

━━━━━━━━━━━━━━━━━━
"""

        count = 1

        for txn in reversed(txns[-20:]):

            text += f"""

{count}. {txn}
"""

            count += 1

    keyboard = [

        [
            InlineKeyboardButton(
                "🔑 My Keys",
                callback_data="mykeys"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# =========================================
# USER HISTORY PANEL
# =========================================

async def user_history(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    uid = str(query.from_user.id)

    history = get_user(uid)["history"]

    # =========================================
    # EMPTY
    # =========================================

    if len(history) == 0:

        text = """
╔════════════════════╗
       📚 HISTORY
╚════════════════════╝

❌ NO HISTORY FOUND
"""

    else:

        text = """
╔════════════════════╗
       📚 HISTORY
╚════════════════════╝
"""

        count = 1

        for item in reversed(history[-20:]):

            text += f"""

━━━━━━━━━━━━━━━━━━

{count}. {item}
"""

            count += 1

    keyboard = [

        [
            InlineKeyboardButton(
                "📜 Transactions",
                callback_data="transactions"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    await query.message.edit_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    
   # =========================================
# ADMIN PANEL
# =========================================

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    # =========================================
    # ADMIN CHECK
    # =========================================

    if query.from_user.id != ADMIN_ID:

        await query.message.reply_text(
            "❌ ACCESS DENIED"
        )

        return

    # =========================================
    # SAFE STATS
    # =========================================

    total_users = len(users)

    total_balance = sum(

        users[u].get("balance", 0)

        for u in users

    )

    total_keys = sum(

        users[u].get("keys_bought", 0)

        for u in users

    )

    total_referrals = sum(

        users[u].get("referrals", 0)

        for u in users

    )

    total_resellers = sum(

        1

        for u in users

        if users[u].get("is_reseller", False)

    )

    total_spent = sum(

        users[u].get("total_spent", 0)

        for u in users

    )

    # =========================================
    # PANEL TEXT
    # =========================================

    text = f"""
╔════════════════════╗
       ⚙️ ADMIN PANEL
╚════════════════════╝

👥 TOTAL USERS :
{total_users}

💰 TOTAL USER BALANCE :
₹{total_balance}

🛒 TOTAL KEYS SOLD :
{total_keys}

💸 TOTAL SALES :
₹{total_spent}

👥 TOTAL REFERRALS :
{total_referrals}

♻️ ACTIVE RESELLERS :
{total_resellers}

━━━━━━━━━━━━━━━━━━

🔥 FULL ADMIN CONTROL
PANEL ACTIVE
"""

    # =========================================
    # BUTTONS
    # =========================================

    keyboard = [

        [
            InlineKeyboardButton(
                "➕ Add Balance",
                callback_data="admin_balance"
            ),

            InlineKeyboardButton(
                "🔑 Add Keys",
                callback_data="admin_add"
            )
        ],

        [
            InlineKeyboardButton(
                "📦 Stock",
                callback_data="stock"
            ),

            InlineKeyboardButton(
                "📚 User History",
                callback_data="admin_history"
            )
        ],

        [
            InlineKeyboardButton(
                "🏆 Top Buyers",
                callback_data="top_buyers"
            ),

            InlineKeyboardButton(
                "♻️ Top Resellers",
                callback_data="top_resellers"
            )
        ],

        [
            InlineKeyboardButton(
                "🔙 Back",
                callback_data="back"
            )
        ]

    ]

    # =========================================
    # SAFE EDIT
    # =========================================

    try:

        await query.message.edit_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:

        await query.message.reply_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# =========================================
# ADD BALANCE PANEL
# =========================================

async def admin_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    await query.message.reply_text(
        """
╔════════════════════╗
      ➕ ADD BALANCE
╚════════════════════╝

SEND DETAILS LIKE:

user_id amount

EXAMPLE:
123456789 500
"""
    )

    return ADD_AMOUNT

# =========================================
# RECEIVE BALANCE
# =========================================

async def receive_balance(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    try:

        data = update.message.text.split()

        user_id = str(data[0])

        amount = int(data[1])

        if user_id not in users:

            await update.message.reply_text(
                "❌ USER NOT FOUND"
            )

            return ADD_AMOUNT

        users[user_id]["balance"] += amount

        users[user_id]["transactions"].append(
            f"+₹{amount} Admin Balance • {now()}"
        )

        save_data(users)

        # =========================================
        # USER MESSAGE
        # =========================================

        try:

            await context.bot.send_message(
                chat_id=int(user_id),
                text=f"""
╔════════════════════╗
    🎁 BALANCE ADDED
╚════════════════════╝

💰 AMOUNT :
₹{amount}

⚡ ADMIN ADDED MONEY
TO YOUR WALLET
"""
            )

        except:
            pass

        await update.message.reply_text(
            f"""
✅ BALANCE ADDED

USER :
{user_id}

AMOUNT :
₹{amount}
"""
        )

    except Exception as e:

        await update.message.reply_text(
            f"❌ ERROR\n\n{e}"
        )

    return ConversationHandler.END

# =========================================
# ADD KEYS PANEL
# =========================================

async def admin_add(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    text = """
╔════════════════════╗
         🔑 ADD KEYS
╚════════════════════╝

SEND KEYS USING FORMAT:

GAME
DAYS
KEY1
KEY2
KEY3

━━━━━━━━━━━━━━━━━━

EXAMPLE:

8BP
30
ABC123
XYZ789
TEST456
"""

    await query.message.reply_text(text)

    return ADD_KEYS

# =========================================
# RECEIVE KEYS
# =========================================

async def receive_keys(update: Update, context: ContextTypes.DEFAULT_TYPE):

    # =========================================
    # ADMIN CHECK
    # =========================================

    if update.effective_user.id != ADMIN_ID:

        await update.message.reply_text(
            "❌ ACCESS DENIED"
        )

        return ConversationHandler.END

    try:

        # =========================================
        # SPLIT LINES
        # =========================================

        raw_text = update.message.text.strip()

        lines = raw_text.split("\n")

        # REMOVE EMPTY LINES
        lines = [
            line.strip()
            for line in lines
            if line.strip()
        ]

        # =========================================
        # MINIMUM FORMAT CHECK
        # =========================================

        if len(lines) < 3:

            await update.message.reply_text(
                """
❌ INVALID FORMAT

✅ CORRECT FORMAT :

GAME
DAYS
KEY1
KEY2
KEY3

━━━━━━━━━━━━━━━━━━

EXAMPLE :

8BP
30
ABC123
XYZ789
TEST456
"""
            )

            return ADD_KEYS

        # =========================================
        # GET DATA
        # =========================================

        game = lines[0]

        days = lines[1]

        keys = lines[2:]

        # =========================================
        # GAME CHECK
        # =========================================

        if game not in KEYS:

            available_games = "\n".join(KEYS.keys())

            await update.message.reply_text(
                f"""
❌ INVALID GAME

✅ AVAILABLE GAMES :

{available_games}
"""
            )

            return ADD_KEYS

        # =========================================
        # DAYS CHECK
        # =========================================

        if days not in KEYS[game]:

            await update.message.reply_text(
                """
❌ INVALID VALIDITY

✅ AVAILABLE DAYS :

3
10
30
90
"""
            )

            return ADD_KEYS

        # =========================================
        # DUPLICATE FILTER
        # =========================================

        existing_keys = set(KEYS[game][days])

        added = 0

        duplicate = 0

        for key in keys:

            clean_key = key.strip()

            # EMPTY CHECK
            if not clean_key:
                continue

            # DUPLICATE CHECK
            if clean_key in existing_keys:

                duplicate += 1

                continue

            # ADD KEY
            KEYS[game][days].append(clean_key)

            existing_keys.add(clean_key)

            added += 1

        # =========================================
        # NO KEYS ADDED
        # =========================================

        if added == 0:

            await update.message.reply_text(
                """
❌ NO NEW KEYS ADDED

⚠️ ALL KEYS WERE DUPLICATES
"""
            )

            return ADD_KEYS

        # =========================================
        # SAVE
        # =========================================

        save_data(users)

        # =========================================
        # SUCCESS MESSAGE
        # =========================================

        total_stock = len(KEYS[game][days])

        await update.message.reply_text(
            f"""
╔════════════════════╗
    ✅ KEYS ADDED
╚════════════════════╝

🎮 GAME :
{game}

📅 VALIDITY :
{days} DAYS

━━━━━━━━━━━━━━━━━━

🔑 NEW KEYS ADDED :
{added}

♻️ DUPLICATES SKIPPED :
{duplicate}

📦 TOTAL STOCK :
{total_stock}

━━━━━━━━━━━━━━━━━━

🔥 STOCK UPDATED SUCCESSFULLY
"""
        )

    except Exception as e:

        print(e)

        await update.message.reply_text(
            f"""
❌ ERROR OCCURRED

{e}
"""
        )

    return ConversationHandler.END

# =========================================
# ADMIN USER HISTORY
# =========================================

async def admin_history(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    if query.from_user.id != ADMIN_ID:
        return

    text = """
╔════════════════════╗
      📚 USER HISTORY
╚════════════════════╝

SEND USER ID TO CHECK
FULL USER DETAILS
"""

    await query.message.reply_text(text)

# =========================================
# CHECK USER DETAILS
# =========================================

async def check_user(update: Update, context: ContextTypes.DEFAULT_TYPE):

    # =========================================
    # ADMIN CHECK
    # =========================================

    if update.effective_user.id != ADMIN_ID:

        await update.message.reply_text(
            "❌ ACCESS DENIED"
        )

        return

    # =========================================
    # GET USER ID
    # =========================================

    uid = update.message.text.strip()

    # =========================================
    # USER CHECK
    # ===================================

    data = get_user(uid)

    # =========================================
    # SAFE VALUES
    # =========================================

    level = data.get(
        "level",
        "Bronze"
    )

    balance = data.get(
        "balance",
        0
    )

    referrals = data.get(
        "referrals",
        0
    )

    pending_referrals = data.get(
        "pending_referrals",
        0
    )

    keys_bought = data.get(
        "keys_bought",
        0
    )

    total_spent = data.get(
        "total_spent",
        0
    )

    reseller_status = (

        "ACTIVE ✅"

        if data.get(
            "is_reseller",
            False
        )

        else "DISABLED ❌"

    )

    reseller_sales = data.get(
        "reseller_sales",
        0
    )

    reseller_spent = data.get(
        "reseller_spent",
        0
    )

    join_date = data.get(
        "join_date",
        "Unknown"
    )

    # =========================================
    # USER DETAILS TEXT
    # =========================================

    text = f"""
╔════════════════════╗
      👤 USER DETAILS
╚════════════════════╝

🆔 USER ID :
{uid}

🏆 USER LEVEL :
{level}

💰 WALLET BALANCE :
₹{balance}

━━━━━━━━━━━━━━━━━━

👥 TOTAL REFERRALS :
{referrals}

⏳ PENDING REFERRALS :
{pending_referrals}

━━━━━━━━━━━━━━━━━━

🛒 KEYS PURCHASED :
{keys_bought}

💸 TOTAL SPENT :
₹{total_spent}

━━━━━━━━━━━━━━━━━━

♻️ RESELLER STATUS :
{reseller_status}

🛍 RESELLER SALES :
{reseller_sales}

💵 RESELLER SPENT :
₹{reseller_spent}

━━━━━━━━━━━━━━━━━━

📅 JOIN DATE :
{join_date}

━━━━━━━━━━━━━━━━━━

🔥 USER DATA LOADED
SUCCESSFULLY
"""

    # =========================================
    # SEND MESSAGE
    # =========================================

    await update.message.reply_text(text)

# =========================================
# DASHBOARD BUTTON
# =========================================

async def dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await admin_panel(update, context)
    
    # =========================================
# CONVERSATION HANDLERS
# =========================================

custom_amount_handler = ConversationHandler(

    entry_points=[
        CallbackQueryHandler(
            custom_amount,
            pattern="^custom_amount$"
        )
    ],

    states={

        WAIT_CUSTOM_AMOUNT: [

            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                custom_amount_receive
            )

        ]

    },

    fallbacks=[]

)

utr_handler = ConversationHandler(

    entry_points=[

        CallbackQueryHandler(
            confirm_payment,
            pattern="^confirm_"
        )

    ],

    states={

        WAIT_UTR: [

            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                receive_utr
            )

        ]

    },

    fallbacks=[]

)

reseller_utr_handler = ConversationHandler(

    entry_points=[

        CallbackQueryHandler(
            reseller_paid,
            pattern="^reseller_paid$"
        )

    ],

    states={

        WAIT_RESELLER_UTR: [

            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                receive_reseller_utr
            )

        ]

    },

    fallbacks=[]

)

admin_balance_handler = ConversationHandler(

    entry_points=[

        CallbackQueryHandler(
            admin_balance,
            pattern="^admin_balance$"
        )

    ],

    states={

        ADD_AMOUNT: [

            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                receive_balance
            )

        ]

    },

    fallbacks=[]

)

admin_keys_handler = ConversationHandler(

    entry_points=[

        CallbackQueryHandler(
            admin_add,
            pattern="^admin_add$"
        )

    ],

    states={

        ADD_KEYS: [

            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                receive_keys
            )

        ]

    },

    fallbacks=[]

)

# =========================================
# CREATE APPLICATION
# =========================================

app = ApplicationBuilder().token(
    BOT_TOKEN
).build()

# =========================================
# COMMAND HANDLERS
# =========================================

app.add_handler(
    CommandHandler("start", start)
)

app.add_handler(
    CommandHandler("restart", restart)
)

# =========================================
# CONVERSATION HANDLERS
# =========================================

app.add_handler(custom_amount_handler)

app.add_handler(utr_handler)

app.add_handler(reseller_utr_handler)

app.add_handler(admin_balance_handler)

app.add_handler(admin_keys_handler)

# =========================================
# CALLBACK BUTTONS
# =========================================

app.add_handler(
    CallbackQueryHandler(
        back,
        pattern="^back$"
    )
)

# =========================================
# BALANCE
# =========================================

app.add_handler(
    CallbackQueryHandler(
        balance,
        pattern="^balance$"
    )
)

# =========================================
# DEPOSIT
# =========================================

app.add_handler(
    CallbackQueryHandler(
        deposit,
        pattern="^deposit$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        pay_100,
        pattern="^pay_100$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        pay_200,
        pattern="^pay_200$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        pay_500,
        pattern="^pay_500$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        pay_1000,
        pattern="^pay_1000$"
    )
)

# =========================================
# BUY SYSTEM
# =========================================

app.add_handler(
    CallbackQueryHandler(
        buy,
        pattern="^buy$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        game_menu,
        pattern="^game_"
    )
)

app.add_handler(
    CallbackQueryHandler(
        buy_key,
        pattern="^buykey_"
    )
)

# =========================================
# REFERRAL
# =========================================

app.add_handler(
    CallbackQueryHandler(
        refer,
        pattern="^refer$"
    )
)

# =========================================
# PROFILE / STOCK
# =========================================

app.add_handler(
    CallbackQueryHandler(
        stock,
        pattern="^stock$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        profile,
        pattern="^profile$"
    )
)

# =========================================
# MY KEYS / TRANSACTIONS
# =========================================

app.add_handler(
    CallbackQueryHandler(
        detailed_mykeys,
        pattern="^mykeys$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        advanced_transactions,
        pattern="^transactions$"
    )
)

# =========================================
# LEADERBOARDS
# =========================================

app.add_handler(
    CallbackQueryHandler(
        leaderboard,
        pattern="^leaderboard$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        top_buyers,
        pattern="^top_buyers$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        top_resellers,
        pattern="^top_resellers$"
    )
)

# =========================================
# RESELLER
# =========================================

app.add_handler(
    CallbackQueryHandler(
        reseller,
        pattern="^reseller$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        activate_reseller,
        pattern="^activate_reseller$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        reseller_buy,
        pattern="^reseller_buy$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        reseller_game,
        pattern="^rgame_"
    )
)

app.add_handler(
    CallbackQueryHandler(
        reseller_buy_key,
        pattern="^rbuy_"
    )
)

# =========================================
# ADMIN
# =========================================

# NORMAL PAYMENT APPROVE
# approve_123456_500

app.add_handler(
    CallbackQueryHandler(
        approve,
        pattern=r"^approve_\d+_\d+$"
    )
)

# RESELLER APPROVE
# approve_reseller_123456

app.add_handler(
    CallbackQueryHandler(
        approve_reseller,
        pattern=r"^approve_reseller_\d+$"
    )
)

# ADMIN DASHBOARD

app.add_handler(
    CallbackQueryHandler(
        dashboard,
        pattern=r"^dashboard$"
    )
)

# ADMIN HISTORY

app.add_handler(
    CallbackQueryHandler(
        admin_history,
        pattern=r"^admin_history$"
    )
)

# =========================================
# SUPPORT / DOWNLOAD
# =========================================

app.add_handler(
    CallbackQueryHandler(
        support,
        pattern="^support$"
    )
)

app.add_handler(
    CallbackQueryHandler(
        download,
        pattern="^download$"
    )
)

# =========================================
# ADMIN USER CHECK
# =========================================

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        check_user
    )
)

# =========================================
# BOT COMMANDS
# =========================================

async def set_commands(app):

    commands = [

        BotCommand(
            "start",
            "Start The Bot"
        ),

        BotCommand(
            "restart",
            "Restart Bot"
        )

    ]

    await app.bot.set_my_commands(
        commands
    )

# =========================================
# STARTUP
# =========================================

async def on_startup(app):

    await set_commands(app)

    print("""
==================================
🔥 SNAKE ENGINE BOT STARTED
==================================
""")

# =========================================
# MAIN
# =========================================

if __name__ == "__main__":

    app.post_init = on_startup

    print("⚡ BOT IS RUNNING...")

    app.run_polling()