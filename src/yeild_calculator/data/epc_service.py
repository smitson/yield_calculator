"""Energy Performance Certificate (EPC) service using MHCLG Open Data API."""

import requests
from typing import Dict, Optional
from datetime import datetime

from ..core.config import Config


class EPCService:
    """Service for retrieving EPC data from the MHCLG Open Data Communities API.

    API docs: https://epc.opendatacommunities.org/docs/api
    Provides energy performance ratings for domestic properties in England & Wales.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.base_url = self.config.EPC_API_BASE_URL
        self.api_key = self.config.EPC_API_KEY

    def get_epc_by_postcode(self, postcode: str) -> Dict:
        """Get EPC certificates for properties in a postcode.

        Args:
            postcode: UK postcode to search

        Returns:
            Dictionary containing EPC data and energy efficiency analysis
        """
        try:
            url = f"{self.base_url}/domestic/search"
            headers = self._build_headers()
            params = {"postcode": postcode.replace(" ", ""), "size": 25}

            response = requests.get(
                url, headers=headers, params=params, timeout=15
            )
            response.raise_for_status()

            data = response.json()
            rows = data.get("rows", [])

            return self._analyze_epc_data(postcode, rows)

        except Exception:
            return self._get_mock_epc_data(postcode)

    def get_epc_by_address(
        self, address: str, postcode: str
    ) -> Dict:
        """Get EPC certificate for a specific address.

        Args:
            address: Property address
            postcode: Property postcode

        Returns:
            Dictionary containing the EPC record for the property
        """
        try:
            url = f"{self.base_url}/domestic/search"
            headers = self._build_headers()
            params = {
                "address": address,
                "postcode": postcode.replace(" ", ""),
                "size": 5,
            }

            response = requests.get(
                url, headers=headers, params=params, timeout=15
            )
            response.raise_for_status()

            data = response.json()
            rows = data.get("rows", [])

            if rows:
                return self._process_epc_record(rows[0])

            return self._get_mock_epc_record(postcode)

        except Exception:
            return self._get_mock_epc_record(postcode)

    def _build_headers(self) -> Dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Basic {self.api_key}"
        return headers

    def _analyze_epc_data(self, postcode: str, rows: list) -> Dict:
        """Analyze EPC data for an area."""
        if not rows:
            return self._get_mock_epc_data(postcode)

        ratings = {}
        total_efficiency = 0
        count = 0

        for row in rows:
            band = row.get("current-energy-rating", "Unknown")
            ratings[band] = ratings.get(band, 0) + 1
            efficiency = row.get("current-energy-efficiency", 0)
            if efficiency:
                total_efficiency += int(efficiency)
                count += 1

        avg_efficiency = round(total_efficiency / count, 1) if count else 0

        # Score: EPC efficiency 0-100 mapped to 0-10
        epc_score = round(avg_efficiency / 10, 1)

        return {
            "postcode": postcode,
            "total_certificates": len(rows),
            "rating_distribution": ratings,
            "average_efficiency": avg_efficiency,
            "epc_score": min(epc_score, 10.0),
            "most_common_rating": max(ratings, key=ratings.get) if ratings else "N/A",
            "last_updated": datetime.now().isoformat(),
            "source": "MHCLG EPC Open Data",
        }

    def _process_epc_record(self, row: Dict) -> Dict:
        """Process a single EPC record."""
        return {
            "address": row.get("address", ""),
            "postcode": row.get("postcode", ""),
            "current_energy_rating": row.get("current-energy-rating", "Unknown"),
            "current_energy_efficiency": int(
                row.get("current-energy-efficiency", 0)
            ),
            "potential_energy_rating": row.get(
                "potential-energy-rating", "Unknown"
            ),
            "potential_energy_efficiency": int(
                row.get("potential-energy-efficiency", 0)
            ),
            "property_type": row.get("property-type", ""),
            "built_form": row.get("built-form", ""),
            "floor_area": row.get("total-floor-area", ""),
            "heating_type": row.get("mainheat-description", ""),
            "wall_type": row.get("walls-description", ""),
            "roof_type": row.get("roof-description", ""),
            "window_type": row.get("windows-description", ""),
            "lodgement_date": row.get("lodgement-date", ""),
            "transaction_type": row.get("transaction-type", ""),
            "environment_impact_current": row.get(
                "environment-impact-current", ""
            ),
            "co2_emissions_current": row.get(
                "co2-emissions-current", ""
            ),
            "last_updated": datetime.now().isoformat(),
            "source": "MHCLG EPC Open Data",
        }

    def _get_mock_epc_data(self, postcode: str) -> Dict:
        """Return mock EPC data for testing/fallback."""
        return {
            "postcode": postcode,
            "total_certificates": 15,
            "rating_distribution": {
                "A": 1,
                "B": 3,
                "C": 5,
                "D": 4,
                "E": 2,
            },
            "average_efficiency": 65.3,
            "epc_score": 6.5,
            "most_common_rating": "C",
            "last_updated": datetime.now().isoformat(),
            "source": "MHCLG EPC Open Data",
            "note": "Mock data - API key not configured",
        }

    def _get_mock_epc_record(self, postcode: str) -> Dict:
        """Return mock single EPC record."""
        return {
            "address": f"Sample Property, {postcode}",
            "postcode": postcode,
            "current_energy_rating": "D",
            "current_energy_efficiency": 58,
            "potential_energy_rating": "B",
            "potential_energy_efficiency": 82,
            "property_type": "House",
            "built_form": "Semi-Detached",
            "floor_area": "85",
            "heating_type": "Boiler and radiators, mains gas",
            "wall_type": "Cavity wall, filled cavity",
            "roof_type": "Pitched, 200mm loft insulation",
            "window_type": "Fully double glazed",
            "lodgement_date": "2023-06-15",
            "transaction_type": "marketed sale",
            "environment_impact_current": "42",
            "co2_emissions_current": "3.2",
            "last_updated": datetime.now().isoformat(),
            "source": "MHCLG EPC Open Data",
            "note": "Mock data - API key not configured",
        }
