import asyncio
import logging
import os
import sqlite3
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "").strip()
DB_PATH = os.environ.get("DB_PATH", "bot.db")

ASK_NAME, ASK_PHONE, ASK_SERVICE, ASK_DETAILS, ASK_FILE = range(5)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Zwe Htet Myat Graphic Designer bot is running")

    def log_message(self, format, *args):
        return


def start_health_server():
    port = int(os.environ.get("PORT", "10000"))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT,
                full_name TEXT,
                phone TEXT,
                first_seen TEXT NOT NULL,
                last_seen TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_id INTEGER NOT NULL,
                name TEXT,
                phone TEXT,
                service TEXT,
                details TEXT,
                file_id TEXT,
                created_at TEXT NOT NULL
            )"""
        )


def save_user(user):
    now = datetime.utcnow().isoformat(timespec="seconds")
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """INSERT INTO users (telegram_id, username, full_name, first_seen, last_seen)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(telegram_id) DO UPDATE SET
                 username=excluded.username, full_name=excluded.full_name,
                 last_seen=excluded.last_seen""",
            (user.id, user.username or "", user.full_name, now, now),
        )


def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("အချက်အလက်", callback_data="info"),
         InlineKeyboardButton("ဝန်ဆောင်မှုများ", callback_data="services")],
        [InlineKeyboardButton("ဈေးနှုန်း", callback_data="prices"),
         InlineKeyboardButton("Order တင်ရန်", callback_data="order")],
        [InlineKeyboardButton("ဆက်သွယ်ရန်", callback_data="contact")],
    ])


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    save_user(update.effective_user)
    text = (
        "မင်္ဂလာပါ 👋\n\n"
        "ကျွန်တော်က *Zwe Htet Myat Graphic Designer* ရဲ့ အကူအညီပေး bot ဖြစ်ပါတယ်။\n"
        "အောက်က Menu မှာ လိုချင်တာကို ရွေးချယ်ပါ။"
    )
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=main_menu())


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "အသုံးပြုရန် /start ကိုနှိပ်ပါ။ Order တင်ရန် Menu မှာ ‘Order တင်ရန်’ ကိုရွေးပါ။"
    )


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"သင့် Telegram ID က {update.effective_user.id} ပါ။\n"
        "ဒီနံပါတ်ကို Render ရဲ့ ADMIN_CHAT_ID မှာ ထည့်ပါ။"
    )


async def chat_id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    await update.message.reply_text(
        f"ဒီ chat ရဲ့ Chat ID က {chat.id} ပါ။\n"
        "Private group notification အတွက် ဒီနံပါတ်ကို Render ရဲ့ ADMIN_CHAT_ID မှာ ထည့်ပါ။"
    )


async def test_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not ADMIN_CHAT_ID:
        await update.message.reply_text("ADMIN_CHAT_ID မထည့်ရသေးပါ။ Render Environment ကိုစစ်ပါ။")
        return
    try:
        admin_id = int(ADMIN_CHAT_ID)
        await context.bot.send_message(
            chat_id=admin_id,
            text="✅ Admin notification test အောင်မြင်ပါတယ်။ ဒီ bot က Admin ဆီ စာပို့နိုင်ပါပြီ။",
        )
        await update.message.reply_text("Admin test message ပို့ပြီးပါပြီ။ Admin chat ကိုစစ်ပါ။")
    except Exception as exc:
        logger.exception("Admin test failed (check ADMIN_CHAT_ID; error=%s)", exc)
        await update.message.reply_text(
            "Admin test မအောင်မြင်ပါ။ Render Logs ထဲက ‘Admin test failed’ နောက်က error ကိုစစ်ပါ။"
        )


async def begin_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Order တင်ရန် အမည်/brand အမည်ကို ရိုက်ထည့်ပေးပါ။")
    return ASK_NAME


async def services_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ဝန်ဆောင်မှုများ\n\n• Logo Design\n• Facebook/Instagram Post Design\n• Banner / Poster / Flyer\n• Business Card\n• YouTube Thumbnail\n• အခြား Custom Design",
        reply_markup=main_menu(),
    )


async def prices_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ဈေးနှုန်းများ\n\nဈေးနှုန်းသည် ဒီဇိုင်းအမျိုးအစား၊ အရွယ်အစား၊ အကြိမ်ရေ နှင့် လိုအပ်ချက်ပေါ်မူတည်ပါတယ်။ တိကျတဲ့ quotation ရဖို့ /order ကိုအသုံးပြုပါ။",
        reply_markup=main_menu(),
    )


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "ဆက်သွယ်ရန်\n\nOrder တင်ပြီးနောက် admin က Telegram မှတစ်ဆင့် ပြန်လည်ဆက်သွယ်ပေးပါမယ်။",
        reply_markup=main_menu(),
    )


async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    texts = {
        "info": "*Zwe Htet Myat Graphic Designer*\n\nLogo၊ Social Media Design၊ Poster၊ Flyer နှင့် အခြား Graphic Design ဝန်ဆောင်မှုများကို မှာယူနိုင်ပါတယ်။",
        "services": "ဝန်ဆောင်မှုများ\n\n• Logo Design\n• Facebook/Instagram Post Design\n• Banner / Poster / Flyer\n• Business Card\n• YouTube Thumbnail\n• အခြား Custom Design",
        "prices": "ဈေးနှုန်းများ\n\nဈေးနှုန်းသည် ဒီဇိုင်းအမျိုးအစား၊ အရွယ်အစား၊ အကြိမ်ရေ နှင့် လိုအပ်ချက်ပေါ်မူတည်ပါတယ်။ တိကျတဲ့ quotation ရဖို့ Order တင်ပါ။",
        "contact": "ဆက်သွယ်ရန်\n\nOrder တင်ပြီးနောက် admin က Telegram မှတစ်ဆင့် ပြန်လည်ဆက်သွယ်ပေးပါမယ်။",
    }
    if data == "order":
        context.user_data.clear()
        await query.message.reply_text("Order တင်ရန် အမည်/brand အမည်ကို ရိုက်ထည့်ပေးပါ။")
        return ASK_NAME
    await query.message.reply_text(texts.get(data, "မတွေ့ပါ။"), reply_markup=main_menu())


async def order_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("ဆက်သွယ်ရန် ဖုန်းနံပါတ် သို့မဟုတ် Telegram username ပေးပါ။")
    return ASK_PHONE


async def order_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["phone"] = update.message.text
    await update.message.reply_text("လိုချင်တဲ့ ဝန်ဆောင်မှုကို ရွေးချယ်/ရိုက်ထည့်ပါ။ ဥပမာ - Logo Design")
    return ASK_SERVICE


async def order_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["service"] = update.message.text
    await update.message.reply_text("Design လိုအပ်ချက်၊ အရွယ်အစား၊ deadline စတာတွေကို အသေးစိတ်ရေးပေးပါ။")
    return ASK_DETAILS


async def order_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["details"] = update.message.text
    await update.message.reply_text("Reference ဓာတ်ပုံ/ဖိုင် ရှိရင် ပို့ပေးပါ။ မရှိရင် ‘မရှိပါ’ လို့ ရိုက်ပါ။")
    return ASK_FILE


async def order_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file_id = ""
    if update.message.photo:
        file_id = update.message.photo[-1].file_id
    elif update.message.document:
        file_id = update.message.document.file_id
    elif update.message.text:
        file_id = update.message.text

    user = update.effective_user
    data = context.user_data
    now = datetime.utcnow().isoformat(timespec="seconds")
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """INSERT INTO orders (telegram_id, name, phone, service, details, file_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user.id, data.get("name", ""), data.get("phone", ""),
             data.get("service", ""), data.get("details", ""), file_id, now),
        )
        order_id = cur.lastrowid

    admin_text = (
        f"🆕 Order အသစ် #{order_id}\n\n"
        f"အမည်: {data.get('name', '')}\n"
        f"ဆက်သွယ်ရန်: {data.get('phone', '')}\n"
        f"ဝန်ဆောင်မှု: {data.get('service', '')}\n"
        f"အသေးစိတ်: {data.get('details', '')}\n"
        f"User ID: {user.id}\n"
        f"အချိန်: {now}"
    )
    if ADMIN_CHAT_ID:
        try:
            await context.bot.send_message(chat_id=int(ADMIN_CHAT_ID), text=admin_text)
            logger.info("Admin notification sent successfully for order #%s", order_id)
            if update.message.photo:
                await context.bot.send_photo(chat_id=int(ADMIN_CHAT_ID), photo=file_id, caption=f"Order #{order_id} reference photo")
            elif update.message.document:
                await context.bot.send_document(chat_id=int(ADMIN_CHAT_ID), document=file_id, caption=f"Order #{order_id} reference file")
        except Exception as exc:
            logger.exception("Could not notify admin (check ADMIN_CHAT_ID; error=%s)", exc)
    else:
        logger.error("ADMIN_CHAT_ID is empty; order #%s was saved but no admin notification was sent", order_id)

    await update.message.reply_text(
        f"Order #{order_id} လက်ခံရရှိပါပြီ။ ကျေးဇူးတင်ပါတယ်။\nAdmin က မကြာမီ ပြန်လည်ဆက်သွယ်ပေးပါမယ်။",
        reply_markup=main_menu(),
    )
    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text("Order လုပ်ငန်းစဉ် ပယ်ဖျက်လိုက်ပါပြီ။", reply_markup=main_menu())
    return ConversationHandler.END


