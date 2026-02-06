"""Rightmove property listing service.

Rightmove does not offer a fully public search API. Their official API
(api-docs.rightmove.co.uk) is a Property Feed API intended for listing
management by estate agents. For property search data you typically need
a commercial data partnership or use the RapidAPI UK Real Estate Rightmove
endpoint. This service abstracts both approaches and falls back to mock
data when no key is configured.
"""

import requests
from typing import Dict, List, Optional, Any
from decimal import Decimal
from datetime import datetime

from ..core.config import Config


class RightmoveService:
    """Service for retrieving property data from Rightmove.

    Supports the RapidAPI UK Real Estate Rightmove endpoint or a direct
    Rightmove commercial data feed. Falls back to mock data when no API key
    is configured.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.base_url = self.config.RIGHTMOVE_API_BASE_URL
        self.api_key = self.config.RIGHTMOVE_API_KEY

    def search_properties(
        self,
        postcode: str,
        radius: float = 0.5,
        property_type: Optional[str] = None,
        min_price: Optional[int] = None,
        max_price: Optional[int] = None,
        bedrooms_min: Optional[int] = None,
        listing_type: str = "sale",
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """Search Rightmove for property listings.

        Args:
            postcode: UK postcode to search around
            radius: Search radius in miles
            property_type: Filter by property type
            min_price: Minimum price filter
            max_price: Maximum price filter
            bedrooms_min: Minimum bedrooms
            listing_type: 'sale' or 'rent'
            page_size: Number of results

        Returns:
            Dictionary containing property listings
        """
        if not self.api_key:
            return self._get_mock_search_results(postcode, listing_type)

        try:
            url = f"{self.base_url}/properties/list"
            headers = self._build_headers()
            params: Dict[str, Any] = {
                "searchLocation": postcode,
                "searchRadius": radius,
                "channel": listing_type.upper(),
                "maxResults": page_size,
            }

            if property_type:
                params["propertyType"] = property_type
            if min_price:
                params["minPrice"] = min_price
            if max_price:
                params["maxPrice"] = max_price
            if bedrooms_min:
                params["minBedrooms"] = bedrooms_min

            response = requests.get(
                url, headers=headers, params=params, timeout=15
            )
            response.raise_for_status()
            data = response.json()

            return {
                "properties": self._process_listings(
                    data.get("properties", [])
                ),
                "total_results": data.get("totalResults", 0),
                "postcode": postcode,
                "listing_type": listing_type,
                "search_radius": radius,
                "last_updated": datetime.now().isoformat(),
                "source": "Rightmove",
            }

        except Exception:
            return self._get_mock_search_results(postcode, listing_type)

    def get_property_details(self, property_id: str) -> Dict[str, Any]:
        """Get detailed information about a Rightmove listing.

        Args:
            property_id: Rightmove property ID

        Returns:
            Dictionary containing property details
        """
        if not self.api_key:
            return self._get_mock_property_details(property_id)

        try:
            url = f"{self.base_url}/properties/detail"
            headers = self._build_headers()
            params = {"id": property_id}

            response = requests.get(
                url, headers=headers, params=params, timeout=15
            )
            response.raise_for_status()
            data = response.json()

            return self._process_detail(data)

        except Exception:
            return self._get_mock_property_details(property_id)

    def get_market_comparison(
        self,
        postcode: str,
        bedrooms: Optional[int] = None,
        property_type: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get market comparison data from Rightmove for sale and rent.

        Searches both sale and rental listings to provide a comparative
        view useful for yield estimation.

        Args:
            postcode: UK postcode
            bedrooms: Filter by bedrooms
            property_type: Filter by type

        Returns:
            Dictionary containing sale and rental market comparison
        """
        sale_data = self.search_properties(
            postcode=postcode,
            property_type=property_type,
            bedrooms_min=bedrooms,
            listing_type="sale",
        )
        rental_data = self.search_properties(
            postcode=postcode,
            property_type=property_type,
            bedrooms_min=bedrooms,
            listing_type="rent",
        )

        sale_prices = [
            p["price"]
            for p in sale_data.get("properties", [])
            if p.get("price")
        ]
        rental_prices = [
            p["price"]
            for p in rental_data.get("properties", [])
            if p.get("price")
        ]

        avg_sale = (
            sum(sale_prices) / len(sale_prices) if sale_prices else 0
        )
        avg_rent = (
            sum(rental_prices) / len(rental_prices) if rental_prices else 0
        )

        # Calculate indicative gross yield from Rightmove data
        if avg_sale > 0 and avg_rent > 0:
            indicative_yield = round(
                (avg_rent * 12 / avg_sale) * 100, 2
            )
        else:
            indicative_yield = 0

        return {
            "postcode": postcode,
            "sale_listings": sale_data.get("total_results", 0),
            "rental_listings": rental_data.get("total_results", 0),
            "average_sale_price": round(avg_sale, 2),
            "average_monthly_rent": round(avg_rent, 2),
            "indicative_gross_yield": indicative_yield,
            "last_updated": datetime.now().isoformat(),
            "source": "Rightmove",
        }

    def _build_headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {"Accept": "application/json"}
        if self.api_key:
            headers["X-RapidAPI-Key"] = self.api_key
        return headers

    def _process_listings(self, listings: List[Dict]) -> List[Dict]:
        """Process raw Rightmove listing data."""
        processed = []
        for listing in listings:
            processed.append(
                {
                    "property_id": str(listing.get("id", "")),
                    "price": int(listing.get("price", {}).get("amount", 0)),
                    "address": listing.get("displayAddress", ""),
                    "postcode": listing.get("postcode", ""),
                    "property_type": listing.get("propertySubType", ""),
                    "bedrooms": listing.get("bedrooms", 0),
                    "bathrooms": listing.get("bathrooms", 0),
                    "description": listing.get("summary", ""),
                    "agent": listing.get("customer", {}).get(
                        "branchDisplayName", ""
                    ),
                    "listing_date": listing.get("firstVisibleDate", ""),
                    "image_url": listing.get("propertyImages", {}).get(
                        "mainImageSrc", ""
                    ),
                    "details_url": listing.get("propertyUrl", ""),
                }
            )
        return processed

    def _process_detail(self, data: Dict) -> Dict[str, Any]:
        """Process Rightmove property detail response."""
        return {
            "property_id": str(data.get("id", "")),
            "price": int(data.get("price", {}).get("amount", 0)),
            "address": data.get("displayAddress", ""),
            "postcode": data.get("postcode", ""),
            "property_type": data.get("propertySubType", ""),
            "bedrooms": data.get("bedrooms", 0),
            "bathrooms": data.get("bathrooms", 0),
            "description": data.get("text", {}).get("description", ""),
            "features": data.get("keyFeatures", []),
            "agent": {
                "name": data.get("customer", {}).get(
                    "branchDisplayName", ""
                ),
                "phone": data.get("customer", {}).get("contactTelephone", ""),
            },
            "floorplan_urls": [
                fp.get("url", "")
                for fp in data.get("floorplans", [])
            ],
            "image_urls": [
                img.get("url", "")
                for img in data.get("propertyImages", {}).get("images", [])
            ],
            "latitude": data.get("location", {}).get("latitude"),
            "longitude": data.get("location", {}).get("longitude"),
            "last_updated": datetime.now().isoformat(),
            "source": "Rightmove",
        }

    def _get_mock_search_results(
        self, postcode: str, listing_type: str
    ) -> Dict[str, Any]:
        """Return mock search results for testing/fallback."""
        if listing_type == "rent":
            return {
                "properties": [
                    {
                        "property_id": "RM-R-001",
                        "price": 1800,
                        "address": f"15 Sample Lane, {postcode}",
                        "postcode": postcode,
                        "property_type": "Flat",
                        "bedrooms": 2,
                        "bathrooms": 1,
                        "description": "Well-maintained 2-bed flat, close to transport",
                        "agent": "London Lettings Ltd",
                        "listing_date": "2024-02-01",
                        "image_url": "",
                        "details_url": "",
                    },
                    {
                        "property_id": "RM-R-002",
                        "price": 2400,
                        "address": f"42 Oak Avenue, {postcode}",
                        "postcode": postcode,
                        "property_type": "House",
                        "bedrooms": 3,
                        "bathrooms": 2,
                        "description": "Spacious 3-bed house with garden",
                        "agent": "Premier Properties",
                        "listing_date": "2024-01-20",
                        "image_url": "",
                        "details_url": "",
                    },
                ],
                "total_results": 2,
                "postcode": postcode,
                "listing_type": listing_type,
                "search_radius": 0.5,
                "last_updated": datetime.now().isoformat(),
                "source": "Rightmove",
                "note": "Mock data - API key not configured",
            }

        return {
            "properties": [
                {
                    "property_id": "RM-S-001",
                    "price": 375000,
                    "address": f"10 High Street, {postcode}",
                    "postcode": postcode,
                    "property_type": "Terraced",
                    "bedrooms": 3,
                    "bathrooms": 1,
                    "description": "Victorian terrace with period features",
                    "agent": "Smith & Jones Estate Agents",
                    "listing_date": "2024-01-10",
                    "image_url": "",
                    "details_url": "",
                },
                {
                    "property_id": "RM-S-002",
                    "price": 285000,
                    "address": f"Flat 4, River Court, {postcode}",
                    "postcode": postcode,
                    "property_type": "Flat",
                    "bedrooms": 2,
                    "bathrooms": 1,
                    "description": "Modern apartment with river views",
                    "agent": "Riverside Estates",
                    "listing_date": "2024-02-05",
                    "image_url": "",
                    "details_url": "",
                },
            ],
            "total_results": 2,
            "postcode": postcode,
            "listing_type": listing_type,
            "search_radius": 0.5,
            "last_updated": datetime.now().isoformat(),
            "source": "Rightmove",
            "note": "Mock data - API key not configured",
        }

    def _get_mock_property_details(
        self, property_id: str
    ) -> Dict[str, Any]:
        """Return mock property details for testing/fallback."""
        return {
            "property_id": property_id,
            "price": 350000,
            "address": "10 High Street, London",
            "postcode": "SW1A 1AA",
            "property_type": "Terraced",
            "bedrooms": 3,
            "bathrooms": 1,
            "description": "Charming Victorian terraced house with period features",
            "features": [
                "Period features",
                "Garden",
                "Gas central heating",
                "Double glazing",
            ],
            "agent": {
                "name": "Smith & Jones Estate Agents",
                "phone": "020 1234 5678",
            },
            "floorplan_urls": [],
            "image_urls": [],
            "latitude": 51.5014,
            "longitude": -0.1419,
            "last_updated": datetime.now().isoformat(),
            "source": "Rightmove",
            "note": "Mock data - API key not configured",
        }
