"""Tests for Rightmove property service."""

import pytest
from unittest.mock import patch, Mock

from yield_calculator.data.rightmove_service import RightmoveService
from yield_calculator.core.config import Config


class TestRightmoveService:
    """Test cases for RightmoveService."""

    def test_init_with_config(self):
        config = Config()
        service = RightmoveService(config)
        assert service.config == config
        assert service.base_url == config.RIGHTMOVE_API_BASE_URL

    def test_init_without_config(self):
        service = RightmoveService()
        assert service.base_url == "https://api.rightmove.co.uk/api"

    def test_search_properties_sale_mock(self):
        service = RightmoveService()
        service.api_key = None
        result = service.search_properties("SW1A 1AA", listing_type="sale")

        assert "properties" in result
        assert "total_results" in result
        assert result["postcode"] == "SW1A 1AA"
        assert result["listing_type"] == "sale"
        assert len(result["properties"]) > 0
        assert "note" in result

    def test_search_properties_rent_mock(self):
        service = RightmoveService()
        service.api_key = None
        result = service.search_properties("SW1A 1AA", listing_type="rent")

        assert result["listing_type"] == "rent"
        assert len(result["properties"]) > 0
        # Rental prices should be much lower than sale prices
        for prop in result["properties"]:
            assert prop["price"] < 10000  # Monthly rent

    def test_get_property_details_mock(self):
        service = RightmoveService()
        service.api_key = None
        result = service.get_property_details("RM-001")

        assert result["property_id"] == "RM-001"
        assert "price" in result
        assert "address" in result
        assert "bedrooms" in result
        assert "features" in result
        assert "agent" in result

    def test_get_market_comparison_mock(self):
        service = RightmoveService()
        service.api_key = None
        result = service.get_market_comparison("SW1A 1AA", bedrooms=2)

        assert "postcode" in result
        assert "average_sale_price" in result
        assert "average_monthly_rent" in result
        assert "indicative_gross_yield" in result
        assert result["indicative_gross_yield"] > 0

    def test_market_comparison_yield_calculation(self):
        """Verify yield is calculated correctly from sale/rent data."""
        service = RightmoveService()
        service.api_key = None
        result = service.get_market_comparison("SW1A 1AA")

        if result["average_sale_price"] > 0 and result["average_monthly_rent"] > 0:
            expected_yield = round(
                (result["average_monthly_rent"] * 12 / result["average_sale_price"]) * 100,
                2,
            )
            assert result["indicative_gross_yield"] == expected_yield

    @patch("yield_calculator.data.rightmove_service.requests.get")
    def test_search_api_success(self, mock_get):
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "properties": [
                {
                    "id": 123,
                    "price": {"amount": 350000},
                    "displayAddress": "10 Test St",
                    "postcode": "SW1A 1AA",
                    "propertySubType": "Terraced",
                    "bedrooms": 3,
                    "bathrooms": 1,
                    "summary": "Nice house",
                    "customer": {"branchDisplayName": "Agent Co"},
                    "firstVisibleDate": "2024-01-01",
                    "propertyImages": {"mainImageSrc": "http://img.jpg"},
                    "propertyUrl": "http://rm.co.uk/123",
                }
            ],
            "totalResults": 1,
        }
        mock_get.return_value = mock_response

        config = Config()
        config.RIGHTMOVE_API_KEY = "test_key"
        service = RightmoveService(config)

        result = service.search_properties("SW1A 1AA")

        assert len(result["properties"]) == 1
        assert result["properties"][0]["price"] == 350000
        assert result["total_results"] == 1

    @patch("yield_calculator.data.rightmove_service.requests.get")
    def test_api_failure_returns_mock(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        config = Config()
        config.RIGHTMOVE_API_KEY = "test_key"
        service = RightmoveService(config)

        result = service.search_properties("SW1A 1AA")
        assert "properties" in result
        assert "note" in result
