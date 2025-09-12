Feature: Property Yield Calculation
    As a property investor
    I want to calculate yield on my investment properties
    So that I can make informed investment decisions

    Scenario: Calculate gross yield for a rental property
        Given I have a property worth 300000 pounds
        And the property generates 2000 pounds monthly rental income
        When I calculate the gross yield
        Then the gross yield should be 8.0%

    Scenario: Calculate net yield accounting for expenses
        Given I have a property worth 300000 pounds
        And the property generates 2000 pounds monthly rental income
        And the annual expenses are 4900 pounds
        When I calculate the net yield
        Then the net yield should be approximately 6.37%

    Scenario: Calculate yield impact of void periods
        Given I have a property worth 300000 pounds
        And the property generates 2000 pounds monthly rental income
        And the annual expenses are 4900 pounds
        And the property has a 30-day void period per year
        When I calculate the yield with void impact
        Then the occupancy rate should be approximately 91.78%
        And the adjusted annual income should be approximately 22027 pounds

    Scenario: Compare multiple investment scenarios
        Given I have multiple investment scenarios:
            | name          | property_value | monthly_rent | annual_expenses |
            | London Flat   | 300000        | 2000         | 4900           |
            | Manchester    | 150000        | 1200         | 2800           |
            | Birmingham    | 180000        | 1300         | 3200           |
        When I analyze all scenarios
        Then I should get yield calculations for each scenario
        And I can compare the investment returns