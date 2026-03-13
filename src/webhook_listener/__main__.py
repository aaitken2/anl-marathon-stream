from webhook_listener import config
from webhook_listener.app import create_app

app = create_app()
app.run(host="0.0.0.0", port=config.PORT, debug=config.DEBUG)
