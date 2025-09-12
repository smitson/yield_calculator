"""Yield Calculator - Property investment analysis tool."""

__version__ = "0.1.0"
__author__ = "Yield Calculator Team"
__description__ = "Property yield calculator for investors with crime data and tenant desirability analysis"

from .app import create_app

__all__ = ["create_app"]
