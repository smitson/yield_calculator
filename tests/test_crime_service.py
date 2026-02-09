"""Tests for crime data service."""

from unittest.mock import patch, MagicMock

from yield_calculator.data.crime_service import CrimeDataService


class TestGetPostcodeCoordinates:
    """Test cases for postcode coordinate lookup via postcodes.io."""

    def setup_method(self) -> None:
        self.service = CrimeDataService()

    @patch("yield_calculator.data.crime_service.requests.get")
    def test_valid_postcode_returns_coordinates(self, mock_get: MagicMock) -> None:
        """A valid postcode returns the lat/lon from postcodes.io."""
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {
                "status": 200,
                "result": {
                    "latitude": 51.4994,
                    "longitude": -0.1244,
                },
            },
        )

        lat, lon = self.service._get_postcode_coordinates("SW1A 1AA")

        assert lat == 51.4994
        assert lon == -0.1244
        mock_get.assert_called_once_with(
            "https://api.postcodes.io/postcodes/SW1A1AA", timeout=10
        )

    @patch("yield_calculator.data.crime_service.requests.get")
    def test_postcode_is_cleaned_before_lookup(self, mock_get: MagicMock) -> None:
        """Spaces are stripped and input is uppercased."""
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {
                "status": 200,
                "result": {"latitude": 53.48, "longitude": -2.24},
            },
        )

        self.service._get_postcode_coordinates("  m1 1aa ")

        mock_get.assert_called_once_with(
            "https://api.postcodes.io/postcodes/M11AA", timeout=10
        )

    @patch("yield_calculator.data.crime_service.requests.get")
    def test_invalid_postcode_raises_value_error(self, mock_get: MagicMock) -> None:
        """A postcode not found by the API raises ValueError."""
        mock_get.return_value = MagicMock(
            status_code=404,
            json=lambda: {"status": 404, "error": "Postcode not found"},
        )

        try:
            self.service._get_postcode_coordinates("INVALID")
            assert False, "Expected ValueError"
        except ValueError as exc:
            assert "INVALID" in str(exc)

    @patch("yield_calculator.data.crime_service.requests.get")
    def test_api_timeout_raises(self, mock_get: MagicMock) -> None:
        """A network timeout propagates as an exception."""
        import requests as req

        mock_get.side_effect = req.Timeout("Connection timed out")

        try:
            self.service._get_postcode_coordinates("SW1A 1AA")
            assert False, "Expected Timeout exception"
        except req.Timeout:
            pass

    @patch("yield_calculator.data.crime_service.requests.get")
    def test_empty_result_raises_value_error(self, mock_get: MagicMock) -> None:
        """An API response with status 200 but no result raises ValueError."""
        mock_get.return_value = MagicMock(
            status_code=200,
            json=lambda: {"status": 200, "result": None},
        )

        try:
            self.service._get_postcode_coordinates("SW1A 1AA")
            assert False, "Expected ValueError"
        except ValueError:
            pass


class TestGetCrimeDataFallback:
    """Test that get_crime_data falls back to mock data on failure."""

    def setup_method(self) -> None:
        self.service = CrimeDataService()

    @patch("yield_calculator.data.crime_service.requests.get")
    def test_falls_back_to_mock_on_postcode_error(
        self, mock_get: MagicMock
    ) -> None:
        """When postcodes.io fails, get_crime_data returns mock data."""
        mock_get.return_value = MagicMock(
            status_code=404,
            json=lambda: {"status": 404, "error": "Postcode not found"},
        )

        result = self.service.get_crime_data("BADCODE")

        assert result["postcode"] == "BADCODE"
        assert "crime_count" in result
        assert result.get("note") == "Mock data - API unavailable"
