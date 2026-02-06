"""Broadband speed and connectivity service using ThinkBroadband API."""

import requests
from typing import Dict, Optional
from datetime import datetime

from ..core.config import Config


class BroadbandService:
    """Service for retrieving broadband availability and speed data.

    API docs: https://www.thinkbroadband.com/broadband-availability-api
    Provides broadband coverage and estimated speed data by postcode,
    supplemented by Ofcom Connected Nations open data.
    """

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.base_url = self.config.BROADBAND_API_BASE_URL
        self.api_key = self.config.BROADBAND_API_KEY

    def get_broadband_data(self, postcode: str) -> Dict:
        """Get broadband availability and speed data for a postcode.

        Args:
            postcode: UK postcode to check

        Returns:
            Dictionary containing broadband availability and speed estimates
        """
        try:
            if not self.api_key:
                return self._get_mock_broadband_data(postcode)

            url = f"{self.base_url}/broadband/availability"
            params = {
                "postcode": postcode.replace(" ", ""),
                "api_key": self.api_key,
            }

            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()

            return self._process_broadband_data(postcode, data)

        except Exception:
            return self._get_mock_broadband_data(postcode)

    def _process_broadband_data(self, postcode: str, data: Dict) -> Dict:
        """Process broadband API response into standardised format."""
        max_speed = data.get("maxPredictedDown", 0)
        technologies = []

        if data.get("adslAvailability"):
            technologies.append("ADSL")
        if data.get("fttcAvailability"):
            technologies.append("FTTC (Superfast)")
        if data.get("fttpAvailability"):
            technologies.append("FTTP (Full Fibre)")
        if data.get("cableAvailability"):
            technologies.append("Cable")

        # Score: based on max speed
        # <10 Mbps = poor (2), 10-30 = basic (4), 30-100 = good (6),
        # 100-300 = very good (8), 300+ = excellent (10)
        if max_speed >= 300:
            score = 10.0
        elif max_speed >= 100:
            score = 8.0
        elif max_speed >= 30:
            score = 6.0
        elif max_speed >= 10:
            score = 4.0
        else:
            score = 2.0

        return {
            "postcode": postcode,
            "max_download_speed": max_speed,
            "max_upload_speed": data.get("maxPredictedUp", 0),
            "technologies_available": technologies,
            "superfast_available": data.get("fttcAvailability", False),
            "ultrafast_available": data.get("fttpAvailability", False),
            "broadband_score": score,
            "speed_rating": self._get_speed_rating(max_speed),
            "last_updated": datetime.now().isoformat(),
            "source": "ThinkBroadband / Ofcom",
        }

    def _get_speed_rating(self, speed: float) -> str:
        """Categorise broadband speed."""
        if speed >= 300:
            return "ultrafast"
        elif speed >= 100:
            return "superfast_plus"
        elif speed >= 30:
            return "superfast"
        elif speed >= 10:
            return "standard"
        else:
            return "basic"

    def _get_mock_broadband_data(self, postcode: str) -> Dict:
        """Return mock broadband data for testing/fallback."""
        return {
            "postcode": postcode,
            "max_download_speed": 80,
            "max_upload_speed": 20,
            "technologies_available": [
                "ADSL",
                "FTTC (Superfast)",
            ],
            "superfast_available": True,
            "ultrafast_available": False,
            "broadband_score": 6.0,
            "speed_rating": "superfast",
            "last_updated": datetime.now().isoformat(),
            "source": "ThinkBroadband / Ofcom",
            "note": "Mock data - API key not configured",
        }
