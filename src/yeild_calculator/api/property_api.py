"""Property data and analysis API endpoints."""

from flask import Blueprint, request, jsonify

from ..data.crime_service import CrimeDataService
from ..models.property import Property, PropertyAnalysis

property_bp = Blueprint('property', __name__, url_prefix='/api/property')


@property_bp.route('/analyze', methods=['POST'])
def analyze_property():
    """Analyze a property including crime data and desirability."""
    try:
        data = request.get_json()
        
        # Create property model
        property_data = Property(**data['property'])
        
        result = {
            "property": property_data.model_dump(),
            "postcode": property_data.postcode,
            "analysis": {}
        }
        
        # Get crime data if requested
        if data.get('include_crime_data', False):
            crime_service = CrimeDataService()
            crime_data = crime_service.get_crime_data(property_data.postcode)
            result["analysis"]["crime"] = crime_data
        
        # Calculate desirability score based on available data
        desirability_factors = []
        
        # Transport links (mock data for now)
        if data.get('include_transport_score', False):
            transport_score = 7.5  # Mock score
            desirability_factors.append(transport_score)
            result["analysis"]["transport_score"] = transport_score
        
        # Schools (mock data for now)
        if data.get('include_school_ratings', False):
            school_score = 8.2  # Mock score
            desirability_factors.append(school_score)
            result["analysis"]["school_score"] = school_score
        
        # Calculate overall desirability
        if desirability_factors:
            overall_desirability = sum(desirability_factors) / len(desirability_factors)
            result["analysis"]["desirability_score"] = round(overall_desirability, 2)
        
        return jsonify(result)
        
    except ValueError as e:
        return jsonify({"error": f"Validation error: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@property_bp.route('/crime/<postcode>')
def get_crime_data(postcode: str):
    """Get crime data for a specific postcode."""
    try:
        crime_service = CrimeDataService()
        crime_data = crime_service.get_crime_data(postcode)
        return jsonify(crime_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@property_bp.route('/validate', methods=['POST'])
def validate_property():
    """Validate property data structure."""
    try:
        data = request.get_json()
        property_data = Property(**data)
        return jsonify({
            "valid": True,
            "property": property_data.model_dump()
        })
    except ValueError as e:
        return jsonify({
            "valid": False,
            "errors": str(e)
        }), 400