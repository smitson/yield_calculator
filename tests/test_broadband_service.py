"""Tests for Broadband Speed service."""

import pytest
from unittest.mock import patch, Mock

from yield_calculator.data.broadband_service import BroadbandService
from yield_calculator.core.config import Config


class TestBroadbandService:
    """Test cases for BroadbandService."""

    def test_init_with_config(self):
        config = Config()
        service = BroadbandService(config)
        assert service.config == config
        assert service.base_url == config.BROADBAND_API_BASE_URL

    def test_init_without_config(self):
        service = BroadbandService()
        assert service.base_url == "https://labs-api.thinkbroadband.com"

    def test_get_broadband_data_mock(self):
        service = BroadbandService()
        service.api_key = None
        result = service.get_broadband_data("SW1A 1AA")

        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert "max_download_speed" in result
        assert "technologies_available" in result
        assert "broadband_score" in result
        assert "speed_rating" in result
        assert "source" in result

    def test_get_speed_rating_ultrafast(self):
        service = BroadbandService()
        assert service._get_speed_rating(500) == "ultrafast"

    def test_get_speed_rating_superfast_plus(self):
        service = BroadbandService()
        assert service._get_speed_rating(150) == "superfast_plus"

    def test_get_speed_rating_superfast(self):
        service = BroadbandService()
        assert service._get_speed_rating(50) == "superfast"

    def test_get_speed_rating_standard(self):
        service = BroadbandService()
        assert service._get_speed_rating(15) == "standard"

    def test_get_speed_rating_basic(self):
        service = BroadbandService()
        assert service._get_speed_rating(5) == "basic"

    def test_process_broadband_data(self):
        service = BroadbandService()
        data = {
            "maxPredictedDown": 80,
            "maxPredictedUp": 20,
            "adslAvailability": True,
            "fttcAvailability": True,
            "fttpAvailability": False,
            "cableAvailability": False,
        }
        result = service._process_broadband_data("SW1A 1AA", data)

        assert result["max_download_speed"] == 80
        assert result["max_upload_speed"] == 20
        assert "ADSL" in result["technologies_available"]
        assert "FTTC (Superfast)" in result["technologies_available"]
        assert result["superfast_available"] is True
        assert result["ultrafast_available"] is False
        assert result["broadband_score"] == 6.0

    @patch("yield_calculator.data.broadband_service.requests.get")
    def test_api_failure_returns_mock(self, mock_get):
        mock_get.side_effect = Exception("Connection error")
        service = BroadbandService()
        service.api_key = "test_key"

        result = service.get_broadband_data("SW1A 1AA")
        assert "postcode" in result
        assert "note" in result
