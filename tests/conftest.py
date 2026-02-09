"""Test configuration and fixtures."""

import pytest
from decimal import Decimal
from datetime import datetime

from yield_calculator.app import create_app
from yield_calculator.core.config import Config
from yield_calculator.models.property import Property, RentalIncome, PropertyExpenses


class TestConfig(Config):
    """Test configuration."""
    TESTING: bool = True
    DEBUG: bool = False


@pytest.fixture
def app():
    """Create application for testing."""
    config = TestConfig()
    app = create_app(config)
    return app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def sample_property():
    """Sample property for testing."""
    return Property(
        address="123 Test Street, London",
        postcode="SW1A 1AA",
        property_type="flat",
        bedrooms=2,
        purchase_price=Decimal("300000"),
        current_value=Decimal("320000")
    )


@pytest.fixture
def sample_rental_income():
    """Sample rental income for testing."""
    return RentalIncome(
        monthly_rent=Decimal("2000"),
        deposit=Decimal("4000"),
        lease_start=datetime(2024, 1, 1),
        lease_end=datetime(2024, 12, 31)
    )


@pytest.fixture
def sample_expenses():
    """Sample property expenses for testing."""
    return PropertyExpenses(
        insurance=Decimal("500"),
        management_fees=Decimal("1200"),
        maintenance=Decimal("800"),
        council_tax=Decimal("1500"),
        ground_rent=Decimal("300"),
        service_charge=Decimal("600")
    )