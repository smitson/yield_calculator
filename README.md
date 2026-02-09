# Yield Calculator

A comprehensive Python application for property investment analysis, helping investors calculate yields, assess void periods, and analyze properties using UK crime data and tenant desirability factors.

## Features

- **Yield Calculations**: Calculate gross yield, net yield, and ROI for rental properties
- **Void Period Analysis**: Assess the impact of vacancy periods on returns
- **Crime Data Integration**: Analyze local crime statistics using UK police data
- **Zoopla Property Data**: Search properties for sale and get rental estimates using Zoopla API
- **Rental Yield Estimation**: Automatic yield calculation based on market rental estimates
- **Tenant Desirability Scoring**: Evaluate factors that attract tenants
- **Scenario Comparison**: Compare multiple investment opportunities
- **RESTful API**: Well-documented endpoints for all calculations
- **Comprehensive Testing**: Unit tests with pytest and BDD tests with behave

## Installation

### Prerequisites

- Python 3.12 or higher
- UV package manager

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd yield_calculator
```

2. Install dependencies using UV:
```bash
uv sync
```

3. Create environment file:
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. Install development dependencies:
```bash
uv sync --dev
```

## Usage

### Running the Application

#### Development Server
```bash
uv run yield-calculator --debug
```

#### Production Server
```bash
uv run yield-calculator --host 0.0.0.0 --port 5000
```

### API Endpoints

#### Health Checks
- `GET /health/` - Basic health check
- `GET /health/ready` - Readiness check

#### Yield Calculations
- `POST /api/yield/calculate` - Calculate property yields
- `POST /api/yield/roi` - Calculate return on investment
- `POST /api/yield/scenarios` - Analyze multiple scenarios

#### Property Analysis
- `POST /api/property/analyze` - Comprehensive property analysis
- `GET /api/property/crime/<postcode>` - Get crime data for postcode
- `POST /api/property/validate` - Validate property data
- `GET /api/property/search` - Search properties for sale via Zoopla API
- `GET /api/property/rental-estimate` - Get rental estimates for area
- `POST /api/property/yield-estimate` - Estimate yields based on rental data
- `GET /api/property/details/<listing_id>` - Get detailed property information

### Example API Usage

#### Calculate Yield
```bash
curl -X POST http://localhost:5000/api/yield/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "annual_rental_income": 24000,
    "property_value": 300000,
    "annual_expenses": 4900,
    "void_period_days": 30
  }'
```

#### Analyze Property with Zoopla Data
```bash
curl -X POST http://localhost:5000/api/property/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "property": {
      "address": "123 Example Street, London",
      "postcode": "SW1A 1AA",
      "property_type": "flat",
      "bedrooms": 2,
      "purchase_price": 300000
    },
    "include_crime_data": true,
    "include_rental_estimates": true,
    "include_transport_score": true
  }'
```

#### Search Properties for Sale
```bash
curl -X GET "http://localhost:5000/api/property/search?postcode=SW1A%201AA&radius=0.5&bedrooms_min=2"
```

#### Get Rental Estimates
```bash
curl -X GET "http://localhost:5000/api/property/rental-estimate?postcode=SW1A%201AA&bedrooms=2&property_type=houses"
```

#### Estimate Property Yield
```bash
curl -X POST http://localhost:5000/api/property/yield-estimate \
  -H "Content-Type: application/json" \
  -d '{
    "purchase_price": 350000,
    "postcode": "SW1A 1AA",
    "property_type": "houses",
    "bedrooms": 2
  }'
```

## Development

### Running Tests

#### Unit Tests with pytest
```bash
uv run pytest
```

#### With coverage
```bash
uv run pytest --cov=yield_calculator --cov-report=html
```

#### BDD Tests with behave
```bash
uv run behave
```

### Code Quality

#### Linting
```bash
uv run ruff check .
uv run ruff format .
```

#### Type Checking
```bash
uv run mypy src/
```

#### Pre-commit Hooks
```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

## Configuration

The application uses environment variables for configuration:

```env
# API Keys
CRIME_API_KEY=your_crime_api_key
PROPERTY_API_KEY=your_property_api_key
ZOOPLA_API_KEY=your_zoopla_api_key

# API URLs
CRIME_API_BASE_URL=https://data.police.uk/api
PROPERTY_API_BASE_URL=https://landregistry.data.gov.uk
ZOOPLA_API_BASE_URL=https://api.zoopla.co.uk/api/v1

# Rate Limiting
RATE_LIMIT_PER_HOUR=1000
```

### Zoopla API Integration

The application integrates with the Zoopla API to provide real-time property data and rental estimates. Key features include:

- **Property Search**: Find properties for sale in specific areas
- **Rental Estimates**: Get market rental estimates for property types and locations
- **Yield Calculation**: Automatically calculate potential yields based on purchase price and rental estimates
- **Fallback Data**: Mock data is provided when API keys are not configured for development/testing

To use the Zoopla integration:
1. Sign up for a Zoopla API account at https://developer.zoopla.co.uk/
2. Get your API key
3. Set the `ZOOPLA_API_KEY` environment variable
4. The application will automatically use real data instead of mock data

## Project Structure

```
yield_calculator/
├── src/yield_calculator/
│   ├── __init__.py
│   ├── app.py              # Flask application factory
│   ├── cli.py              # Command-line interface
│   ├── api/                # API endpoints
│   │   ├── __init__.py
│   │   ├── health.py
│   │   ├── yield_api.py
│   │   └── property_api.py
│   ├── core/               # Core business logic
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── calculator.py
│   ├── data/               # External data services
│   │   ├── __init__.py
│   │   ├── crime_service.py
│   │   └── zoopla_service.py
│   └── models/             # Data models
│       ├── __init__.py
│       └── property.py
├── tests/                  # Unit tests
├── features/               # BDD tests
├── docs/                   # Documentation
├── pyproject.toml          # Project configuration
└── README.md
```

## API Documentation

### Yield Calculation Models

#### Calculate Yield Request
```json
{
  "annual_rental_income": 24000,
  "property_value": 300000,
  "annual_expenses": 4900,
  "void_period_days": 30
}
```

#### Calculate Yield Response
```json
{
  "gross_yield": 8.0,
  "net_yield": 6.37,
  "annual_rental_income": 24000.0,
  "property_value": 300000.0,
  "annual_expenses": 4900.0,
  "void_analysis": {
    "occupancy_rate": 91.78,
    "adjusted_annual_income": 22027.0,
    "gross_yield_with_voids": 7.34,
    "net_yield_with_voids": 5.84,
    "income_loss": 1973.0
  }
}
```

### Property Analysis Models

#### Property Model
```json
{
  "address": "123 Example Street, London",
  "postcode": "SW1A 1AA",
  "property_type": "flat",
  "bedrooms": 2,
  "purchase_price": 300000,
  "current_value": 320000
}
```

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-feature`
3. Make your changes
4. Run tests: `uv run pytest && uv run behave`
5. Commit your changes: `git commit -am 'Add new feature'`
6. Push to the branch: `git push origin feature/new-feature`
7. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue on GitHub or contact the development team.