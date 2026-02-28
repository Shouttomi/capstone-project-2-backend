## Development notes
- Use the provided `manage.py init-db` to create tables.
- Set MYSQL_URI or use the individual MYSQL_* vars in `.env`.
- For production Telegram webhook, implement a `/webhook` route and use setWebhook.
