"""Core yield calculation functionality."""

from decimal import Decimal
from typing import Dict, Optional

from ..models.property import Property, RentalIncome, PropertyExpenses


class YieldCalculator:
    """Calculate property investment yields and returns."""
    
    @staticmethod
    def calculate_gross_yield(
        annual_rental_income: Decimal,
        property_value: Decimal
    ) -> Decimal:
        """Calculate gross rental yield.
        
        Args:
            annual_rental_income: Annual rental income in GBP
            property_value: Property purchase/current value in GBP
            
        Returns:
            Gross yield as a percentage
        """
        if property_value == 0:
            raise ValueError("Property value cannot be zero")
        
        return (annual_rental_income / property_value) * 100
    
    @staticmethod
    def calculate_net_yield(
        annual_rental_income: Decimal,
        property_value: Decimal,
        annual_expenses: Decimal
    ) -> Decimal:
        """Calculate net rental yield after expenses.
        
        Args:
            annual_rental_income: Annual rental income in GBP
            property_value: Property purchase/current value in GBP
            annual_expenses: Annual property expenses in GBP
            
        Returns:
            Net yield as a percentage
        """
        if property_value == 0:
            raise ValueError("Property value cannot be zero")
        
        net_income = annual_rental_income - annual_expenses
        return (net_income / property_value) * 100
    
    @staticmethod
    def calculate_roi(
        annual_rental_income: Decimal,
        annual_expenses: Decimal,
        initial_investment: Decimal
    ) -> Decimal:
        """Calculate return on investment.
        
        Args:
            annual_rental_income: Annual rental income in GBP
            annual_expenses: Annual property expenses in GBP
            initial_investment: Initial cash investment in GBP
            
        Returns:
            ROI as a percentage
        """
        if initial_investment == 0:
            raise ValueError("Initial investment cannot be zero")
        
        net_income = annual_rental_income - annual_expenses
        return (net_income / initial_investment) * 100
    
    def calculate_void_impact(
        self,
        annual_rental_income: Decimal,
        void_period_days: int,
        property_value: Decimal,
        annual_expenses: Decimal
    ) -> Dict[str, Decimal]:
        """Calculate the impact of void periods on yields.
        
        Args:
            annual_rental_income: Annual rental income when occupied
            void_period_days: Number of days property is void per year
            property_value: Property value
            annual_expenses: Annual expenses (continue during voids)
            
        Returns:
            Dictionary with adjusted yields accounting for voids
        """
        days_in_year = 365
        occupancy_rate = (days_in_year - void_period_days) / days_in_year
        
        # Adjust rental income for void periods
        adjusted_rental_income = annual_rental_income * Decimal(str(occupancy_rate))
        
        # Calculate yields with void impact
        gross_yield_adjusted = self.calculate_gross_yield(
            adjusted_rental_income, property_value
        )
        net_yield_adjusted = self.calculate_net_yield(
            adjusted_rental_income, property_value, annual_expenses
        )
        
        return {
            "occupancy_rate": Decimal(str(occupancy_rate)) * 100,
            "adjusted_annual_income": adjusted_rental_income,
            "gross_yield_with_voids": gross_yield_adjusted,
            "net_yield_with_voids": net_yield_adjusted,
            "income_loss": annual_rental_income - adjusted_rental_income
        }