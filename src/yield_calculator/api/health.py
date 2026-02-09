"""Health check and status endpoints."""

from flask import Blueprint, jsonify

health_bp = Blueprint('health', __name__, url_prefix='/health')


@health_bp.route('/')
def health_check():
    """Basic health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "yield-calculator",
        "version": "0.1.0"
    })


@health_bp.route('/ready')
def readiness_check():
    """Readiness check for deployment."""
    # Add checks for database, external APIs, etc.
    return jsonify({
        "status": "ready",
        "checks": {
            "api": "available"
        }
    })