"""Tests for Flood Risk service."""

import pytest
from unittest.mock import patch, Mock

from yield_calculator.data.flood_service import FloodRiskService
from yield_calculator.core.config import Config


class TestFloodRiskService:
    """Test cases for FloodRiskService."""

    def test_init_with_config(self):
        config = Config()
        service = FloodRiskService(config)
        assert service.config == config
        assert service.base_url == config.FLOOD_API_BASE_URL

    def test_init_without_config(self):
        service = FloodRiskService()
        assert service.base_url == "https://environment.data.gov.uk/flood-monitoring"

    def test_get_flood_risk_mock_data(self):
        """Test flood risk returns mock data when API is unavailable."""
        service = FloodRiskService()
        result = service.get_flood_risk("SW1A 1AA")

        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert "flood_risk_level" in result
        assert "flood_risk_score" in result
        assert "flood_risk_description" in result
        assert "source" in result

    def test_assess_flood_risk_no_data(self):
        service = FloodRiskService()
        result = service._assess_flood_risk([], [])

        assert result["level"] == "very_low"
        assert result["score"] == 1.0

    def test_assess_flood_risk_severe_warning(self):
        service = FloodRiskService()
        warnings = [{"severity": "1"}]
        result = service._assess_flood_risk(warnings, [])

        assert result["level"] == "high"
        assert result["score"] == 9.0

    def test_assess_flood_risk_multiple_warnings(self):
        service = FloodRiskService()
        warnings = [
            {"severity": "3"},
            {"severity": "3"},
            {"severity": "3"},
        ]
        result = service._assess_flood_risk(warnings, [])

        assert result["level"] == "medium"
        assert result["score"] == 6.0

    def test_assess_flood_risk_single_warning(self):
        service = FloodRiskService()
        warnings = [{"severity": "3"}]
        stations = []
        result = service._assess_flood_risk(warnings, stations)

        assert result["level"] == "low_medium"
        assert result["score"] == 4.0

    def test_assess_flood_risk_stations_only(self):
        service = FloodRiskService()
        stations = [{"label": "Station 1"}]
        result = service._assess_flood_risk([], stations)

        assert result["level"] == "low"
        assert result["score"] == 2.0

    @patch("yield_calculator.data.flood_service.requests.get")
    def test_api_failure_returns_mock(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        service = FloodRiskService()

        result = service.get_flood_risk("SW1A 1AA")
        assert "postcode" in result
        assert "note" in result
