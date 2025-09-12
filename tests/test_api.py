"""Tests for API endpoints."""

import json
from decimal import Decimal


class TestHealthAPI:
    """Test cases for health check endpoints."""
    
    def test_health_check(self, client):
        """Test basic health check."""
        response = client.get('/health/')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'yield-calculator'
        assert data['version'] == '0.1.0'
    
    def test_readiness_check(self, client):
        """Test readiness check."""
        response = client.get('/health/ready')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'ready'
        assert 'checks' in data


class TestYieldAPI:
    """Test cases for yield calculation endpoints."""
    
    def test_calculate_yield(self, client):
        """Test yield calculation endpoint."""
        payload = {
            "annual_rental_income": 24000,
            "property_value": 300000,
            "annual_expenses": 4900
        }
        
        response = client.post(
            '/api/yield/calculate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'gross_yield' in data
        assert 'net_yield' in data
        assert abs(data['gross_yield'] - 8.0) < 0.01
        assert abs(data['net_yield'] - 6.37) < 0.01
    
    def test_calculate_yield_with_voids(self, client):
        """Test yield calculation with void periods."""
        payload = {
            "annual_rental_income": 24000,
            "property_value": 300000,
            "annual_expenses": 4900,
            "void_period_days": 30
        }
        
        response = client.post(
            '/api/yield/calculate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'void_analysis' in data
        assert 'occupancy_rate' in data['void_analysis']
        assert 'adjusted_annual_income' in data['void_analysis']
    
    def test_calculate_yield_invalid_data(self, client):
        """Test yield calculation with invalid data."""
        payload = {
            "annual_rental_income": "invalid",
            "property_value": 300000
        }
        
        response = client.post(
            '/api/yield/calculate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_calculate_roi(self, client):
        """Test ROI calculation endpoint."""
        payload = {
            "annual_rental_income": 24000,
            "annual_expenses": 4900,
            "initial_investment": 75000
        }
        
        response = client.post(
            '/api/yield/roi',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'roi' in data
        assert abs(data['roi'] - 25.47) < 0.01
    
    def test_scenario_analysis(self, client):
        """Test scenario analysis endpoint."""
        payload = {
            "scenarios": [
                {
                    "name": "Scenario 1",
                    "annual_rental_income": 24000,
                    "property_value": 300000,
                    "annual_expenses": 4900
                },
                {
                    "name": "Scenario 2",
                    "annual_rental_income": 26000,
                    "property_value": 320000,
                    "annual_expenses": 5200
                }
            ]
        }
        
        response = client.post(
            '/api/yield/scenarios',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'scenarios' in data
        assert len(data['scenarios']) == 2
        
        for scenario in data['scenarios']:
            assert 'gross_yield' in scenario
            assert 'net_yield' in scenario
            assert 'name' in scenario


class TestPropertyAPI:
    """Test cases for property analysis endpoints."""
    
    def test_analyze_property(self, client):
        """Test property analysis endpoint."""
        payload = {
            "property": {
                "address": "123 Test Street, London",
                "postcode": "SW1A 1AA",
                "property_type": "flat",
                "bedrooms": 2,
                "purchase_price": 300000
            },
            "include_crime_data": True,
            "include_transport_score": True
        }
        
        response = client.post(
            '/api/property/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'property' in data
        assert 'analysis' in data
        assert data['property']['postcode'] == 'SW1A 1AA'
    
    def test_get_crime_data(self, client):
        """Test crime data endpoint."""
        response = client.get('/api/property/crime/SW1A1AA')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'postcode' in data or 'crime_count' in data
    
    def test_validate_property(self, client):
        """Test property validation endpoint."""
        payload = {
            "address": "123 Test Street, London",
            "postcode": "SW1A 1AA",
            "property_type": "flat",
            "bedrooms": 2,
            "purchase_price": 300000
        }
        
        response = client.post(
            '/api/property/validate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert data['valid'] is True
        assert 'property' in data
    
    def test_validate_property_invalid(self, client):
        """Test property validation with invalid data."""
        payload = {
            "address": "123 Test Street, London",
            "postcode": "INVALID",
            "property_type": "flat",
            "bedrooms": 2,
            "purchase_price": 300000
        }
        
        response = client.post(
            '/api/property/validate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        
        assert data['valid'] is False
        assert 'errors' in data

    def test_search_properties(self, client):
        """Test property search endpoint."""
        response = client.get('/api/property/search?postcode=SW1A%201AA&radius=0.5')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'properties' in data
        assert 'total_results' in data
        assert 'postcode' in data
        assert data['postcode'] == 'SW1A 1AA'
        assert isinstance(data['properties'], list)

    def test_search_properties_missing_postcode(self, client):
        """Test property search without postcode."""
        response = client.get('/api/property/search')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_rental_estimate(self, client):
        """Test rental estimate endpoint."""
        response = client.get('/api/property/rental-estimate?postcode=SW1A%201AA&bedrooms=2')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'monthly_rent_low' in data
        assert 'monthly_rent_high' in data
        assert 'monthly_rent_average' in data
        assert 'postcode' in data
        assert data['postcode'] == 'SW1A 1AA'
        assert data['bedrooms'] == 2

    def test_get_rental_estimate_missing_postcode(self, client):
        """Test rental estimate without postcode."""
        response = client.get('/api/property/rental-estimate')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_estimate_yield(self, client):
        """Test yield estimation endpoint."""
        payload = {
            "purchase_price": 350000,
            "postcode": "SW1A 1AA",
            "property_type": "houses",
            "bedrooms": 2
        }
        
        response = client.post(
            '/api/property/yield-estimate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'purchase_price' in data
        assert 'rental_estimates' in data
        assert 'yield_estimates' in data
        assert 'annual_income_estimates' in data
        
        # Check yield calculations
        yield_est = data['yield_estimates']
        assert 'gross_yield_low' in yield_est
        assert 'gross_yield_high' in yield_est
        assert 'gross_yield_average' in yield_est

    def test_estimate_yield_missing_data(self, client):
        """Test yield estimation with missing required data."""
        payload = {
            "purchase_price": 350000
            # Missing postcode
        }
        
        response = client.post(
            '/api/property/yield-estimate',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_property_details(self, client):
        """Test property details endpoint."""
        response = client.get('/api/property/details/12345678')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'listing_id' in data
        assert data['listing_id'] == '12345678'
        assert 'price' in data
        assert 'address' in data
        assert 'postcode' in data

    def test_analyze_property_with_rental_estimates(self, client):
        """Test property analysis with rental estimates enabled."""
        payload = {
            "property": {
                "address": "123 Example Street, London",
                "postcode": "SW1A 1AA",
                "property_type": "flat",
                "bedrooms": 2,
                "purchase_price": 300000
            },
            "include_crime_data": True,
            "include_rental_estimates": True,
            "include_transport_score": True
        }
        
        response = client.post(
            '/api/property/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        assert 'property' in data
        assert 'analysis' in data
        analysis = data['analysis']
        
        # Should include all requested data
        assert 'crime' in analysis
        assert 'rental_estimates' in analysis
        assert 'yield_estimates' in analysis
        assert 'transport_score' in analysis
        
        # Check rental estimates structure
        rental_est = analysis['rental_estimates']
        assert 'monthly_rent_low' in rental_est
        assert 'monthly_rent_high' in rental_est
        assert 'monthly_rent_average' in rental_est
        
        # Check yield estimates structure
        yield_est = analysis['yield_estimates']
        assert 'gross_yield_low' in yield_est
        assert 'gross_yield_high' in yield_est
        assert 'gross_yield_average' in yield_est