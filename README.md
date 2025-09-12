# Yield Calculator

A comprehensive Python application for property investment analysis, helping investors calculate yields, assess void periods, and analyze properties using UK crime data and tenant desirability factors.

## Features

- **Yield Calculations**: Calculate gross yield, net yield, and ROI for rental properties
- **Void Period Analysis**: Assess the impact of vacancy periods on returns
- **Crime Data Integration**: Analyze local crime statistics using UK police data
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
cd yeild_calculator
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
uv run yeild-calculator --debug
```

#### Production Server
```bash
uv run yeild-calculator --host 0.0.0.0 --port 5000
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

#### Analyze Property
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
    "include_transport_score": true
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
uv run pytest --cov=yeild_calculator --cov-report=html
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

# API URLs
CRIME_API_BASE_URL=https://data.police.uk/api
PROPERTY_API_BASE_URL=https://landregistry.data.gov.uk

# Rate Limiting
RATE_LIMIT_PER_HOUR=1000
```

## Project Structure

```
yeild_calculator/
├── src/yeild_calculator/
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
│   │   └── crime_service.py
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