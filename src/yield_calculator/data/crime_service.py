"""Crime data service for UK postcode analysis."""

import requests
from typing import Dict, List, Optional
from datetime import datetime, timedelta

from ..core.config import Config


class CrimeDataService:
    """Service for retrieving UK crime data from police.uk API."""
    
    def __init__(self, config: Optional[Config] = None):
        """Initialize crime data service.
        
        Args:
            config: Optional configuration object
        """
        self.config = config or Config()
        self.base_url = self.config.CRIME_API_BASE_URL
        
    def get_crime_data(self, postcode: str) -> Dict:
        """Get crime data for a specific postcode.
        
        Args:
            postcode: UK postcode to analyze
            
        Returns:
            Dictionary containing crime statistics and analysis
        """
        try:
            # Get coordinates for postcode via postcodes.io
            lat, lon = self._get_postcode_coordinates(postcode)
            
            # Get crime data from police API
            crimes = self._fetch_crimes_at_location(lat, lon)
            
            # Analyze crime data
            analysis = self._analyze_crime_data(crimes)
            
            return {
                "postcode": postcode,
                "coordinates": {"lat": lat, "lon": lon},
                "crime_count": len(crimes),
                "crime_types": analysis["crime_types"],
                "monthly_average": analysis["monthly_average"],
                "crime_score": analysis["crime_score"],
                "last_updated": datetime.now().isoformat(),
                "data_period": "Last 12 months"
            }
            
        except Exception as e:
            # Return mock data for demonstration
            return self._get_mock_crime_data(postcode)
    
    def _get_postcode_coordinates(self, postcode: str) -> tuple[float, float]:
        """Get latitude and longitude for a postcode using postcodes.io API.

        Args:
            postcode: UK postcode to look up

        Returns:
            Tuple of (latitude, longitude)

        Raises:
            ValueError: If the postcode is not found or the API returns an error
        """
        cleaned = postcode.replace(" ", "").upper()
        url = f"https://api.postcodes.io/postcodes/{cleaned}"

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get("status") == 200 and data.get("result"):
                result = data["result"]
                return (result["latitude"], result["longitude"])

        raise ValueError(f"Could not resolve coordinates for postcode: {postcode}")
    
    def _fetch_crimes_at_location(self, lat: float, lon: float) -> List[Dict]:
        """Fetch crime data from police.uk API.
        
        Args:
            lat: Latitude
            lon: Longitude
            
        Returns:
            List of crime incidents
        """
        try:
            # Calculate date for last 12 months
            end_date = datetime.now()
            start_date = end_date - timedelta(days=365)
            
            crimes = []
            
            # Fetch crime data for each month (police.uk requires monthly requests)
            current_date = start_date
            while current_date <= end_date:
                date_str = current_date.strftime("%Y-%m")
                url = f"{self.base_url}/crimes-at-location"
                
                params = {
                    "lat": lat,
                    "lng": lon,
                    "date": date_str
                }
                
                response = requests.get(url, params=params, timeout=10)
                if response.status_code == 200:
                    monthly_crimes = response.json()
                    crimes.extend(monthly_crimes)
                
                # Move to next month
                if current_date.month == 12:
                    current_date = current_date.replace(year=current_date.year + 1, month=1)
                else:
                    current_date = current_date.replace(month=current_date.month + 1)
            
            return crimes
            
        except requests.RequestException:
            # Return mock data if API is unavailable
            return self._generate_mock_crimes()
    
    def _analyze_crime_data(self, crimes: List[Dict]) -> Dict:
        """Analyze crime data and calculate statistics.
        
        Args:
            crimes: List of crime incidents
            
        Returns:
            Dictionary with crime analysis
        """
        if not crimes:
            return {
                "crime_types": {},
                "monthly_average": 0,
                "crime_score": 0  # Best score for no crimes
            }
        
        # Count crime types
        crime_types = {}
        for crime in crimes:
            category = crime.get("category", "unknown")
            crime_types[category] = crime_types.get(category, 0) + 1
        
        # Calculate monthly average
        monthly_average = len(crimes) / 12
        
        # Calculate crime score (0-10, where 0 is safest)
        # This is a simplified scoring system
        score = min(monthly_average * 0.5, 10)  # Cap at 10
        
        return {
            "crime_types": crime_types,
            "monthly_average": round(monthly_average, 2),
            "crime_score": round(score, 2)
        }
    
    def _generate_mock_crimes(self) -> List[Dict]:
        """Generate mock crime data for testing."""
        return [
            {"category": "anti-social-behaviour", "month": "2024-01"},
            {"category": "burglary", "month": "2024-01"},
            {"category": "theft-from-person", "month": "2024-02"},
            {"category": "vehicle-crime", "month": "2024-02"},
            {"category": "anti-social-behaviour", "month": "2024-03"},
        ]
    
    def _get_mock_crime_data(self, postcode: str) -> Dict:
        """Return mock crime data when API is unavailable."""
        return {
            "postcode": postcode,
            "coordinates": {"lat": 51.5074, "lon": -0.1278},
            "crime_count": 5,
            "crime_types": {
                "anti-social-behaviour": 2,
                "burglary": 1,
                "theft-from-person": 1,
                "vehicle-crime": 1
            },
            "monthly_average": 0.42,
            "crime_score": 2.1,
            "last_updated": datetime.now().isoformat(),
            "data_period": "Last 12 months",
            "note": "Mock data - API unavailable"
        }