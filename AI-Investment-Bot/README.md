# AI Investment Goal Bot - Full Starter Project (Flask + MySQL + Telegram)
This starter contains:
- Flask backend with SQLAlchemy (MySQL)
- Telegram bot integration (python-telegram-bot) with /start, /setgoal, /suggest
- Stock scoring module using yfinance (services/stock_scorer.py)
- Example REST endpoints for goals
- Tests stub and deployment hints

Quick start:
1. Install Python 3.10+ and MySQL server.
2. Create virtual env, activate it.
3. pip install -r requirements.txt
4. Copy .env.example to .env and fill credentials (MYSQL_* and TELEGRAM_TOKEN).
5. Initialize DB: python manage.py init-db
6. Run: python app.py  # starts Flask and Telegram bot (polling) for dev
7. Use /suggest in your Telegram bot to get stock rankings (yfinance required).

Notes:
- yfinance scrapes Yahoo data and may be rate-limited; for production, use paid APIs.
- For production Telegram use webhook (implement /webhook route) instead of polling.
