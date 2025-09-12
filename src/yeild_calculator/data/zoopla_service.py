"""Zoopla API service for property data and rental estimates."""

import requests
from typing import Dict, List, Optional, Any
from decimal import Decimal
from datetime import datetime

from ..core.config import Config


class ZooplaApiService:
    """Service for retrieving property data and rental estimates from Zoopla API."""
    
    def __init__(self, config: Optional[Config] = None):
        """Initialize Zoopla API service.
        
        Args:
            config: Optional configuration object
        """
        self.config = config or Config()
        self.base_url = self.config.ZOOPLA_API_BASE_URL
        self.api_key = self.config.ZOOPLA_API_KEY
        
    def search_properties_for_sale(
        self,
        postcode: str,
        radius: float = 0.5,
        property_type: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        bedrooms_min: Optional[int] = None,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """Search for properties for sale in a given area.
        
        Args:
            postcode: UK postcode to search around
            radius: Search radius in miles (default 0.5)
            property_type: Type of property (house, flat, etc.)
            min_price: Minimum price filter
            max_price: Maximum price filter
            bedrooms_min: Minimum number of bedrooms
            page_size: Number of results per page
            
        Returns:
            Dictionary containing property listings and metadata
        """
        if not self.api_key:
            return self._get_mock_properties_for_sale(postcode)
            
        try:
            url = f"{self.base_url}/property_listings.json"
            
            params = {
                "api_key": self.api_key,
                "postcode": postcode,
                "radius": radius,
                "listing_status": "sale",
                "page_size": page_size
            }
            
            # Add optional filters
            if property_type:
                params["property_type"] = property_type
            if min_price:
                params["minimum_price"] = min_price
            if max_price:
                params["maximum_price"] = max_price
            if bedrooms_min:
                params["minimum_beds"] = bedrooms_min
                
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "properties": self._process_property_listings(data.get("listing", [])),
                "total_results": data.get("result_count", 0),
                "area_stats": data.get("area_stats", {}),
                "postcode": postcode,
                "search_radius": radius,
                "last_updated": datetime.now().isoformat()
            }
            
        except (requests.RequestException, Exception) as e:
            # Fallback to mock data if API fails
            return self._get_mock_properties_for_sale(postcode)
    
    def get_rental_estimate(
        self,
        postcode: str,
        property_type: str = "houses",
        bedrooms: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get rental estimate for a property in a given area.
        
        Args:
            postcode: UK postcode
            property_type: Type of property (houses, flats)
            bedrooms: Number of bedrooms
            
        Returns:
            Dictionary containing rental estimates
        """
        if not self.api_key:
            return self._get_mock_rental_estimate(postcode, bedrooms)
            
        try:
            url = f"{self.base_url}/rental_estimates.json"
            
            params = {
                "api_key": self.api_key,
                "postcode": postcode,
                "property_type": property_type
            }
            
            if bedrooms:
                params["bedrooms"] = bedrooms
                
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "monthly_rent_low": Decimal(str(data.get("rent_low", 0))),
                "monthly_rent_high": Decimal(str(data.get("rent_high", 0))),
                "monthly_rent_average": Decimal(str(data.get("rent_average", 0))),
                "postcode": postcode,
                "property_type": property_type,
                "bedrooms": bedrooms,
                "currency": "GBP",
                "last_updated": datetime.now().isoformat(),
                "confidence": data.get("confidence", "medium")
            }
            
        except (requests.RequestException, Exception) as e:
            return self._get_mock_rental_estimate(postcode, bedrooms)
    
    def get_property_details(self, listing_id: str) -> Dict[str, Any]:
        """Get detailed information about a specific property.
        
        Args:
            listing_id: Zoopla listing ID
            
        Returns:
            Dictionary containing detailed property information
        """
        if not self.api_key:
            return self._get_mock_property_details(listing_id)
            
        try:
            url = f"{self.base_url}/property_details.json"
            
            params = {
                "api_key": self.api_key,
                "listing_id": listing_id
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            return self._process_property_detail(data)
            
        except (requests.RequestException, Exception) as e:
            return self._get_mock_property_details(listing_id)
    
    def estimate_yield(
        self,
        purchase_price: Decimal,
        postcode: str,
        property_type: str = "houses",
        bedrooms: Optional[int] = None
    ) -> Dict[str, Any]:
        """Estimate potential yield for a property based on rental estimates.
        
        Args:
            purchase_price: Property purchase price
            postcode: Property postcode
            property_type: Type of property
            bedrooms: Number of bedrooms
            
        Returns:
            Dictionary containing yield estimates
        """
        rental_estimate = self.get_rental_estimate(postcode, property_type, bedrooms)
        
        monthly_rent_low = rental_estimate["monthly_rent_low"]
        monthly_rent_high = rental_estimate["monthly_rent_high"]
        monthly_rent_average = rental_estimate["monthly_rent_average"]
        
        # Calculate annual rental income estimates
        annual_rent_low = monthly_rent_low * 12
        annual_rent_high = monthly_rent_high * 12
        annual_rent_average = monthly_rent_average * 12
        
        # Calculate gross yield estimates
        gross_yield_low = (annual_rent_low / purchase_price * 100) if purchase_price > 0 else Decimal('0')
        gross_yield_high = (annual_rent_high / purchase_price * 100) if purchase_price > 0 else Decimal('0')
        gross_yield_average = (annual_rent_average / purchase_price * 100) if purchase_price > 0 else Decimal('0')
        
        return {
            "purchase_price": purchase_price,
            "rental_estimates": rental_estimate,
            "yield_estimates": {
                "gross_yield_low": round(gross_yield_low, 2),
                "gross_yield_high": round(gross_yield_high, 2),
                "gross_yield_average": round(gross_yield_average, 2)
            },
            "annual_income_estimates": {
                "low": annual_rent_low,
                "high": annual_rent_high,
                "average": annual_rent_average
            },
            "postcode": postcode,
            "property_type": property_type,
            "bedrooms": bedrooms,
            "last_updated": datetime.now().isoformat()
        }
    
    def _process_property_listings(self, listings: List[Dict]) -> List[Dict]:
        """Process and standardize property listing data."""
        processed = []
        
        for listing in listings:
            processed.append({
                "listing_id": listing.get("listing_id"),
                "price": Decimal(str(listing.get("price", 0))),
                "address": listing.get("displayable_address"),
                "postcode": listing.get("postcode"),
                "property_type": listing.get("property_type"),
                "bedrooms": listing.get("num_bedrooms"),
                "bathrooms": listing.get("num_bathrooms"),
                "description": listing.get("description"),
                "agent": listing.get("agent_name"),
                "listing_date": listing.get("first_published_date"),
                "image_url": listing.get("image_url"),
                "details_url": listing.get("details_url")
            })
            
        return processed
    
    def _process_property_detail(self, data: Dict) -> Dict[str, Any]:
        """Process detailed property information."""
        return {
            "listing_id": data.get("listing_id"),
            "price": Decimal(str(data.get("price", 0))),
            "address": data.get("displayable_address"),
            "postcode": data.get("postcode"),
            "property_type": data.get("property_type"),
            "bedrooms": data.get("num_bedrooms"),
            "bathrooms": data.get("num_bathrooms"),
            "description": data.get("description"),
            "features": data.get("property_features", []),
            "floor_plan": data.get("floor_plan", []),
            "images": data.get("image_url", []),
            "agent": {
                "name": data.get("agent_name"),
                "phone": data.get("agent_phone"),
                "email": data.get("agent_email")
            },
            "listing_date": data.get("first_published_date"),
            "last_updated": datetime.now().isoformat()
        }
    
    def _get_mock_properties_for_sale(self, postcode: str) -> Dict[str, Any]:
        """Return mock property listings for testing/fallback."""
        return {
            "properties": [
                {
                    "listing_id": "12345678",
                    "price": Decimal("350000"),
                    "address": f"123 Example Street, {postcode}",
                    "postcode": postcode,
                    "property_type": "flat",
                    "bedrooms": 2,
                    "bathrooms": 1,
                    "description": "Modern 2-bedroom flat in excellent condition",
                    "agent": "Example Estate Agents",
                    "listing_date": "2024-01-15",
                    "image_url": "https://example.com/image1.jpg",
                    "details_url": "https://example.com/property/12345678"
                },
                {
                    "listing_id": "87654321",
                    "price": Decimal("425000"),
                    "address": f"456 Sample Road, {postcode}",
                    "postcode": postcode,
                    "property_type": "house",
                    "bedrooms": 3,
                    "bathrooms": 2,
                    "description": "Spacious 3-bedroom house with garden",
                    "agent": "Sample Property Co",
                    "listing_date": "2024-01-20",
                    "image_url": "https://example.com/image2.jpg",
                    "details_url": "https://example.com/property/87654321"
                }
            ],
            "total_results": 2,
            "area_stats": {
                "average_price": 387500,
                "price_trend": "rising"
            },
            "postcode": postcode,
            "search_radius": 0.5,
            "last_updated": datetime.now().isoformat(),
            "note": "Mock data - API key not configured"
        }
    
    def _get_mock_rental_estimate(self, postcode: str, bedrooms: Optional[int]) -> Dict[str, Any]:
        """Return mock rental estimates for testing/fallback."""
        # Base estimates vary by number of bedrooms
        base_rent = {
            1: 1200,
            2: 1800,
            3: 2400,
            4: 3000
        }
        
        bed_count = bedrooms or 2
        monthly_avg = base_rent.get(bed_count, 1800)
        
        return {
            "monthly_rent_low": Decimal(str(monthly_avg - 200)),
            "monthly_rent_high": Decimal(str(monthly_avg + 300)),
            "monthly_rent_average": Decimal(str(monthly_avg)),
            "postcode": postcode,
            "property_type": "houses",
            "bedrooms": bedrooms,
            "currency": "GBP",
            "last_updated": datetime.now().isoformat(),
            "confidence": "medium",
            "note": "Mock data - API key not configured"
        }
    
    def _get_mock_property_details(self, listing_id: str) -> Dict[str, Any]:
        """Return mock property details for testing/fallback."""
        return {
            "listing_id": listing_id,
            "price": Decimal("350000"),
            "address": "123 Example Street, London",
            "postcode": "SW1A 1AA",
            "property_type": "flat",
            "bedrooms": 2,
            "bathrooms": 1,
            "description": "Modern 2-bedroom flat in excellent condition with great transport links",
            "features": ["Central Heating", "Double Glazing", "Balcony"],
            "floor_plan": [],
            "images": ["https://example.com/image1.jpg"],
            "agent": {
                "name": "Example Estate Agents",
                "phone": "020 1234 5678",
                "email": "info@example-agents.co.uk"
            },
            "listing_date": "2024-01-15",
            "last_updated": datetime.now().isoformat(),
            "note": "Mock data - API key not configured"
        }