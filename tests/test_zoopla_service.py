"""Tests for Zoopla API service."""

import pytest
from decimal import Decimal
from unittest.mock import Mock, patch

from yeild_calculator.data.zoopla_service import ZooplaApiService
from yeild_calculator.core.config import Config


class TestZooplaApiService:
    """Test cases for ZooplaApiService."""
    
    def test_init_with_config(self):
        """Test service initialization with custom config."""
        config = Config()
        service = ZooplaApiService(config)
        assert service.config == config
        assert service.base_url == config.ZOOPLA_API_BASE_URL
        assert service.api_key == config.ZOOPLA_API_KEY
    
    def test_init_without_config(self):
        """Test service initialization with default config."""
        service = ZooplaApiService()
        assert service.config is not None
        assert service.base_url == "https://api.zoopla.co.uk/api/v1"
    
    def test_search_properties_for_sale_mock_data(self):
        """Test property search returns mock data when no API key."""
        service = ZooplaApiService()
        service.api_key = None
        
        result = service.search_properties_for_sale("SW1A 1AA")
        
        assert "properties" in result
        assert "total_results" in result
        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert "note" in result
        assert len(result["properties"]) > 0
    
    def test_get_rental_estimate_mock_data(self):
        """Test rental estimate returns mock data when no API key."""
        service = ZooplaApiService()
        service.api_key = None
        
        result = service.get_rental_estimate("SW1A 1AA", "houses", 2)
        
        assert "monthly_rent_low" in result
        assert "monthly_rent_high" in result
        assert "monthly_rent_average" in result
        assert "postcode" in result
        assert result["postcode"] == "SW1A 1AA"
        assert result["bedrooms"] == 2
        assert "note" in result
    
    def test_get_property_details_mock_data(self):
        """Test property details returns mock data when no API key."""
        service = ZooplaApiService()
        service.api_key = None
        
        result = service.get_property_details("12345678")
        
        assert "listing_id" in result
        assert result["listing_id"] == "12345678"
        assert "price" in result
        assert "address" in result
        assert "postcode" in result
        assert "note" in result
    
    def test_estimate_yield(self):
        """Test yield estimation calculation."""
        service = ZooplaApiService()
        service.api_key = None
        
        purchase_price = Decimal("350000")
        result = service.estimate_yield(purchase_price, "SW1A 1AA", "houses", 2)
        
        assert "purchase_price" in result
        assert result["purchase_price"] == purchase_price
        assert "rental_estimates" in result
        assert "yield_estimates" in result
        assert "annual_income_estimates" in result
        
        # Check yield calculations are reasonable
        yield_est = result["yield_estimates"]
        assert "gross_yield_low" in yield_est
        assert "gross_yield_high" in yield_est
        assert "gross_yield_average" in yield_est
        
        # Verify yield is calculated correctly (should be percentage)
        annual_income = result["annual_income_estimates"]["average"]
        expected_yield = round((annual_income / purchase_price * 100), 2)
        assert yield_est["gross_yield_average"] == expected_yield
    
    def test_process_property_listings(self):
        """Test property listings processing."""
        service = ZooplaApiService()
        
        mock_listings = [
            {
                "listing_id": "123",
                "price": 350000,
                "displayable_address": "123 Test St",
                "postcode": "SW1A 1AA",
                "property_type": "flat",
                "num_bedrooms": 2,
                "num_bathrooms": 1,
                "description": "Nice flat",
                "agent_name": "Test Agent",
                "first_published_date": "2024-01-01",
                "image_url": "http://example.com/image.jpg",
                "details_url": "http://example.com/details"
            }
        ]
        
        result = service._process_property_listings(mock_listings)
        
        assert len(result) == 1
        assert result[0]["listing_id"] == "123"
        assert result[0]["price"] == Decimal("350000")
        assert result[0]["address"] == "123 Test St"
        assert result[0]["bedrooms"] == 2
    
    @patch('yeild_calculator.data.zoopla_service.requests.get')
    def test_search_properties_api_success(self, mock_get):
        """Test successful API call for property search."""
        # Mock successful API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "listing": [
                {
                    "listing_id": "123",
                    "price": 350000,
                    "displayable_address": "123 Test St",
                    "postcode": "SW1A 1AA",
                    "property_type": "flat",
                    "num_bedrooms": 2
                }
            ],
            "result_count": 1,
            "area_stats": {"average_price": 350000}
        }
        mock_get.return_value = mock_response
        
        # Create service with API key
        config = Config()
        config.ZOOPLA_API_KEY = "test_key"
        service = ZooplaApiService(config)
        
        result = service.search_properties_for_sale("SW1A 1AA")
        
        assert "properties" in result
        assert len(result["properties"]) == 1
        assert result["total_results"] == 1
        assert "area_stats" in result
        
        # Verify API was called with correct parameters
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert call_args[1]["params"]["api_key"] == "test_key"
        assert call_args[1]["params"]["postcode"] == "SW1A 1AA"
    
    @patch('yeild_calculator.data.zoopla_service.requests.get')
    def test_get_rental_estimate_api_success(self, mock_get):
        """Test successful API call for rental estimate."""
        # Mock successful API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "rent_low": 1600,
            "rent_high": 2200,
            "rent_average": 1800,
            "confidence": "high"
        }
        mock_get.return_value = mock_response
        
        # Create service with API key
        config = Config()
        config.ZOOPLA_API_KEY = "test_key"
        service = ZooplaApiService(config)
        
        result = service.get_rental_estimate("SW1A 1AA", "houses", 2)
        
        assert result["monthly_rent_low"] == Decimal("1600")
        assert result["monthly_rent_high"] == Decimal("2200")
        assert result["monthly_rent_average"] == Decimal("1800")
        assert result["confidence"] == "high"
        
        # Verify API was called with correct parameters
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        assert call_args[1]["params"]["api_key"] == "test_key"
        assert call_args[1]["params"]["postcode"] == "SW1A 1AA"
        assert call_args[1]["params"]["bedrooms"] == 2
    
    @patch('yeild_calculator.data.zoopla_service.requests.get')
    def test_api_failure_fallback_to_mock(self, mock_get):
        """Test fallback to mock data when API fails."""
        # Mock API failure
        mock_get.side_effect = Exception("API Error")
        
        # Create service with API key
        config = Config()
        config.ZOOPLA_API_KEY = "test_key"
        service = ZooplaApiService(config)
        
        result = service.search_properties_for_sale("SW1A 1AA")
        
        # Should still return data (mock fallback)
        assert "properties" in result
        assert "note" in result
        assert result["postcode"] == "SW1A 1AA"
    
    def test_rental_estimate_bedroom_variations(self):
        """Test rental estimates vary by bedroom count."""
        service = ZooplaApiService()
        service.api_key = None
        
        estimate_1bed = service.get_rental_estimate("SW1A 1AA", "houses", 1)
        estimate_2bed = service.get_rental_estimate("SW1A 1AA", "houses", 2)
        estimate_3bed = service.get_rental_estimate("SW1A 1AA", "houses", 3)
        
        # Should increase with bedroom count
        assert estimate_1bed["monthly_rent_average"] < estimate_2bed["monthly_rent_average"]
        assert estimate_2bed["monthly_rent_average"] < estimate_3bed["monthly_rent_average"]