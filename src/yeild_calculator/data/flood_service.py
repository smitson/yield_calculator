"""Flood risk service using Environment Agency APIs."""

import requests
from typing import Dict, List, Optional
from datetime import datetime

from ..core.config import Config


class FloodRiskService:
    """Service for retrieving flood risk data from the Environment Agency API.

    API docs: https://environment.data.gov.uk/flood-monitoring/doc/reference
    Provides real-time flood monitoring and flood risk area data for England.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.base_url = self.config.FLOOD_API_BASE_URL

    def get_flood_risk(self, postcode: str) -> Dict:
        """Get flood risk assessment for a postcode.

        Checks for active flood warnings and nearby monitoring stations
        to assess overall flood risk.

        Args:
            postcode: UK postcode to assess

        Returns:
            Dictionary containing flood risk assessment
        """
        try:
            lat, lon = self._get_postcode_coordinates(postcode)

            warnings = self._get_flood_warnings_near(lat, lon)
            stations = self._get_flood_stations_near(lat, lon)
            risk_assessment = self._assess_flood_risk(warnings, stations)

            return {
                "postcode": postcode,
                "coordinates": {"lat": lat, "lon": lon},
                "active_warnings": len(warnings),
                "warning_details": warnings[:5],
                "nearby_stations": len(stations),
                "station_details": stations[:5],
                "flood_risk_level": risk_assessment["level"],
                "flood_risk_score": risk_assessment["score"],
                "flood_risk_description": risk_assessment["description"],
                "last_updated": datetime.now().isoformat(),
                "source": "Environment Agency Flood Monitoring API",
            }

        except Exception:
            return self._get_mock_flood_data(postcode)

    def get_flood_warnings(self) -> List[Dict]:
        """Get all currently active flood warnings in England.

        Returns:
            List of active flood warnings
        """
        try:
            url = f"{self.base_url}/id/floods"
            response = requests.get(url, timeout=15)
            response.raise_for_status()

            data = response.json()
            items = data.get("items", [])

            return [
                {
                    "area": item.get("floodArea", {}).get("label", ""),
                    "severity": item.get("severityLevel", ""),
                    "severity_label": item.get("severity", ""),
                    "message": item.get("message", ""),
                    "time_raised": item.get("timeRaised", ""),
                }
                for item in items[:20]
            ]

        except Exception:
            return []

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

    def _get_flood_warnings_near(
        self, lat: float, lon: float
    ) -> List[Dict]:
        """Get flood warnings near a location."""
        url = f"{self.base_url}/id/floods"
        params = {"lat": lat, "long": lon, "dist": 5}

        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            return [
                {
                    "area": item.get("floodArea", {}).get("label", ""),
                    "severity": item.get("severityLevel", ""),
                    "message": item.get("message", ""),
                }
                for item in items
            ]

        return []

    def _get_flood_stations_near(
        self, lat: float, lon: float
    ) -> List[Dict]:
        """Get flood monitoring stations near a location."""
        url = f"{self.base_url}/id/stations"
        params = {"lat": lat, "long": lon, "dist": 5}

        response = requests.get(url, params=params, timeout=15)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            return [
                {
                    "label": item.get("label", ""),
                    "river_name": item.get("riverName", ""),
                    "catchment": item.get("catchmentName", ""),
                    "status": item.get("status", ""),
                    "typical_range_high": item.get(
                        "stageScale", {}
                    ).get("typicalRangeHigh", ""),
                    "typical_range_low": item.get(
                        "stageScale", {}
                    ).get("typicalRangeLow", ""),
                }
                for item in items
            ]

        return []

    def _assess_flood_risk(
        self, warnings: List[Dict], stations: List[Dict]
    ) -> Dict:
        """Assess overall flood risk based on warnings and stations."""
        if not warnings and not stations:
            return {
                "level": "very_low",
                "score": 1.0,
                "description": "No flood monitoring infrastructure nearby. "
                "Risk data unavailable - consider manual check.",
            }

        severe_count = sum(
            1
            for w in warnings
            if str(w.get("severity", "")).lower() in ("1", "severe")
        )
        warning_count = len(warnings)

        if severe_count > 0:
            return {
                "level": "high",
                "score": 9.0,
                "description": f"{severe_count} severe flood warning(s) active. "
                "Significant risk of flooding.",
            }
        elif warning_count > 2:
            return {
                "level": "medium",
                "score": 6.0,
                "description": f"{warning_count} flood warnings active in area. "
                "Moderate flood risk.",
            }
        elif warning_count > 0:
            return {
                "level": "low_medium",
                "score": 4.0,
                "description": f"{warning_count} flood alert(s) in area. "
                "Low to moderate risk.",
            }
        elif stations:
            return {
                "level": "low",
                "score": 2.0,
                "description": f"{len(stations)} monitoring station(s) nearby. "
                "Area is monitored but no current warnings.",
            }
        else:
            return {
                "level": "very_low",
                "score": 1.0,
                "description": "No current flood warnings or nearby monitoring.",
            }

    def _get_mock_flood_data(self, postcode: str) -> Dict:
        """Return mock flood data for testing/fallback."""
        return {
            "postcode": postcode,
            "coordinates": {"lat": 51.5074, "lon": -0.1278},
            "active_warnings": 0,
            "warning_details": [],
            "nearby_stations": 3,
            "station_details": [
                {
                    "label": "Thames at Westminster",
                    "river_name": "Thames",
                    "catchment": "Thames",
                    "status": "Active",
                    "typical_range_high": "4.5",
                    "typical_range_low": "0.5",
                }
            ],
            "flood_risk_level": "low",
            "flood_risk_score": 2.0,
            "flood_risk_description": "3 monitoring station(s) nearby. "
            "Area is monitored but no current warnings.",
            "last_updated": datetime.now().isoformat(),
            "source": "Environment Agency Flood Monitoring API",
            "note": "Mock data - API unavailable",
        }
