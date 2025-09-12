"""Flask application factory and configuration."""

import os
from typing import Optional

from flask import Flask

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
    
    # Register blueprints
    for blueprint in blueprints:
        app.register_blueprint(blueprint)
    
    # Register error handlers
    register_error_handlers(app)
    
    return app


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