import logging
import sqlite3

from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException

from .config import Config
from .database import close_db, init_db
from .routes.api import api


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.config.setdefault("MAX_CONTENT_LENGTH", 1024 * 1024)

    app.register_blueprint(api, url_prefix="/api")
    app.teardown_appcontext(close_db)

    @app.after_request
    def add_cors_headers(response):
        response.headers["Access-Control-Allow-Origin"] = app.config["CORS_ORIGIN"]
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, DELETE, OPTIONS"
        response.headers["Access-Control-Max-Age"] = "600"
        return response

    @app.errorhandler(sqlite3.IntegrityError)
    def handle_integrity_error(error):
        app.logger.info("Database constraint rejected a request: %s", error)
        return jsonify({"error": "The request conflicts with existing data."}), 409

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        message = "The requested resource was not found." if error.code == 404 else error.description
        return jsonify({"error": message}), error.code

    @app.errorhandler(500)
    def handle_server_error(error):
        app.logger.exception("Unhandled request error: %s", error)
        return jsonify({"error": "An unexpected server error occurred."}), 500

    logging.basicConfig(level=app.config["LOG_LEVEL"])

    if app.config.get("INITIALIZE_DATABASE", True):
        with app.app_context():
            init_db()

    return app
