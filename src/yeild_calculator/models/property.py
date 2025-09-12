"""Property data models."""

from decimal import Decimal
from typing import List, Optional
from datetime import datetime

from pydantic import BaseModel, Field, field_validator, ConfigDict


class Property(BaseModel):
    """Property information model."""
    
    address: str = Field(..., description="Full property address")
    postcode: str = Field(..., description="Property postcode")
    property_type: str = Field(..., description="Type of property (flat, house, etc.)")
    bedrooms: int = Field(..., ge=0, description="Number of bedrooms")
    purchase_price: Decimal = Field(..., gt=0, description="Property purchase price in GBP")
    current_value: Optional[Decimal] = Field(None, description="Current property value in GBP")
    
    @field_validator('postcode')
    @classmethod
    def validate_postcode(cls, v):
        """Validate UK postcode format."""
        import re
        # Basic UK postcode validation
        pattern = r'^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$'
        if not re.match(pattern, v.upper()):
            raise ValueError('Invalid UK postcode format')
        return v.upper()


class RentalIncome(BaseModel):
    """Rental income model."""
    
    monthly_rent: Decimal = Field(..., gt=0, description="Monthly rental income in GBP")
    deposit: Decimal = Field(default=Decimal('0'), ge=0, description="Security deposit in GBP")
    lease_start: datetime = Field(..., description="Lease start date")
    lease_end: datetime = Field(..., description="Lease end date")
    
    @property
    def annual_income(self) -> Decimal:
        """Calculate annual rental income."""
        return self.monthly_rent * 12
    
    @field_validator('lease_end')
    @classmethod
    def validate_lease_dates(cls, v, info):
        """Ensure lease end is after lease start."""
        if hasattr(info, 'data') and 'lease_start' in info.data and v <= info.data['lease_start']:
            raise ValueError('Lease end date must be after start date')
        return v


class PropertyExpenses(BaseModel):
    """Property expenses model."""
    
    # Regular expenses
    insurance: Decimal = Field(default=Decimal('0'), ge=0, description="Annual insurance cost")
    management_fees: Decimal = Field(default=Decimal('0'), ge=0, description="Annual management fees")
    maintenance: Decimal = Field(default=Decimal('0'), ge=0, description="Annual maintenance costs")
    council_tax: Decimal = Field(default=Decimal('0'), ge=0, description="Annual council tax")
    ground_rent: Decimal = Field(default=Decimal('0'), ge=0, description="Annual ground rent")
    service_charge: Decimal = Field(default=Decimal('0'), ge=0, description="Annual service charge")
    
    # One-off expenses
    legal_fees: Decimal = Field(default=Decimal('0'), ge=0, description="Legal fees for purchase")
    survey_costs: Decimal = Field(default=Decimal('0'), ge=0, description="Survey and valuation costs")
    stamp_duty: Decimal = Field(default=Decimal('0'), ge=0, description="Stamp duty paid")
    refurbishment: Decimal = Field(default=Decimal('0'), ge=0, description="Initial refurbishment costs")
    
    @property
    def annual_recurring_expenses(self) -> Decimal:
        """Calculate total annual recurring expenses."""
        return (
            self.insurance + self.management_fees + self.maintenance +
            self.council_tax + self.ground_rent + self.service_charge
        )
    
    @property
    def total_upfront_costs(self) -> Decimal:
        """Calculate total upfront costs."""
        return self.legal_fees + self.survey_costs + self.stamp_duty + self.refurbishment


class VoidPeriod(BaseModel):
    """Void period tracking model."""
    
    start_date: datetime = Field(..., description="Void period start date")
    end_date: Optional[datetime] = Field(None, description="Void period end date")
    reason: str = Field(..., description="Reason for void period")
    lost_rent: Decimal = Field(default=Decimal('0'), ge=0, description="Lost rental income")
    
    @property
    def duration_days(self) -> int:
        """Calculate void period duration in days."""
        end = self.end_date or datetime.now()
        return (end - self.start_date).days
    
    @field_validator('end_date')
    @classmethod
    def validate_void_dates(cls, v, info):
        """Ensure void end is after void start."""
        if v and hasattr(info, 'data') and 'start_date' in info.data and v <= info.data['start_date']:
            raise ValueError('Void end date must be after start date')
        return v


class PropertyAnalysis(BaseModel):
    """Complete property analysis result."""
    
    property: Property
    rental_income: RentalIncome
    expenses: PropertyExpenses
    void_periods: List[VoidPeriod] = Field(default_factory=list)
    
    # Calculated yields
    gross_yield: Optional[Decimal] = None
    net_yield: Optional[Decimal] = None
    roi: Optional[Decimal] = None
    
    # External data
    crime_score: Optional[float] = Field(None, ge=0, le=10, description="Crime score (0-10, lower is better)")
    desirability_score: Optional[float] = Field(None, ge=0, le=10, description="Desirability score (0-10, higher is better)")
    
    model_config = ConfigDict(
        json_encoders={
            Decimal: str
        }
    )