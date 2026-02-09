"""Step definitions for property analysis features."""

import json
from behave import given, when, then

from yield_calculator.app import create_app
from yield_calculator.models.property import Property


@given('I have a property at postcode "{postcode}"')
def step_property_postcode(context, postcode):
    context.postcode = postcode


@given('I have property details')
def step_property_details(context):
    context.property_data = {}
    for row in context.table:
        field = row['field']
        value = row['value']
        
        # Convert numeric values
        if field in ['bedrooms', 'purchase_price']:
            value = int(value) if field == 'bedrooms' else int(value)
        
        context.property_data[field] = value


@given('I have invalid property details with postcode "{postcode}"')
def step_invalid_property_details(context, postcode):
    context.property_data = {
        'address': '123 Test Street, London',
        'postcode': postcode,
        'property_type': 'flat',
        'bedrooms': 2,
        'purchase_price': 300000
    }


@when('I request property analysis with crime data')
def step_request_property_analysis(context):
    app = create_app()
    
    with app.test_client() as client:
        payload = {
            'property': {
                'address': '123 Test Street, London',
                'postcode': context.postcode,
                'property_type': 'flat',
                'bedrooms': 2,
                'purchase_price': 300000
            },
            'include_crime_data': True
        }
        
        response = client.post(
            '/api/property/analyze',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        context.response = response
        context.response_data = json.loads(response.data)


@when('I validate the property data')
def step_validate_property_data(context):
    app = create_app()
    
    with app.test_client() as client:
        response = client.post(
            '/api/property/validate',
            data=json.dumps(context.property_data),
            content_type='application/json'
        )
        
        context.response = response
        context.response_data = json.loads(response.data)


@then('I should receive crime statistics for the area')
def step_verify_crime_statistics(context):
    assert context.response.status_code == 200
    assert 'analysis' in context.response_data


@then('the response should include a crime score')
def step_verify_crime_score(context):
    # Crime data might be in analysis section or mock data
    analysis = context.response_data.get('analysis', {})
    crime_data = analysis.get('crime', {})
    
    # Should have some crime-related data
    assert 'crime_count' in crime_data or 'crime_score' in crime_data


@then('the property data should be valid')
def step_verify_valid_property(context):
    assert context.response.status_code == 200
    assert context.response_data['valid'] is True


@then('I should receive confirmation of valid postcode format')
def step_verify_postcode_format(context):
    property_data = context.response_data['property']
    assert 'postcode' in property_data
    # Postcode should be uppercase
    assert property_data['postcode'].isupper()


@then('the validation should fail')
def step_verify_validation_failure(context):
    assert context.response.status_code == 400
    assert context.response_data['valid'] is False


@then('I should receive an error message about invalid postcode')
def step_verify_postcode_error(context):
    assert 'errors' in context.response_data
    error_message = context.response_data['errors'].lower()
    assert 'postcode' in error_message or 'invalid' in error_message


@then('the property data should be valid')
def step_verify_valid_property_data(context):
    assert context.response.status_code == 200
    assert context.response_data['valid'] is True


@then('I should receive confirmation of valid postcode format')
def step_verify_valid_postcode_format(context):
    property_data = context.response_data['property']
    assert 'postcode' in property_data
    # Postcode should be uppercase
    assert property_data['postcode'].isupper()