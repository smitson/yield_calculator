# YieldVision Pro

UK property investment viability platform. Aggregates data from 8 government and commercial APIs into a single scored assessment report.

## Status

**MVP complete.** Landing page, dashboard, API layer, and all 8 data integrations are built and working. 130 tests pass. All code is merged to main. No API keys are configured in production — everything runs on mock data fallbacks until keys are added to `.env`.

### What's done
- Flask app with landing page (`/`) and assessment dashboard (`/app`)
- `POST /api/viability/assess` — main endpoint, returns scored report
- 9 individual data endpoints under `/api/viability/`
- 8 data service integrations (all with graceful mock fallback)
- Weighted scoring algorithm (0-100) with verdict system
- Frontend: marketing landing page, form, full report renderer with score bars, market comparison, risk/opportunity cards, raw data accordions
- GTM plan in `GTM_PLAN.md` with 3-tier pricing

### What's not done
- No authentication / user accounts
- No payment integration (Stripe)
- No usage tracking or rate limiting
- No real API keys configured — all sources return mock data
- No database — stateless, no saved reports

## Architecture

```
src/yield_calculator/
  app.py                  — Flask app factory, frontend routes (/, /app)
  cli.py                  — CLI entry point
  core/
    config.py             — Pydantic BaseSettings, all API keys + URLs
    calculator.py         — Core yield calculation logic
  api/
    viability_api.py      — Blueprint: /api/viability/* (assess + 9 endpoints)
    property_api.py       — Blueprint: /api/property/*
    yield_api.py          — Blueprint: /api/yield/*
    health.py             — Blueprint: /api/health
  data/
    crime_service.py      — Police.uk API (crime stats by postcode)
    flood_service.py      — Environment Agency (flood warnings + stations)
    epc_service.py        — MHCLG EPC Open Data (energy ratings)
    planning_service.py   — DLUHC Planning Data (nearby applications)
    land_registry_service.py — HM Land Registry (price paid data)
    broadband_service.py  — ThinkBroadband/Ofcom (speeds + availability)
    rightmove_service.py  — Rightmove/RapidAPI (listings + market data)
    zoopla_service.py     — Zoopla (rental estimates, already existed)
  models/
    viability.py          — ViabilityRequest, ViabilityScores, ViabilityReport, etc.
    property.py           — Property, Address, YieldResult models
  templates/
    landing.html          — Marketing page (hero, features, pricing, CTA)
    dashboard.html        — Assessment form + report area
    base.html             — Shared layout with Inter font, CSS/JS
  static/
    css/style.css         — Design system (~770 lines)
    js/app.js             — Vanilla JS: form submit, loading animation, report renderer
```

## Key design decisions

**Scoring algorithm** (`viability_api.py:_calculate_viability_score`): Weighted average of 7 individual scores (each 0-10), scaled to 0-100. Weights: yield 25%, crime 15%, flood 15%, price growth 15%, planning 10%, EPC 10%, broadband 5%, market position 5%.

**Verdict thresholds**: strong_buy (80+), buy (65+), hold (50+), caution (35+), avoid (<35).

**Mock fallback pattern**: Every data service returns realistic mock data when its API key is missing or the API call fails. This means the app always works — real API keys upgrade the data quality but aren't required.

## Commands

```bash
uv run python -m flask --app yield_calculator.app run --debug   # Run dev server
uv run pytest tests/ -x -q                                      # Run tests
uv run pytest tests/ --cov                                       # Tests with coverage
```

## API keys (optional, add to .env)

See `.env.example`. All are optional — mock data is returned without them.
- `POLICE_API_BASE_URL` — Police.uk (no key needed, just URL)
- `EPC_API_KEY` — MHCLG EPC register
- `RIGHTMOVE_API_KEY` — Rightmove / RapidAPI
- `BROADBAND_API_KEY` — ThinkBroadband
- `ZOOPLA_API_KEY` — Zoopla
