"""Application factory: builds and wires the Flask app."""

from flask import Flask, send_from_directory

from .cli import register_commands
from .config import Config
from .extensions import db
from .routes import register_routes
from .utils.errors import register_error_handlers


def create_app(config_object=Config):
    frontend = config_object.FRONTEND_DIR

    # The browser UI (frontend/) is served from the same address as the API.
    app = Flask(__name__, static_folder=frontend, static_url_path="")
    app.config.from_object(config_object)

    db.init_app(app)

    from . import models  # noqa: F401  (registers the tables)

    register_routes(app)
    register_error_handlers(app)
    register_commands(app)

    @app.get("/")
    def index():
        return send_from_directory(frontend, "index.html")

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"

        if response.mimetype == "text/html":
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; img-src 'self' data:; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                "font-src https://fonts.gstatic.com; script-src 'self'; "
                "frame-ancestors 'none'"
            )
        return response

    return app
