"""Property data and analysis API endpoints."""

from flask import Blueprint, request, jsonify

from ..data.crime_service import CrimeDataService
from ..data.zoopla_service import ZooplaApiService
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
        
        # Get Zoopla rental estimates if requested
        if data.get('include_rental_estimates', False):
            zoopla_service = ZooplaApiService()
            rental_estimate = zoopla_service.get_rental_estimate(
                postcode=property_data.postcode,
                property_type=property_data.property_type,
                bedrooms=property_data.bedrooms
            )
            result["analysis"]["rental_estimates"] = rental_estimate
            
            # Calculate yield estimates if we have both purchase price and rental estimates
            if property_data.purchase_price:
                yield_estimate = zoopla_service.estimate_yield(
                    purchase_price=property_data.purchase_price,
                    postcode=property_data.postcode,
                    property_type=property_data.property_type,
                    bedrooms=property_data.bedrooms
                )
                result["analysis"]["yield_estimates"] = yield_estimate["yield_estimates"]
        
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


@property_bp.route('/search', methods=['GET'])
def search_properties():
    """Search for properties for sale using Zoopla API."""
    try:
        postcode = request.args.get('postcode')
        if not postcode:
            return jsonify({"error": "Postcode is required"}), 400
            
        radius = float(request.args.get('radius', 0.5))
        property_type = request.args.get('property_type')
        min_price = request.args.get('min_price', type=int)
        max_price = request.args.get('max_price', type=int)
        bedrooms_min = request.args.get('bedrooms_min', type=int)
        page_size = int(request.args.get('page_size', 20))
        
        zoopla_service = ZooplaApiService()
        properties = zoopla_service.search_properties_for_sale(
            postcode=postcode,
            radius=radius,
            property_type=property_type,
            min_price=min_price,
            max_price=max_price,
            bedrooms_min=bedrooms_min,
            page_size=page_size
        )
        
        return jsonify(properties)
        
    except ValueError as e:
        return jsonify({"error": f"Invalid parameter: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@property_bp.route('/rental-estimate', methods=['GET'])
def get_rental_estimate():
    """Get rental estimate for a property."""
    try:
        postcode = request.args.get('postcode')
        if not postcode:
            return jsonify({"error": "Postcode is required"}), 400
            
        property_type = request.args.get('property_type', 'houses')
        bedrooms = request.args.get('bedrooms', type=int)
        
        zoopla_service = ZooplaApiService()
        estimate = zoopla_service.get_rental_estimate(
            postcode=postcode,
            property_type=property_type,
            bedrooms=bedrooms
        )
        
        return jsonify(estimate)
        
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@property_bp.route('/yield-estimate', methods=['POST'])
def estimate_yield():
    """Estimate potential yield for a property based on Zoopla rental data."""
    try:
        data = request.get_json()
        
        purchase_price = data.get('purchase_price')
        postcode = data.get('postcode')
        
        if not purchase_price or not postcode:
            return jsonify({"error": "purchase_price and postcode are required"}), 400
            
        property_type = data.get('property_type', 'houses')
        bedrooms = data.get('bedrooms')
        
        zoopla_service = ZooplaApiService()
        yield_estimate = zoopla_service.estimate_yield(
            purchase_price=purchase_price,
            postcode=postcode,
            property_type=property_type,
            bedrooms=bedrooms
        )
        
        return jsonify(yield_estimate)
        
    except ValueError as e:
        return jsonify({"error": f"Validation error: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@property_bp.route('/details/<listing_id>')
def get_property_details(listing_id: str):
    """Get detailed information about a specific property from Zoopla."""
    try:
        zoopla_service = ZooplaApiService()
        details = zoopla_service.get_property_details(listing_id)
        
        return jsonify(details)
        
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500