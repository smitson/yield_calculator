"""Flask application factory and configuration."""

import os
from typing import Optional

from flask import Flask, render_template

from .api import blueprints
from .core.config import Config


def create_app(config: Optional[Config] = None) -> Flask:
    """Create and configure the Flask application.

    Args:
        config: Optional configuration object. If None, creates default config.

    Returns:
        Configured Flask application instance.
    """
    app = Flask(__name__)

    # Load configuration
    if config is None:
        config = Config()

    app.config.from_object(config)

    # Register API blueprints
    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    # Register frontend routes
    register_frontend_routes(app)

    # Register error handlers
    register_error_handlers(app)

    return app


def register_frontend_routes(app: Flask) -> None:
    """Register frontend page routes."""

    @app.route("/")
    def landing():
        return render_template("landing.html")

    @app.route("/app")
    def dashboard():
        return render_template("dashboard.html")


def register_error_handlers(app: Flask) -> None:
    """Register error handlers for the application."""

    @app.errorhandler(404)
    def not_found(error):
        return {"error": "Resource not found"}, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {"error": "Internal server error"}, 500


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)