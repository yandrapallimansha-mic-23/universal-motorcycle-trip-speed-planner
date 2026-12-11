import logging

from flask import Flask, jsonify
from flask_cors import CORS
from pymongo.errors import DuplicateKeyError, PyMongoError
from werkzeug.exceptions import HTTPException

from .config import Config
from .database import DatabaseNotConfiguredError, MongoRepository
from .models.schemas import ApiError
from .routes.bike_routes import bike_routes
from .routes.trip_routes import trip_routes
from .routes.validation_routes import validation_routes


def create_app(test_config=None, repository=None, check_database=True):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    logging.basicConfig(
        level=app.config.get("LOG_LEVEL", logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app.extensions["repository"] = repository or MongoRepository(
        app.config["MONGODB_URI"],
        app.config["MONGODB_DATABASE"],
        app.config["MONGODB_SERVER_SELECTION_TIMEOUT_MS"],
    )
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization", "X-Admin-Token"],
    )

    app.register_blueprint(bike_routes)
    app.register_blueprint(trip_routes)
    app.register_blueprint(validation_routes)

    if check_database:
        check_database_connection(app)

    @app.get("/api/health")
    def health():
        app.extensions["repository"].ping()
        return jsonify({"status": "ok", "database": "connected"})

    @app.errorhandler(ApiError)
    def handle_api_error(error):
        body = {"error": error.message, "message": error.message}
        if error.details is not None:
            body["details"] = error.details
        return jsonify(body), error.status_code

    @app.errorhandler(DatabaseNotConfiguredError)
    def handle_database_not_configured(error):
        return jsonify({"error": str(error), "message": str(error)}), 503

    @app.errorhandler(DuplicateKeyError)
    def handle_duplicate_key(error):
        app.logger.info("Rejected duplicate MongoDB record: %s", error.details)
        return (
            jsonify(
                {
                    "error": "A record with the same unique value already exists.",
                    "message": "A record with the same unique value already exists.",
                }
            ),
            409,
        )

    @app.errorhandler(PyMongoError)
    def handle_database_error(error):
        app.logger.error(
            "MongoDB operation failed (%s).", type(error).__name__
        )
        return (
            jsonify(
                {
                    "error": "Database service is unavailable.",
                    "message": "Database service is unavailable.",
                }
            ),
            503,
        )

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return (
            jsonify({"error": error.description, "message": error.description}),
            error.code,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_error(_):
        app.logger.exception("Unhandled request error.")
        return (
            jsonify(
                {
                    "error": "An unexpected server error occurred.",
                    "message": "An unexpected server error occurred.",
                }
            ),
            500,
        )

    return app


def check_database_connection(app):
    try:
        repository = app.extensions["repository"]
        connect = getattr(repository, "connect", None)
        if callable(connect):
            connect()
        else:
            repository.ping()
    except (DatabaseNotConfiguredError, PyMongoError) as error:
        app.logger.error(
            "Database: Connection Failed (%s)", type(error).__name__
        )
        return False
    app.logger.info("Database: Connected")
    return True


app = create_app(check_database=False)


if __name__ == "__main__":
    check_database_connection(app)
    app.run(
        host="0.0.0.0",
        port=int(app.config.get("PORT", 5000)),
        debug=bool(app.config.get("DEBUG", False)),
    )
