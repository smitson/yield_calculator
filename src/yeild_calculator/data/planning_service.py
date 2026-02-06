"""Planning applications service using the Planning Data API (DLUHC)."""

import requests
from typing import Dict, List, Optional
from datetime import datetime

from ..core.config import Config


class PlanningService:
    """Service for retrieving planning application data from planning.data.gov.uk.

    API docs: https://www.planning.data.gov.uk/docs
    Provides planning data collected from local planning authorities across England.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.base_url = self.config.PLANNING_API_BASE_URL

    def get_planning_data(self, postcode: str) -> Dict:
        """Get planning applications and local development context for a postcode.

        Args:
            postcode: UK postcode to search

        Returns:
            Dictionary containing planning data and development analysis
        """
        try:
            lat, lon = self._get_postcode_coordinates(postcode)
            local_authority = self._get_local_authority(postcode)

            # Query planning entities near the location
            entities = self._get_planning_entities_near(lat, lon)

            analysis = self._analyze_planning_data(entities)

            return {
                "postcode": postcode,
                "local_authority": local_authority,
                "coordinates": {"lat": lat, "lon": lon},
                "nearby_applications": len(entities),
                "application_details": entities[:10],
                "development_activity_score": analysis["activity_score"],
                "area_classification": analysis["classification"],
                "planning_risk": analysis["planning_risk"],
                "last_updated": datetime.now().isoformat(),
                "source": "Planning Data (DLUHC)",
            }

        except Exception:
            return self._get_mock_planning_data(postcode)

    def get_local_authority_info(self, postcode: str) -> Dict:
        """Get local planning authority information for a postcode.

        Args:
            postcode: UK postcode

        Returns:
            Dictionary containing local authority information
        """
        try:
            local_authority = self._get_local_authority(postcode)
            return {
                "postcode": postcode,
                "local_authority": local_authority,
                "last_updated": datetime.now().isoformat(),
            }
        except Exception:
            return {
                "postcode": postcode,
                "local_authority": {"name": "Unknown", "code": "Unknown"},
                "note": "Could not resolve local authority",
            }

    def _get_postcode_coordinates(
        self, postcode: str
    ) -> tuple[float, float]:
        """Get lat/lon for a postcode using postcodes.io."""
        cleaned = postcode.replace(" ", "").upper()
        url = f"https://api.postcodes.io/postcodes/{cleaned}"

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get("status") == 200 and data.get("result"):
                result = data["result"]
                return (result["latitude"], result["longitude"])

        raise ValueError(
            f"Could not resolve coordinates for postcode: {postcode}"
        )

    def _get_local_authority(self, postcode: str) -> Dict:
        """Get local authority from postcodes.io."""
        cleaned = postcode.replace(" ", "").upper()
        url = f"https://api.postcodes.io/postcodes/{cleaned}"

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get("status") == 200 and data.get("result"):
                result = data["result"]
                return {
                    "name": result.get("admin_district", "Unknown"),
                    "code": result.get("admin_district", "Unknown"),
                    "region": result.get("region", "Unknown"),
                    "parliamentary_constituency": result.get(
                        "parliamentary_constituency", "Unknown"
                    ),
                }

        return {"name": "Unknown", "code": "Unknown"}

    def _get_planning_entities_near(
        self, lat: float, lon: float
    ) -> List[Dict]:
        """Query planning entities near coordinates."""
        url = f"{self.base_url}/entity.json"
        params = {
            "latitude": lat,
            "longitude": lon,
            "radius": 1000,
            "limit": 50,
        }

        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            entities = data.get("entities", [])
            return [
                {
                    "reference": entity.get("reference", ""),
                    "name": entity.get("name", ""),
                    "dataset": entity.get("dataset", ""),
                    "organisation": entity.get(
                        "organisation-entity", ""
                    ),
                    "entry_date": entity.get("entry-date", ""),
                    "start_date": entity.get("start-date", ""),
                    "point": entity.get("point", ""),
                }
                for entity in entities
            ]

        return []

    def _analyze_planning_data(self, entities: List[Dict]) -> Dict:
        """Analyze planning data to assess development activity."""
        count = len(entities)

        if count >= 30:
            return {
                "activity_score": 9.0,
                "classification": "high_development",
                "planning_risk": "Area has very high development activity. "
                "Property values may be volatile due to ongoing changes.",
            }
        elif count >= 15:
            return {
                "activity_score": 7.0,
                "classification": "active_development",
                "planning_risk": "Area has significant development activity. "
                "Good sign for regeneration but check for disruptive projects.",
            }
        elif count >= 5:
            return {
                "activity_score": 5.0,
                "classification": "moderate_development",
                "planning_risk": "Moderate development activity. "
                "Area is stable with some growth.",
            }
        elif count >= 1:
            return {
                "activity_score": 3.0,
                "classification": "low_development",
                "planning_risk": "Low development activity. "
                "Established area with minimal change.",
            }
        else:
            return {
                "activity_score": 1.0,
                "classification": "minimal_development",
                "planning_risk": "Very little development data available. "
                "May indicate a conservation area or limited growth.",
            }

    def _get_mock_planning_data(self, postcode: str) -> Dict:
        """Return mock planning data for testing/fallback."""
        return {
            "postcode": postcode,
            "local_authority": {
                "name": "Westminster",
                "code": "Westminster",
                "region": "London",
                "parliamentary_constituency": "Cities of London and Westminster",
            },
            "coordinates": {"lat": 51.5074, "lon": -0.1278},
            "nearby_applications": 12,
            "application_details": [
                {
                    "reference": "PLAN/2024/001",
                    "name": "Residential development",
                    "dataset": "planning-application",
                    "organisation": "local-authority",
                    "entry_date": "2024-01-15",
                    "start_date": "2024-02-01",
                    "point": "POINT(-0.1278 51.5074)",
                },
                {
                    "reference": "PLAN/2024/002",
                    "name": "Change of use",
                    "dataset": "planning-application",
                    "organisation": "local-authority",
                    "entry_date": "2024-03-10",
                    "start_date": "2024-04-01",
                    "point": "POINT(-0.1285 51.5080)",
                },
            ],
            "development_activity_score": 5.0,
            "area_classification": "moderate_development",
            "planning_risk": "Moderate development activity. "
            "Area is stable with some growth.",
            "last_updated": datetime.now().isoformat(),
            "source": "Planning Data (DLUHC)",
            "note": "Mock data - API unavailable",
        }
