"""Tests for yield calculation core functionality."""

import pytest
from decimal import Decimal

from yield_calculator.core.calculator import YieldCalculator


class TestYieldCalculator:
    """Test cases for YieldCalculator."""
    
    def test_calculate_gross_yield(self):
        """Test gross yield calculation."""
        calculator = YieldCalculator()
        
        # Test basic calculation
        annual_income = Decimal("24000")  # £2000/month
        property_value = Decimal("300000")
        
        gross_yield = calculator.calculate_gross_yield(annual_income, property_value)
        expected = Decimal("8.00")  # 8%
        
        assert gross_yield == expected
    
    def test_calculate_gross_yield_zero_property_value(self):
        """Test gross yield calculation with zero property value."""
        calculator = YieldCalculator()
        
        with pytest.raises(ValueError, match="Property value cannot be zero"):
            calculator.calculate_gross_yield(Decimal("24000"), Decimal("0"))
    
    def test_calculate_net_yield(self):
        """Test net yield calculation."""
        calculator = YieldCalculator()
        
        annual_income = Decimal("24000")
        property_value = Decimal("300000")
        annual_expenses = Decimal("4900")  # From sample_expenses fixture
        
        net_yield = calculator.calculate_net_yield(
            annual_income, property_value, annual_expenses
        )
        
        # Net income: £24000 - £4900 = £19100
        # Net yield: (£19100 / £300000) * 100 = 6.37%
        expected = Decimal("6.37")
        assert abs(net_yield - expected) < Decimal("0.01")
    
    def test_calculate_roi(self):
        """Test ROI calculation."""
        calculator = YieldCalculator()
        
        annual_income = Decimal("24000")
        annual_expenses = Decimal("4900")
        initial_investment = Decimal("75000")  # 25% deposit + costs
        
        roi = calculator.calculate_roi(
            annual_income, annual_expenses, initial_investment
        )
        
        # Net income: £24000 - £4900 = £19100
        # ROI: (£19100 / £75000) * 100 = 25.47%
        expected = Decimal("25.47")
        assert abs(roi - expected) < Decimal("0.01")
    
    def test_calculate_roi_zero_investment(self):
        """Test ROI calculation with zero investment."""
        calculator = YieldCalculator()
        
        with pytest.raises(ValueError, match="Initial investment cannot be zero"):
            calculator.calculate_roi(
                Decimal("24000"), Decimal("4900"), Decimal("0")
            )
    
    def test_calculate_void_impact(self):
        """Test void period impact calculation."""
        calculator = YieldCalculator()
        
        annual_income = Decimal("24000")
        void_days = 30  # 1 month void
        property_value = Decimal("300000")
        annual_expenses = Decimal("4900")
        
        result = calculator.calculate_void_impact(
            annual_income, void_days, property_value, annual_expenses
        )
        
        # Expected occupancy rate: (365 - 30) / 365 = 91.78%
        expected_occupancy = Decimal("91.78")
        assert abs(result["occupancy_rate"] - expected_occupancy) < Decimal("0.01")
        
        # Expected adjusted income: £24000 * 0.9178 = £22027
        expected_income = Decimal("22027")
        assert abs(result["adjusted_annual_income"] - expected_income) < Decimal("1")
        
        # Income loss should be £24000 - £22027 = £1973
        expected_loss = Decimal("1973")
        assert abs(result["income_loss"] - expected_loss) < Decimal("1")
    
    def test_void_impact_no_void(self):
        """Test void impact calculation with no void periods."""
        calculator = YieldCalculator()
        
        annual_income = Decimal("24000")
        void_days = 0
        property_value = Decimal("300000")
        annual_expenses = Decimal("4900")
        
        result = calculator.calculate_void_impact(
            annual_income, void_days, property_value, annual_expenses
        )
        
        # With no voids, occupancy should be 100%
        assert result["occupancy_rate"] == Decimal("100")
        assert result["adjusted_annual_income"] == annual_income
        assert result["income_loss"] == Decimal("0")
    
    def test_void_impact_full_year_void(self):
        """Test void impact calculation with full year void."""
        calculator = YieldCalculator()
        
        annual_income = Decimal("24000")
        void_days = 365
        property_value = Decimal("300000")
        annual_expenses = Decimal("4900")
        
        result = calculator.calculate_void_impact(
            annual_income, void_days, property_value, annual_expenses
        )
        
        # With full year void, occupancy should be 0%
        assert result["occupancy_rate"] == Decimal("0")
        assert result["adjusted_annual_income"] == Decimal("0")
        assert result["income_loss"] == annual_income