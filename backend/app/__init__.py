from flask import Flask, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from api import register_blueprints
from .config import Config
from models.database import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    db.init_app(app)
    register_blueprints(app)

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify({"message": error.description}), error.code

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception(error)
        return jsonify({"message": "Internal server error"}), 500

    return app
