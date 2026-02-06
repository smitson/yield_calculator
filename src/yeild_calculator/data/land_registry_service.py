"""HM Land Registry Price Paid Data service."""

import requests
from typing import Dict, List, Optional
from decimal import Decimal
from datetime import datetime

from ..core.config import Config


class LandRegistryService:
    """Service for retrieving price paid data from HM Land Registry.

    API docs: https://landregistry.data.gov.uk/app/doc/ppd/
    Provides historical transaction data for property sales in England & Wales.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.base_url = self.config.PROPERTY_API_BASE_URL

    def get_price_paid_data(
        self, postcode: str, limit: int = 20
    ) -> Dict:
        """Get price paid data for properties in a postcode.

        Args:
            postcode: UK postcode to search
            limit: Maximum number of results

        Returns:
            Dictionary containing price paid records and market analysis
        """
        try:
            transactions = self._query_price_paid(postcode, limit)
            analysis = self._analyze_transactions(transactions)

            return {
                "postcode": postcode,
                "total_transactions": len(transactions),
                "transactions": transactions,
                "market_analysis": analysis,
                "last_updated": datetime.now().isoformat(),
                "source": "HM Land Registry Price Paid Data",
            }

        except Exception:
            return self._get_mock_price_paid_data(postcode)

    def get_average_prices(self, postcode: str) -> Dict:
        """Get average property prices for an area.

        Args:
            postcode: UK postcode

        Returns:
            Dictionary containing average price data
        """
        try:
            transactions = self._query_price_paid(postcode, 50)
            if not transactions:
                return self._get_mock_average_prices(postcode)

            prices = [t["price"] for t in transactions if t.get("price")]

            if not prices:
                return self._get_mock_average_prices(postcode)

            avg_price = sum(prices) / len(prices)
            min_price = min(prices)
            max_price = max(prices)

            return {
                "postcode": postcode,
                "average_price": round(avg_price, 2),
                "min_price": min_price,
                "max_price": max_price,
                "sample_size": len(prices),
                "last_updated": datetime.now().isoformat(),
                "source": "HM Land Registry Price Paid Data",
            }

        except Exception:
            return self._get_mock_average_prices(postcode)

    def _query_price_paid(
        self, postcode: str, limit: int
    ) -> List[Dict]:
        """Query the Land Registry linked data API for price paid data."""
        # Use the REST-style API endpoint
        cleaned = postcode.replace(" ", "+").upper()
        url = f"{self.base_url}/data/ppi/transaction"
        params = {
            "propertyAddress.postcode": cleaned,
            "_pageSize": limit,
            "_sort": "-transactionDate",
        }

        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            items = data.get("result", {}).get("items", [])
            return [self._process_transaction(item) for item in items]

        return []

    def _process_transaction(self, item: Dict) -> Dict:
        """Process a single Land Registry transaction record."""
        address = item.get("propertyAddress", {})
        return {
            "price": int(item.get("pricePaid", 0)),
            "date": item.get("transactionDate", ""),
            "property_type": self._map_property_type(
                item.get("propertyType", {})
            ),
            "new_build": item.get("newBuild", False),
            "tenure": self._map_tenure(item.get("estateType", {})),
            "address": {
                "paon": address.get("paon", ""),
                "saon": address.get("saon", ""),
                "street": address.get("street", ""),
                "town": address.get("town", ""),
                "district": address.get("district", ""),
                "county": address.get("county", ""),
                "postcode": address.get("postcode", ""),
            },
            "transaction_category": item.get(
                "transactionCategory", ""
            ),
        }

    def _map_property_type(self, property_type: object) -> str:
        """Map Land Registry property type URI to readable string."""
        type_str = str(property_type)
        # Order matters: check more specific strings first
        checks = [
            ("semi-detached", "Semi-detached"),
            ("flat-maisonette", "Flat/Maisonette"),
            ("terraced", "Terraced"),
            ("detached", "Detached"),
        ]
        lower = type_str.lower()
        for key, value in checks:
            if key in lower:
                return value
        return "Other"

    def _map_tenure(self, estate_type: object) -> str:
        """Map Land Registry estate type URI to readable string."""
        type_str = str(estate_type)
        if "freehold" in type_str.lower():
            return "Freehold"
        elif "leasehold" in type_str.lower():
            return "Leasehold"
        return "Unknown"

    def _analyze_transactions(self, transactions: List[Dict]) -> Dict:
        """Analyze transaction data for market insights."""
        if not transactions:
            return {
                "average_price": 0,
                "price_trend": "insufficient_data",
                "volume": 0,
                "price_growth_score": 5.0,
            }

        prices = [t["price"] for t in transactions if t["price"] > 0]

        if not prices:
            return {
                "average_price": 0,
                "price_trend": "insufficient_data",
                "volume": 0,
                "price_growth_score": 5.0,
            }

        avg_price = sum(prices) / len(prices)

        # Simple trend: compare first half vs second half
        mid = len(prices) // 2
        if mid > 0:
            recent_avg = sum(prices[:mid]) / mid
            older_avg = sum(prices[mid:]) / (len(prices) - mid)
            if older_avg > 0:
                growth = ((recent_avg - older_avg) / older_avg) * 100
            else:
                growth = 0

            if growth > 5:
                trend = "rising"
            elif growth < -5:
                trend = "falling"
            else:
                trend = "stable"

            # Growth score: 0-10, where 10 is strongest growth
            growth_score = min(max(5 + growth / 4, 0), 10)
        else:
            trend = "insufficient_data"
            growth = 0
            growth_score = 5.0

        type_distribution = {}
        for t in transactions:
            pt = t.get("property_type", "Unknown")
            type_distribution[pt] = type_distribution.get(pt, 0) + 1

        return {
            "average_price": round(avg_price, 2),
            "price_trend": trend,
            "price_growth_pct": round(growth, 2),
            "price_growth_score": round(growth_score, 1),
            "volume": len(transactions),
            "type_distribution": type_distribution,
        }

    def _get_mock_price_paid_data(self, postcode: str) -> Dict:
        """Return mock price paid data for testing/fallback."""
        return {
            "postcode": postcode,
            "total_transactions": 5,
            "transactions": [
                {
                    "price": 350000,
                    "date": "2024-06-15",
                    "property_type": "Semi-detached",
                    "new_build": False,
                    "tenure": "Freehold",
                    "address": {
                        "paon": "10",
                        "saon": "",
                        "street": "Example Street",
                        "town": "London",
                        "district": "",
                        "county": "Greater London",
                        "postcode": postcode,
                    },
                    "transaction_category": "standard",
                },
                {
                    "price": 275000,
                    "date": "2024-03-20",
                    "property_type": "Flat/Maisonette",
                    "new_build": False,
                    "tenure": "Leasehold",
                    "address": {
                        "paon": "Flat 3",
                        "saon": "22",
                        "street": "Sample Road",
                        "town": "London",
                        "district": "",
                        "county": "Greater London",
                        "postcode": postcode,
                    },
                    "transaction_category": "standard",
                },
            ],
            "market_analysis": {
                "average_price": 312500,
                "price_trend": "rising",
                "price_growth_pct": 3.5,
                "price_growth_score": 5.9,
                "volume": 5,
                "type_distribution": {
                    "Semi-detached": 2,
                    "Flat/Maisonette": 2,
                    "Terraced": 1,
                },
            },
            "last_updated": datetime.now().isoformat(),
            "source": "HM Land Registry Price Paid Data",
            "note": "Mock data - API unavailable",
        }

    def _get_mock_average_prices(self, postcode: str) -> Dict:
        """Return mock average prices for testing/fallback."""
        return {
            "postcode": postcode,
            "average_price": 325000,
            "min_price": 215000,
            "max_price": 480000,
            "sample_size": 12,
            "last_updated": datetime.now().isoformat(),
            "source": "HM Land Registry Price Paid Data",
            "note": "Mock data - API unavailable",
        }