async def auto_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    save_user(update.effective_user)
    await update.message.reply_text(
        "မင်္ဂလာပါ။ Menu ထဲက အချက်အလက်၊ ဈေးနှုန်း၊ ဝန်ဆောင်မှု သို့မဟုတ် Order တင်ရန်ကို ရွေးချယ်ပါ။",
        reply_markup=main_menu(),
    )


def build_app():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable မသတ်မှတ်ရသေးပါ။")
    init_db()
    app = Application.builder().token(TOKEN).build()
    conversation = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(menu_callback, pattern="^order$"),
            CommandHandler("order", begin_order),
        ],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_name)],
            ASK_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_phone)],
            ASK_SERVICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_service)],
            ASK_DETAILS: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_details)],
            ASK_FILE: [MessageHandler((filters.PHOTO | filters.Document.ALL | filters.TEXT) & ~filters.COMMAND, order_file)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_user=True,
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("services", services_command))
    app.add_handler(CommandHandler("prices", prices_command))
    app.add_handler(CommandHandler("contact", contact_command))
    app.add_handler(CommandHandler("myid", my_id))
    app.add_handler(CommandHandler("chatid", chat_id_command))
    app.add_handler(CommandHandler("testadmin", test_admin))
    app.add_handler(conversation)
    app.add_handler(CallbackQueryHandler(menu_callback))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, auto_reply))
    return app


async def run_bot():
    app = build_app()
    await app.initialize()
    await app.start()
    await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


if __name__ == "__main__":
    threading.Thread(target=start_health_server, daemon=True).start()
    asyncio.run(run_bot())
