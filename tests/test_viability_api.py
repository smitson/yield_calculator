"""Tests for Viability API endpoints."""

import pytest
import json
from decimal import Decimal

from yeild_calculator.app import create_app
from yeild_calculator.core.config import Config
from yeild_calculator.models.viability import (
    ViabilityRequest,
    ViabilityScores,
    MarketComparison,
)


class _ViabilityTestConfig(Config):
    TESTING: bool = True
    DEBUG: bool = False


@pytest.fixture
def client():
    config = _ViabilityTestConfig()
    app = create_app(config)
    return app.test_client()


class TestViabilityAssessEndpoint:
    """Test the main /api/viability/assess endpoint."""

    def test_assess_viability_success(self, client):
        payload = {
            "postcode": "SW1A 1AA",
            "purchase_price": 350000,
            "property_type": "house",
            "bedrooms": 3,
        }
        response = client.post(
            "/api/viability/assess",
            data=json.dumps(payload),
            content_type="application/json",
        )

        assert response.status_code == 200
        data = response.get_json()

        assert "viability_score" in data
        assert 0 <= data["viability_score"] <= 100
        assert "verdict" in data
        assert data["verdict"] in [
            "strong_buy", "buy", "hold", "caution", "avoid"
        ]
        assert "summary" in data
        assert "scores" in data
        assert "market_comparison" in data
        assert "risks" in data
        assert "opportunities" in data

        # Raw data from each source should be present
        assert "crime_data" in data
        assert "flood_data" in data
        assert "epc_data" in data
        assert "planning_data" in data
        assert "broadband_data" in data
        assert "land_registry_data" in data
        assert "rightmove_data" in data
        assert "zoopla_data" in data

    def test_assess_viability_invalid_postcode(self, client):
        payload = {
            "postcode": "INVALID",
            "purchase_price": 350000,
        }
        response = client.post(
            "/api/viability/assess",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_assess_viability_missing_price(self, client):
        payload = {
            "postcode": "SW1A 1AA",
        }
        response = client.post(
            "/api/viability/assess",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 400

    def test_assess_viability_with_rent_estimate(self, client):
        payload = {
            "postcode": "SW1A 1AA",
            "purchase_price": 250000,
            "bedrooms": 2,
            "monthly_rent_estimate": 1500,
        }
        response = client.post(
            "/api/viability/assess",
            data=json.dumps(payload),
            content_type="application/json",
        )
        assert response.status_code == 200


class TestViabilityIndividualEndpoints:
    """Test individual data endpoints under /api/viability/."""

    def test_flood_risk_endpoint(self, client):
        response = client.get("/api/viability/flood-risk/SW1A1AA")
        assert response.status_code == 200
        data = response.get_json()
        assert "flood_risk_level" in data

    def test_epc_endpoint(self, client):
        response = client.get("/api/viability/epc/SW1A1AA")
        assert response.status_code == 200
        data = response.get_json()
        assert "epc_score" in data or "postcode" in data

    def test_planning_endpoint(self, client):
        response = client.get("/api/viability/planning/SW1A1AA")
        assert response.status_code == 200
        data = response.get_json()
        assert "development_activity_score" in data or "postcode" in data

    def test_land_registry_endpoint(self, client):
        response = client.get("/api/viability/land-registry/SW1A1AA")
        assert response.status_code == 200
        data = response.get_json()
        assert "market_analysis" in data or "postcode" in data

    def test_broadband_endpoint(self, client):
        response = client.get("/api/viability/broadband/SW1A1AA")
        assert response.status_code == 200
        data = response.get_json()
        assert "broadband_score" in data

    def test_rightmove_search_endpoint(self, client):
        response = client.get(
            "/api/viability/rightmove/search?postcode=SW1A1AA"
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "properties" in data

    def test_rightmove_search_no_postcode(self, client):
        response = client.get("/api/viability/rightmove/search")
        assert response.status_code == 400

    def test_rightmove_details_endpoint(self, client):
        response = client.get("/api/viability/rightmove/details/RM-001")
        assert response.status_code == 200
        data = response.get_json()
        assert "property_id" in data

    def test_market_comparison_endpoint(self, client):
        response = client.get(
            "/api/viability/market-comparison/SW1A1AA?bedrooms=2"
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "rightmove" in data
        assert "zoopla_rental_estimate" in data
        assert "land_registry_prices" in data


class TestViabilityModels:
    """Test viability model validation."""

    def test_viability_request_valid(self):
        req = ViabilityRequest(
            postcode="SW1A 1AA",
            purchase_price=Decimal("350000"),
            property_type="house",
            bedrooms=3,
        )
        assert req.postcode == "SW1A 1AA"
        assert req.purchase_price == Decimal("350000")

    def test_viability_request_invalid_postcode(self):
        with pytest.raises(ValueError):
            ViabilityRequest(
                postcode="INVALID",
                purchase_price=Decimal("350000"),
            )

    def test_viability_request_zero_price(self):
        with pytest.raises(ValueError):
            ViabilityRequest(
                postcode="SW1A 1AA",
                purchase_price=Decimal("0"),
            )

    def test_viability_scores_bounds(self):
        scores = ViabilityScores(
            crime_score=7.5,
            flood_risk_score=9.0,
            epc_score=6.5,
            broadband_score=8.0,
            planning_activity_score=5.0,
            price_growth_score=6.0,
            yield_score=7.0,
        )
        assert scores.crime_score == 7.5
        assert scores.flood_risk_score == 9.0

    def test_market_comparison_model(self):
        mc = MarketComparison(
            average_sale_price=350000,
            average_monthly_rent=1800,
            rightmove_yield_estimate=6.2,
            zoopla_yield_estimate=5.8,
            land_registry_avg_price=340000,
            price_vs_market="at_market",
        )
        assert mc.average_sale_price == 350000
        assert mc.price_vs_market == "at_market"
