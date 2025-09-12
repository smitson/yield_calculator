"""API package initialization."""

from flask import Blueprint

from .yield_api import yield_bp
from .property_api import property_bp
from .health import health_bp

blueprints = [health_bp, yield_bp, property_bp]

__all__ = ["blueprints"]