"""Tests for property models."""

import pytest
from decimal import Decimal
from datetime import datetime

from yeild_calculator.models.property import (
    Property, RentalIncome, PropertyExpenses, VoidPeriod
)


class TestProperty:
    """Test cases for Property model."""
    
    def test_valid_property(self, sample_property):
        """Test creating a valid property."""
        assert sample_property.address == "123 Test Street, London"
        assert sample_property.postcode == "SW1A 1AA"
        assert sample_property.bedrooms == 2
        assert sample_property.purchase_price == Decimal("300000")
    
    def test_postcode_validation(self):
        """Test postcode validation."""
        # Valid postcodes
        valid_postcodes = ["SW1A 1AA", "M1 1AA", "B33 8TH", "W1A 0AX"]
        
        for postcode in valid_postcodes:
            property_data = Property(
                address="Test Address",
                postcode=postcode,
                property_type="flat",
                bedrooms=2,
                purchase_price=Decimal("300000")
            )
            assert property_data.postcode == postcode.upper()
    
    def test_invalid_postcode(self):
        """Test invalid postcode validation."""
        with pytest.raises(ValueError, match="Invalid UK postcode format"):
            Property(
                address="Test Address",
                postcode="INVALID",
                property_type="flat",
                bedrooms=2,
                purchase_price=Decimal("300000")
            )
    
    def test_negative_bedrooms(self):
        """Test negative bedrooms validation."""
        with pytest.raises(ValueError):
            Property(
                address="Test Address",
                postcode="SW1A 1AA",
                property_type="flat",
                bedrooms=-1,
                purchase_price=Decimal("300000")
            )
    
    def test_zero_purchase_price(self):
        """Test zero purchase price validation."""
        with pytest.raises(ValueError):
            Property(
                address="Test Address",
                postcode="SW1A 1AA",
                property_type="flat",
                bedrooms=2,
                purchase_price=Decimal("0")
            )


class TestRentalIncome:
    """Test cases for RentalIncome model."""
    
    def test_valid_rental_income(self, sample_rental_income):
        """Test creating valid rental income."""
        assert sample_rental_income.monthly_rent == Decimal("2000")
        assert sample_rental_income.annual_income == Decimal("24000")
    
    def test_lease_date_validation(self):
        """Test lease date validation."""
        with pytest.raises(ValueError, match="Lease end date must be after start date"):
            RentalIncome(
                monthly_rent=Decimal("2000"),
                lease_start=datetime(2024, 12, 31),
                lease_end=datetime(2024, 1, 1)
            )
    
    def test_annual_income_calculation(self):
        """Test annual income calculation."""
        rental_income = RentalIncome(
            monthly_rent=Decimal("1500"),
            lease_start=datetime(2024, 1, 1),
            lease_end=datetime(2024, 12, 31)
        )
        assert rental_income.annual_income == Decimal("18000")


class TestPropertyExpenses:
    """Test cases for PropertyExpenses model."""
    
    def test_annual_recurring_expenses(self, sample_expenses):
        """Test annual recurring expenses calculation."""
        expected = (
            Decimal("500") +    # insurance
            Decimal("1200") +   # management_fees
            Decimal("800") +    # maintenance
            Decimal("1500") +   # council_tax
            Decimal("300") +    # ground_rent
            Decimal("600")      # service_charge
        )
        assert sample_expenses.annual_recurring_expenses == expected
    
    def test_total_upfront_costs(self):
        """Test total upfront costs calculation."""
        expenses = PropertyExpenses(
            legal_fees=Decimal("1500"),
            survey_costs=Decimal("800"),
            stamp_duty=Decimal("15000"),
            refurbishment=Decimal("10000")
        )
        
        expected = Decimal("27300")
        assert expenses.total_upfront_costs == expected
    
    def test_negative_expenses(self):
        """Test negative expenses validation."""
        with pytest.raises(ValueError):
            PropertyExpenses(insurance=Decimal("-100"))


class TestVoidPeriod:
    """Test cases for VoidPeriod model."""
    
    def test_valid_void_period(self):
        """Test creating valid void period."""
        void_period = VoidPeriod(
            start_date=datetime(2024, 1, 1),
            end_date=datetime(2024, 2, 1),
            reason="Tenant moved out",
            lost_rent=Decimal("2000")
        )
        
        assert void_period.duration_days == 31
        assert void_period.reason == "Tenant moved out"
    
    def test_void_period_no_end_date(self):
        """Test void period without end date (ongoing)."""
        void_period = VoidPeriod(
            start_date=datetime(2024, 1, 1),
            reason="Renovation",
            lost_rent=Decimal("4000")
        )
        
        # Duration should be calculated from start to now
        assert void_period.duration_days > 0
    
    def test_invalid_void_dates(self):
        """Test invalid void period dates."""
        with pytest.raises(ValueError, match="Void end date must be after start date"):
            VoidPeriod(
                start_date=datetime(2024, 2, 1),
                end_date=datetime(2024, 1, 1),
                reason="Invalid dates"
            )