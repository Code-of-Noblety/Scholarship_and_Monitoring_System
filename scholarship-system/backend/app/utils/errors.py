"""One error type for the whole API, always answered as JSON."""

from flask import jsonify, request
from werkzeug.exceptions import HTTPException


class ApiError(Exception):
    """Raise this anywhere to stop and send {"error": message}."""

    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return jsonify({"error": error.message}), error.status

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        # Keep JSON for the API, normal pages for everything else.
        if request.path.startswith("/api/"):
            return jsonify({"error": error.description}), error.code
        return error

    @app.errorhandler(Exception)
    def handle_unexpected(error):
        app.logger.exception("Unexpected error")
        if request.path.startswith("/api/"):
            return jsonify({"error": "Something went wrong on the server."}), 500
        raise error
