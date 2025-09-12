"""Yield calculation API endpoints."""

from decimal import Decimal, InvalidOperation
from flask import Blueprint, request, jsonify

from ..core.calculator import YieldCalculator
from ..models.property import Property, RentalIncome, PropertyExpenses

yield_bp = Blueprint('yield', __name__, url_prefix='/api/yield')


@yield_bp.route('/calculate', methods=['POST'])
def calculate_yield():
    """Calculate property yield from provided data."""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        # Extract data
        try:
            annual_rental_income = Decimal(str(data['annual_rental_income']))
        except (ValueError, KeyError, TypeError, InvalidOperation) as e:
            return jsonify({"error": f"Invalid annual_rental_income: {str(e)}"}), 400
            
        try:
            property_value = Decimal(str(data['property_value']))
        except (ValueError, KeyError, TypeError, InvalidOperation) as e:
            return jsonify({"error": f"Invalid property_value: {str(e)}"}), 400
            
        try:
            annual_expenses = Decimal(str(data.get('annual_expenses', 0)))
        except (ValueError, TypeError, InvalidOperation) as e:
            return jsonify({"error": f"Invalid annual_expenses: {str(e)}"}), 400
        
        calculator = YieldCalculator()
        
        # Calculate yields
        gross_yield = calculator.calculate_gross_yield(
            annual_rental_income, property_value
        )
        net_yield = calculator.calculate_net_yield(
            annual_rental_income, property_value, annual_expenses
        )
        
        result = {
            "gross_yield": float(gross_yield),
            "net_yield": float(net_yield),
            "annual_rental_income": float(annual_rental_income),
            "property_value": float(property_value),
            "annual_expenses": float(annual_expenses)
        }
        
        # Calculate void impact if provided
        if 'void_period_days' in data:
            void_days = int(data['void_period_days'])
            void_impact = calculator.calculate_void_impact(
                annual_rental_income, void_days, property_value, annual_expenses
            )
            result['void_analysis'] = {
                key: float(value) if isinstance(value, Decimal) else value
                for key, value in void_impact.items()
            }
        
        return jsonify(result)
        
    except (ValueError, KeyError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@yield_bp.route('/roi', methods=['POST'])
def calculate_roi():
    """Calculate return on investment."""
    try:
        data = request.get_json()
        
        annual_rental_income = Decimal(str(data['annual_rental_income']))
        annual_expenses = Decimal(str(data['annual_expenses']))
        initial_investment = Decimal(str(data['initial_investment']))
        
        calculator = YieldCalculator()
        roi = calculator.calculate_roi(
            annual_rental_income, annual_expenses, initial_investment
        )
        
        return jsonify({
            "roi": float(roi),
            "annual_rental_income": float(annual_rental_income),
            "annual_expenses": float(annual_expenses),
            "initial_investment": float(initial_investment),
            "net_annual_income": float(annual_rental_income - annual_expenses)
        })
        
    except (ValueError, KeyError) as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500


@yield_bp.route('/scenarios', methods=['POST'])
def scenario_analysis():
    """Analyze multiple yield scenarios."""
    try:
        data = request.get_json()
        scenarios = data.get('scenarios', [])
        
        calculator = YieldCalculator()
        results = []
        
        for i, scenario in enumerate(scenarios):
            try:
                annual_rental_income = Decimal(str(scenario['annual_rental_income']))
                property_value = Decimal(str(scenario['property_value']))
                annual_expenses = Decimal(str(scenario.get('annual_expenses', 0)))
                
                gross_yield = calculator.calculate_gross_yield(
                    annual_rental_income, property_value
                )
                net_yield = calculator.calculate_net_yield(
                    annual_rental_income, property_value, annual_expenses
                )
                
                results.append({
                    "scenario": i + 1,
                    "name": scenario.get('name', f'Scenario {i + 1}'),
                    "gross_yield": float(gross_yield),
                    "net_yield": float(net_yield),
                    "annual_rental_income": float(annual_rental_income),
                    "property_value": float(property_value),
                    "annual_expenses": float(annual_expenses)
                })
                
            except (ValueError, KeyError) as e:
                results.append({
                    "scenario": i + 1,
                    "error": f"Invalid data: {str(e)}"
                })
        
        return jsonify({"scenarios": results})
        
    except Exception as e:
        return jsonify({"error": "Internal server error"}), 500