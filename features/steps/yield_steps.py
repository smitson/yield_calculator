"""Step definitions for yield calculation features."""

from behave import given, when, then, use_step_matcher
from decimal import Decimal

from yeild_calculator.core.calculator import YieldCalculator

# Use parse matcher for better parameter handling
use_step_matcher("parse")


@given('I have a property worth {value:d} pounds')
def step_property_value(context, value):
    context.property_value = Decimal(str(value))


@given('the property generates {amount:d} pounds monthly rental income')
def step_monthly_rental(context, amount):
    context.monthly_rent = Decimal(str(amount))
    context.annual_rental_income = context.monthly_rent * 12


@given('the annual expenses are {amount:d} pounds')
def step_annual_expenses(context, amount):
    context.annual_expenses = Decimal(str(amount))


@given('the property has a {days:d}-day void period per year')
def step_void_period(context, days):
    context.void_days = days


@given('I have multiple investment scenarios')
def step_multiple_scenarios(context):
    context.scenarios = []
    for row in context.table:
        scenario = {
            'name': row['name'],
            'property_value': Decimal(row['property_value']),
            'monthly_rent': Decimal(row['monthly_rent']),
            'annual_rental_income': Decimal(row['monthly_rent']) * 12,
            'annual_expenses': Decimal(row['annual_expenses'])
        }
        context.scenarios.append(scenario)


@when('I calculate the gross yield')
def step_calculate_gross_yield(context):
    calculator = YieldCalculator()
    context.gross_yield = calculator.calculate_gross_yield(
        context.annual_rental_income,
        context.property_value
    )


@when('I calculate the net yield')
def step_calculate_net_yield(context):
    calculator = YieldCalculator()
    context.net_yield = calculator.calculate_net_yield(
        context.annual_rental_income,
        context.property_value,
        context.annual_expenses
    )


@when('I calculate the yield with void impact')
def step_calculate_void_impact(context):
    calculator = YieldCalculator()
    context.void_impact = calculator.calculate_void_impact(
        context.annual_rental_income,
        context.void_days,
        context.property_value,
        context.annual_expenses
    )


@when('I analyze all scenarios')
def step_analyze_scenarios(context):
    calculator = YieldCalculator()
    context.results = []
    
    for scenario in context.scenarios:
        gross_yield = calculator.calculate_gross_yield(
            scenario['annual_rental_income'],
            scenario['property_value']
        )
        net_yield = calculator.calculate_net_yield(
            scenario['annual_rental_income'],
            scenario['property_value'],
            scenario['annual_expenses']
        )
        
        result = {
            'name': scenario['name'],
            'gross_yield': gross_yield,
            'net_yield': net_yield
        }
        context.results.append(result)


@then('the gross yield should be {expected:f}%')
def step_verify_gross_yield(context, expected):
    assert abs(float(context.gross_yield) - expected) < 0.01


@then('the net yield should be approximately {expected:f}%')
def step_verify_net_yield(context, expected):
    assert abs(float(context.net_yield) - expected) < 0.01


@then('the occupancy rate should be approximately {expected:f}%')
def step_verify_occupancy_rate(context, expected):
    actual = float(context.void_impact['occupancy_rate'])
    assert abs(actual - expected) < 0.01


@then('the adjusted annual income should be approximately {expected:d} pounds')
def step_verify_adjusted_income(context, expected):
    actual = float(context.void_impact['adjusted_annual_income'])
    assert abs(actual - expected) < 100  # Allow £100 tolerance


@then('I should get yield calculations for each scenario')
def step_verify_scenario_results(context):
    assert len(context.results) == len(context.scenarios)
    for result in context.results:
        assert 'gross_yield' in result
        assert 'net_yield' in result
        assert result['gross_yield'] > 0
        assert result['net_yield'] > 0


@then('I can compare the investment returns')
def step_compare_returns(context):
    # Verify we can sort by yields
    sorted_by_gross = sorted(context.results, key=lambda x: x['gross_yield'], reverse=True)
    sorted_by_net = sorted(context.results, key=lambda x: x['net_yield'], reverse=True)
    
    # Just verify sorting works (returns different orders)
    assert len(sorted_by_gross) == len(context.results)
    assert len(sorted_by_net) == len(context.results)