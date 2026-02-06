"""Tests for EPC service."""

import pytest
from unittest.mock import patch, Mock

from yeild_calculator.data.epc_service import EPCService
from yeild_calculator.core.config import Config


class TestEPCService:
    """Test cases for EPCService."""

    def test_init_with_config(self):
        config = Config()
        service = EPCService(config)
        assert service.config == config
        assert service.base_url == config.EPC_API_BASE_URL

    def test_init_without_config(self):
        service = EPCService()
        assert service.config is not None
        assert service.base_url == "https://epc.opendatacommunities.org/api/v1"

    def test_get_epc_by_postcode_mock_data(self):
        service = EPCService()
        service.api_key = None
        result = service.get_epc_by_postcode("SW1A 1AA")

        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert "total_certificates" in result
        assert "rating_distribution" in result
        assert "average_efficiency" in result
        assert "epc_score" in result
        assert "most_common_rating" in result
        assert "source" in result

    def test_get_epc_by_address_mock_data(self):
        service = EPCService()
        service.api_key = None
        result = service.get_epc_by_address("123 Test St", "SW1A 1AA")

        assert "postcode" in result
        assert "current_energy_rating" in result
        assert "current_energy_efficiency" in result
        assert "potential_energy_rating" in result
        assert "property_type" in result

    def test_analyze_epc_data_with_rows(self):
        service = EPCService()
        rows = [
            {"current-energy-rating": "C", "current-energy-efficiency": "65"},
            {"current-energy-rating": "B", "current-energy-efficiency": "80"},
            {"current-energy-rating": "C", "current-energy-efficiency": "70"},
        ]
        result = service._analyze_epc_data("SW1A 1AA", rows)

        assert result["total_certificates"] == 3
        assert result["most_common_rating"] == "C"
        assert result["average_efficiency"] > 0
        assert 0 <= result["epc_score"] <= 10

    def test_analyze_epc_data_empty(self):
        service = EPCService()
        result = service._analyze_epc_data("SW1A 1AA", [])

        assert "note" in result  # Falls back to mock

    def test_process_epc_record(self):
        service = EPCService()
        row = {
            "address": "10 Test Road",
            "postcode": "SW1A 1AA",
            "current-energy-rating": "D",
            "current-energy-efficiency": "55",
            "potential-energy-rating": "B",
            "potential-energy-efficiency": "80",
            "property-type": "House",
            "built-form": "Detached",
            "total-floor-area": "120",
            "mainheat-description": "Gas boiler",
            "walls-description": "Cavity wall",
            "roof-description": "Pitched roof",
            "windows-description": "Double glazed",
            "lodgement-date": "2023-01-15",
            "transaction-type": "marketed sale",
        }
        result = service._process_epc_record(row)

        assert result["current_energy_rating"] == "D"
        assert result["current_energy_efficiency"] == 55
        assert result["potential_energy_rating"] == "B"
        assert result["property_type"] == "House"

    @patch("yeild_calculator.data.epc_service.requests.get")
    def test_api_failure_returns_mock(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        service = EPCService()
        service.api_key = "test_key"

        result = service.get_epc_by_postcode("SW1A 1AA")
        assert "postcode" in result
        assert "note" in result
