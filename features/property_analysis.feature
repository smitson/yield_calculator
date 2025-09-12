Feature: Property Analysis with External Data
    As a property investor
    I want to analyze properties using crime data and desirability factors
    So that I can assess tenant demand and rental potential

    Scenario: Analyze property with crime data
        Given I have a property at postcode "SW1A 1AA"
        When I request property analysis with crime data
        Then I should receive crime statistics for the area
        And the response should include a crime score

    Scenario: Validate property data
        Given I have property details:
            | field          | value                    |
            | address        | 123 Test Street, London  |
            | postcode       | SW1A 1AA                 |
            | property_type  | flat                     |
            | bedrooms       | 2                        |
            | purchase_price | 300000                   |
        When I validate the property data
        Then the property data should be valid
        And I should receive confirmation of valid postcode format

    Scenario: Handle invalid property data
        Given I have invalid property details with postcode "INVALID"
        When I validate the property data
        Then the validation should fail
        And I should receive an error message about invalid postcode