"""Tests for Land Registry Price Paid service."""

import pytest
from unittest.mock import patch, Mock

from yeild_calculator.data.land_registry_service import LandRegistryService
from yeild_calculator.core.config import Config


class TestLandRegistryService:
    """Test cases for LandRegistryService."""

    def test_init_with_config(self):
        config = Config()
        service = LandRegistryService(config)
        assert service.config == config
        assert service.base_url == config.PROPERTY_API_BASE_URL

    def test_init_without_config(self):
        service = LandRegistryService()
        assert service.base_url == "https://landregistry.data.gov.uk"

    def test_get_price_paid_data_mock(self):
        service = LandRegistryService()
        result = service.get_price_paid_data("SW1A 1AA")

        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert "total_transactions" in result
        assert "transactions" in result
        assert "market_analysis" in result
        assert "source" in result

    def test_get_average_prices_mock(self):
        service = LandRegistryService()
        result = service.get_average_prices("SW1A 1AA")

        assert "postcode" in result
        assert "average_price" in result
        assert "min_price" in result
        assert "max_price" in result
        assert "sample_size" in result

    def test_analyze_transactions_empty(self):
        service = LandRegistryService()
        result = service._analyze_transactions([])

        assert result["price_trend"] == "insufficient_data"
        assert result["volume"] == 0

    def test_analyze_transactions_with_data(self):
        service = LandRegistryService()
        transactions = [
            {"price": 400000, "property_type": "Semi-detached"},
            {"price": 350000, "property_type": "Flat/Maisonette"},
            {"price": 300000, "property_type": "Semi-detached"},
            {"price": 250000, "property_type": "Terraced"},
        ]
        result = service._analyze_transactions(transactions)

        assert result["average_price"] > 0
        assert result["volume"] == 4
        assert "price_trend" in result
        assert "type_distribution" in result
        assert result["type_distribution"]["Semi-detached"] == 2

    def test_map_property_type(self):
        service = LandRegistryService()
        assert service._map_property_type("detached-house") == "Detached"
        assert service._map_property_type("semi-detached-house") == "Semi-detached"
        assert service._map_property_type("terraced-house") == "Terraced"
        assert service._map_property_type("flat-maisonette") == "Flat/Maisonette"
        assert service._map_property_type("unknown") == "Other"

    def test_map_tenure(self):
        service = LandRegistryService()
        assert service._map_tenure("freehold") == "Freehold"
        assert service._map_tenure("leasehold") == "Leasehold"
        assert service._map_tenure("something-else") == "Unknown"

    @patch("yeild_calculator.data.land_registry_service.requests.get")
    def test_api_failure_returns_mock(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        service = LandRegistryService()

        result = service.get_price_paid_data("SW1A 1AA")
        assert "postcode" in result
        assert "note" in result
