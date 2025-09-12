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
            # Get coordinates for postcode (mock implementation)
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
        """Get latitude and longitude for a postcode.
        
        Note: This is a mock implementation. In production, you would use
        a postcode lookup service like postcodes.io
        """
        # Mock coordinates for common UK postcodes
        mock_coordinates = {
            "SW1A 1AA": (51.4994, -0.1244),  # Westminster
            "M1 1AA": (53.4808, -2.2426),     # Manchester
            "B1 1AA": (52.4862, -1.8904),     # Birmingham
            "LS1 1AA": (53.8008, -1.5491),    # Leeds
        }
        
        # Return mock coordinates or default to London
        return mock_coordinates.get(postcode, (51.5074, -0.1278))
    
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