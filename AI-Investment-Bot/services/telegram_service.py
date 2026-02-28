import os
from threading import Thread
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from datetime import date
import requests
from models import db, User, Goal
from services.stock_scorer import get_ranked_stocks


load_dotenv()
TOKEN = os.getenv('TELEGRAM_TOKEN')

# We'll assign Flask app later dynamically
flask_app = None  


# --- Command Handlers --- #

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    name = update.effective_user.first_name or "User"

    #  Use Flask app context for DB
    with flask_app.app_context():
        user = User.query.filter_by(chat_id=str(chat_id)).first()
        if not user:
            user = User(chat_id=str(chat_id), name=name)
            db.session.add(user)
            db.session.commit()

    await context.bot.send_message(
        chat_id=chat_id,
        text=f" Hello {name}! You're now registered.\nUse /setgoal <amount> <days> to set a goal, or /suggest for stock ideas."
    )


async def setgoal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    args = context.args

    if len(args) < 1:
        await update.message.reply_text("Usage: /setgoal <amount> [days]")
        return

    try:
        amount = float(args[0])
    except:
        await update.message.reply_text("Please provide a numeric amount. Example: /setgoal 5000 30")
        return

    days = int(args[1]) if len(args) > 1 else 30
    deadline = date.today()

    with flask_app.app_context():
        user = User.query.filter_by(chat_id=str(chat_id)).first()
        if not user:
            user = User(chat_id=str(chat_id), name=update.effective_user.first_name or "User")
            db.session.add(user)
            db.session.commit()

        goal = Goal(user_id=user.id, target_amount=amount, deadline=deadline)
        db.session.add(goal)
        db.session.commit()

    await update.message.reply_text(f" Goal set: Save ₹{amount} by {deadline.isoformat()}")


async def suggest_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(" Analyzing selected stocks... (this may take a few seconds)")

    symbols = ["TCS.NS", "INFY.NS", "RELIANCE.NS", "HDFCBANK.NS", "YESBANK.NS"]
    ranked = get_ranked_stocks(symbols)

    if not ranked:
        await update.message.reply_text(" Sorry, couldn't fetch stock data right now. Try again later.")
        return

    message_lines = [" *Investment Suggestions:*"]
    for r in ranked:
        message_lines.append(f"{r['symbol']} — ₹{r['price']} → {r['label']} (Score {r['score']})")

    await update.message.reply_text("\n".join(message_lines))


# Initializing Telegram Bot   #

def init_telegram_bot(app):
    global flask_app
    flask_app = app  

    if not TOKEN:
        print(" TELEGRAM_TOKEN not set; telegram bot disabled.")
        return

    # webhook error 1st 
    try:
        resp = requests.get(
            f"https://api.telegram.org/bot{TOKEN}/deleteWebhook?drop_pending_updates=true", timeout=10
        )
        if resp.ok:
            print("Old webhook cleared successfully ")
        else:
            print(" Webhook clear failed:", resp.text)
    except Exception as e:
        print("Webhook clear error:", e)

   
    telegram_app = ApplicationBuilder().token(TOKEN).build()
    telegram_app.add_handler(CommandHandler("start", start_command))
    telegram_app.add_handler(CommandHandler("setgoal", setgoal_command))
    telegram_app.add_handler(CommandHandler("suggest", suggest_command))

    # 
    t = Thread(target=telegram_app.run_polling, kwargs={"allowed_updates": None})
    t.daemon = True
    t.start()
    print(" Telegram bot started polling.")
