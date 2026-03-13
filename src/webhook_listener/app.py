from flask import Flask

from webhook_listener import config
from webhook_listener.db import init_db
from webhook_listener.routes import bp


def create_app(db_path: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or config.DB_PATH

    init_db(app.config["DB_PATH"])
    app.register_blueprint(bp)

    return app
