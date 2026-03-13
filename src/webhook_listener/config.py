import os


PORT = int(os.environ.get("WEBHOOK_PORT", "5000"))
DB_PATH = os.environ.get("WEBHOOK_DB_PATH", "events.db")
DEBUG = os.environ.get("WEBHOOK_DEBUG", "false").lower() in ("true", "1", "yes")
