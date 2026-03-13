from flask import Blueprint, current_app, jsonify, request

from webhook_listener.db import insert_event

bp = Blueprint("webhook", __name__)


@bp.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "invalid JSON"}), 400

    db_path = current_app.config["DB_PATH"]
    insert_event(db_path, data)
    return jsonify({"status": "ok"}), 200


@bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200
