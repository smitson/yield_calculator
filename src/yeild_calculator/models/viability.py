"""Viability assessment models for property speculation analysis."""

from decimal import Decimal
from typing import Dict, List, Optional
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict, field_validator


class ViabilityScores(BaseModel):
    """Individual data source scores contributing to overall viability."""

    crime_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Crime score (0=safest, 10=worst)"
    )
    flood_risk_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Flood risk score (0=no risk, 10=severe)"
    )
    epc_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Energy efficiency score (0=worst, 10=best)"
    )
    broadband_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Broadband quality score (0=worst, 10=best)"
    )
    planning_activity_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Planning activity score (1=minimal, 10=very active)"
    )
    price_growth_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Price growth score (0=falling, 10=strong growth)"
    )
    yield_score: Optional[float] = Field(
        None, ge=0, le=10,
        description="Gross yield attractiveness (0=poor, 10=excellent)"
    )


class ViabilityRisk(BaseModel):
    """A specific risk factor identified during viability assessment."""

    category: str = Field(..., description="Risk category")
    severity: str = Field(
        ..., description="low, medium, or high"
    )
    description: str = Field(..., description="Risk description")
    data_source: str = Field(..., description="API source that identified this")


class ViabilityOpportunity(BaseModel):
    """A positive factor identified during viability assessment."""

    category: str = Field(..., description="Opportunity category")
    impact: str = Field(
        ..., description="low, medium, or high"
    )
    description: str = Field(..., description="Opportunity description")
    data_source: str = Field(..., description="API source that identified this")


class MarketComparison(BaseModel):
    """Market comparison data from Rightmove and Zoopla."""

    average_sale_price: Optional[float] = None
    average_monthly_rent: Optional[float] = None
    rightmove_yield_estimate: Optional[float] = None
    zoopla_yield_estimate: Optional[float] = None
    land_registry_avg_price: Optional[float] = None
    price_vs_market: Optional[str] = Field(
        None, description="above_market, at_market, or below_market"
    )


class ViabilityRequest(BaseModel):
    """Request model for a viability assessment."""

    postcode: str = Field(..., description="UK postcode of the property")
    purchase_price: Decimal = Field(..., gt=0, description="Proposed purchase price")
    property_type: str = Field(
        default="house", description="Property type (house, flat, etc.)"
    )
    bedrooms: int = Field(default=2, ge=0, description="Number of bedrooms")
    monthly_rent_estimate: Optional[Decimal] = Field(
        None, gt=0, description="Expected monthly rent (if known)"
    )
    refurbishment_cost: Decimal = Field(
        default=Decimal("0"), ge=0,
        description="Estimated refurbishment cost"
    )

    @field_validator("postcode")
    @classmethod
    def validate_postcode(cls, v: str) -> str:
        import re
        pattern = r"^[A-Z]{1,2}[0-9][A-Z0-9]? ?[0-9][A-Z]{2}$"
        if not re.match(pattern, v.upper()):
            raise ValueError("Invalid UK postcode format")
        return v.upper()


class ViabilityReport(BaseModel):
    """Complete viability assessment report for a property."""

    postcode: str
    purchase_price: Decimal
    property_type: str
    bedrooms: int

    # Overall verdict
    viability_score: float = Field(
        ge=0, le=100,
        description="Overall viability score 0-100"
    )
    verdict: str = Field(
        description="strong_buy, buy, hold, caution, or avoid"
    )
    summary: str = Field(description="Human-readable summary of the assessment")

    # Detailed scores
    scores: ViabilityScores

    # Market data
    market_comparison: MarketComparison

    # Risks and opportunities
    risks: List[ViabilityRisk] = Field(default_factory=list)
    opportunities: List[ViabilityOpportunity] = Field(default_factory=list)

    # Raw data from each source (optional detail)
    crime_data: Optional[Dict] = None
    flood_data: Optional[Dict] = None
    epc_data: Optional[Dict] = None
    planning_data: Optional[Dict] = None
    broadband_data: Optional[Dict] = None
    land_registry_data: Optional[Dict] = None
    rightmove_data: Optional[Dict] = None
    zoopla_data: Optional[Dict] = None

    assessed_at: str = Field(
        default_factory=lambda: datetime.now().isoformat()
    )

    model_config = ConfigDict(json_encoders={Decimal: str})
