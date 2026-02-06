"""Property viability assessment API endpoints.

Aggregates data from multiple UK public-sector and commercial APIs to
produce a single viability report that helps a property speculator decide
whether a project is viable.
"""

from decimal import Decimal
from flask import Blueprint, request, jsonify

from ..data.crime_service import CrimeDataService
from ..data.zoopla_service import ZooplaApiService
from ..data.rightmove_service import RightmoveService
from ..data.epc_service import EPCService
from ..data.flood_service import FloodRiskService
from ..data.planning_service import PlanningService
from ..data.land_registry_service import LandRegistryService
from ..data.broadband_service import BroadbandService
from ..models.viability import (
    ViabilityRequest,
    ViabilityReport,
    ViabilityScores,
    MarketComparison,
    ViabilityRisk,
    ViabilityOpportunity,
)

viability_bp = Blueprint("viability", __name__, url_prefix="/api/viability")


# ---------------------------------------------------------------------------
# Main viability assessment endpoint
# ---------------------------------------------------------------------------


@viability_bp.route("/assess", methods=["POST"])
def assess_viability():
    """Run a full viability assessment for a property.

    Expects JSON body matching ViabilityRequest.
    Returns a ViabilityReport with scores, risks, opportunities and raw data.
    """
    try:
        data = request.get_json()
        req = ViabilityRequest(**data)

        # Gather data from all sources
        crime = _fetch_crime(req.postcode)
        flood = _fetch_flood(req.postcode)
        epc = _fetch_epc(req.postcode)
        planning = _fetch_planning(req.postcode)
        broadband = _fetch_broadband(req.postcode)
        land_reg = _fetch_land_registry(req.postcode)
        rightmove = _fetch_rightmove(req)
        zoopla = _fetch_zoopla(req)

        # Build scores
        scores = _build_scores(
            crime, flood, epc, planning, broadband, land_reg, zoopla, req
        )

        # Build market comparison
        market = _build_market_comparison(
            rightmove, zoopla, land_reg, req
        )

        # Identify risks and opportunities
        risks = _identify_risks(
            scores, crime, flood, epc, planning, broadband
        )
        opportunities = _identify_opportunities(
            scores, epc, planning, broadband, market
        )

        # Calculate overall viability score and verdict
        viability_score = _calculate_viability_score(scores, market)
        verdict = _determine_verdict(viability_score)
        summary = _build_summary(verdict, viability_score, risks, opportunities)

        report = ViabilityReport(
            postcode=req.postcode,
            purchase_price=req.purchase_price,
            property_type=req.property_type,
            bedrooms=req.bedrooms,
            viability_score=viability_score,
            verdict=verdict,
            summary=summary,
            scores=scores,
            market_comparison=market,
            risks=risks,
            opportunities=opportunities,
            crime_data=crime,
            flood_data=flood,
            epc_data=epc,
            planning_data=planning,
            broadband_data=broadband,
            land_registry_data=land_reg,
            rightmove_data=rightmove,
            zoopla_data=zoopla,
        )

        return jsonify(report.model_dump(mode="json"))

    except ValueError as e:
        return jsonify({"error": f"Validation error: {str(e)}"}), 400
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


# ---------------------------------------------------------------------------
# Individual data endpoints
# ---------------------------------------------------------------------------


@viability_bp.route("/flood-risk/<postcode>")
def flood_risk(postcode: str):
    """Get flood risk data for a postcode."""
    try:
        data = _fetch_flood(postcode)
        return jsonify(data)
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/epc/<postcode>")
def epc_data(postcode: str):
    """Get EPC energy performance data for a postcode."""
    try:
        data = _fetch_epc(postcode)
        return jsonify(data)
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/planning/<postcode>")
def planning_data(postcode: str):
    """Get planning application data for a postcode."""
    try:
        data = _fetch_planning(postcode)
        return jsonify(data)
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/land-registry/<postcode>")
def land_registry_data(postcode: str):
    """Get Land Registry price paid data for a postcode."""
    try:
        data = _fetch_land_registry(postcode)
        return jsonify(data)
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/broadband/<postcode>")
def broadband_data(postcode: str):
    """Get broadband availability data for a postcode."""
    try:
        data = _fetch_broadband(postcode)
        return jsonify(data)
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/rightmove/search")
def rightmove_search():
    """Search Rightmove for property listings."""
    try:
        postcode = request.args.get("postcode")
        if not postcode:
            return jsonify({"error": "Postcode is required"}), 400

        listing_type = request.args.get("listing_type", "sale")
        bedrooms_min = request.args.get("bedrooms_min", type=int)

        service = RightmoveService()
        result = service.search_properties(
            postcode=postcode,
            listing_type=listing_type,
            bedrooms_min=bedrooms_min,
        )
        return jsonify(result)

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/rightmove/details/<property_id>")
def rightmove_details(property_id: str):
    """Get Rightmove property details."""
    try:
        service = RightmoveService()
        result = service.get_property_details(property_id)
        return jsonify(result)
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@viability_bp.route("/market-comparison/<postcode>")
def market_comparison(postcode: str):
    """Get combined Rightmove + Zoopla + Land Registry market comparison."""
    try:
        bedrooms = request.args.get("bedrooms", type=int)
        property_type = request.args.get("property_type")

        rm_service = RightmoveService()
        rm_comparison = rm_service.get_market_comparison(
            postcode=postcode,
            bedrooms=bedrooms,
            property_type=property_type,
        )

        zoopla_service = ZooplaApiService()
        zoopla_rental = zoopla_service.get_rental_estimate(
            postcode=postcode,
            property_type=property_type or "houses",
            bedrooms=bedrooms,
        )

        lr_service = LandRegistryService()
        lr_prices = lr_service.get_average_prices(postcode)

        return jsonify(
            {
                "postcode": postcode,
                "rightmove": rm_comparison,
                "zoopla_rental_estimate": zoopla_rental,
                "land_registry_prices": lr_prices,
            }
        )

    except Exception:
        return jsonify({"error": "Internal server error"}), 500


# ---------------------------------------------------------------------------
# Private helpers – data fetching
# ---------------------------------------------------------------------------


def _fetch_crime(postcode: str) -> dict:
    return CrimeDataService().get_crime_data(postcode)


def _fetch_flood(postcode: str) -> dict:
    return FloodRiskService().get_flood_risk(postcode)


def _fetch_epc(postcode: str) -> dict:
    return EPCService().get_epc_by_postcode(postcode)


def _fetch_planning(postcode: str) -> dict:
    return PlanningService().get_planning_data(postcode)


def _fetch_broadband(postcode: str) -> dict:
    return BroadbandService().get_broadband_data(postcode)


def _fetch_land_registry(postcode: str) -> dict:
    return LandRegistryService().get_price_paid_data(postcode)


def _fetch_rightmove(req: ViabilityRequest) -> dict:
    service = RightmoveService()
    return service.get_market_comparison(
        postcode=req.postcode,
        bedrooms=req.bedrooms,
        property_type=req.property_type,
    )


def _fetch_zoopla(req: ViabilityRequest) -> dict:
    service = ZooplaApiService()
    return service.estimate_yield(
        purchase_price=req.purchase_price,
        postcode=req.postcode,
        property_type=req.property_type,
        bedrooms=req.bedrooms,
    )


# ---------------------------------------------------------------------------
# Private helpers – scoring
# ---------------------------------------------------------------------------


def _build_scores(
    crime: dict,
    flood: dict,
    epc: dict,
    planning: dict,
    broadband: dict,
    land_reg: dict,
    zoopla: dict,
    req: ViabilityRequest,
) -> ViabilityScores:
    """Assemble individual scores from each data source."""
    # Crime: invert so lower crime_score = better viability
    crime_raw = crime.get("crime_score", 5)
    crime_viability = round(10 - crime_raw, 1)

    # Flood: invert so lower flood risk = better viability
    flood_raw = flood.get("flood_risk_score", 2)
    flood_viability = round(10 - flood_raw, 1)

    # EPC: already 0-10 where higher = better
    epc_raw = epc.get("epc_score", 5)

    # Broadband: already 0-10 where higher = better
    bb_raw = broadband.get("broadband_score", 5)

    # Planning: activity_score — moderate is best (5-7)
    planning_raw = planning.get("development_activity_score", 5)

    # Price growth: from land registry
    market = land_reg.get("market_analysis", {})
    growth_raw = market.get("price_growth_score", 5)

    # Yield score from Zoopla estimate
    yield_est = zoopla.get("yield_estimates", {})
    avg_yield = float(yield_est.get("gross_yield_average", 0))
    # Map: <3% = 2, 3-5% = 5, 5-7% = 7, 7-10% = 9, >10% = 10
    if avg_yield >= 10:
        yield_score = 10.0
    elif avg_yield >= 7:
        yield_score = 9.0
    elif avg_yield >= 5:
        yield_score = 7.0
    elif avg_yield >= 3:
        yield_score = 5.0
    else:
        yield_score = 2.0

    return ViabilityScores(
        crime_score=crime_viability,
        flood_risk_score=flood_viability,
        epc_score=round(epc_raw, 1),
        broadband_score=round(bb_raw, 1),
        planning_activity_score=round(planning_raw, 1),
        price_growth_score=round(growth_raw, 1),
        yield_score=yield_score,
    )


def _build_market_comparison(
    rightmove: dict,
    zoopla: dict,
    land_reg: dict,
    req: ViabilityRequest,
) -> MarketComparison:
    """Build market comparison from Rightmove, Zoopla and Land Registry."""
    rm_avg_sale = rightmove.get("average_sale_price", 0)
    rm_avg_rent = rightmove.get("average_monthly_rent", 0)
    rm_yield = rightmove.get("indicative_gross_yield", 0)

    zoopla_yield_est = zoopla.get("yield_estimates", {})
    zoopla_yield = float(zoopla_yield_est.get("gross_yield_average", 0))

    lr_analysis = land_reg.get("market_analysis", {})
    lr_avg = lr_analysis.get("average_price", 0)

    # Determine if purchase price is above/below market
    reference_price = lr_avg or rm_avg_sale
    if reference_price > 0:
        ratio = float(req.purchase_price) / reference_price
        if ratio > 1.1:
            price_vs = "above_market"
        elif ratio < 0.9:
            price_vs = "below_market"
        else:
            price_vs = "at_market"
    else:
        price_vs = None

    return MarketComparison(
        average_sale_price=rm_avg_sale or None,
        average_monthly_rent=rm_avg_rent or None,
        rightmove_yield_estimate=rm_yield or None,
        zoopla_yield_estimate=zoopla_yield or None,
        land_registry_avg_price=lr_avg or None,
        price_vs_market=price_vs,
    )


# ---------------------------------------------------------------------------
# Private helpers – risks & opportunities
# ---------------------------------------------------------------------------


def _identify_risks(
    scores: ViabilityScores,
    crime: dict,
    flood: dict,
    epc: dict,
    planning: dict,
    broadband: dict,
) -> list[ViabilityRisk]:
    """Identify risk factors from the data."""
    risks: list[ViabilityRisk] = []

    if scores.crime_score is not None and scores.crime_score < 5:
        risks.append(
            ViabilityRisk(
                category="crime",
                severity="high" if scores.crime_score < 3 else "medium",
                description=f"Area has elevated crime levels "
                f"(score {round(10 - scores.crime_score, 1)}/10). "
                f"This may deter tenants and depress rental values.",
                data_source="UK Police API",
            )
        )

    if scores.flood_risk_score is not None and scores.flood_risk_score < 5:
        risks.append(
            ViabilityRisk(
                category="flood",
                severity="high" if scores.flood_risk_score < 3 else "medium",
                description=flood.get(
                    "flood_risk_description",
                    "Elevated flood risk in this area.",
                ),
                data_source="Environment Agency",
            )
        )

    if scores.epc_score is not None and scores.epc_score < 4:
        risks.append(
            ViabilityRisk(
                category="energy_efficiency",
                severity="medium",
                description=f"Low average EPC rating in the area "
                f"(score {scores.epc_score}/10). "
                f"Properties may need energy upgrades to meet MEES regulations.",
                data_source="MHCLG EPC API",
            )
        )

    if scores.broadband_score is not None and scores.broadband_score < 4:
        risks.append(
            ViabilityRisk(
                category="broadband",
                severity="medium",
                description="Poor broadband availability. "
                "This reduces desirability for tenants, especially remote workers.",
                data_source="ThinkBroadband / Ofcom",
            )
        )

    if scores.yield_score is not None and scores.yield_score < 4:
        risks.append(
            ViabilityRisk(
                category="yield",
                severity="high",
                description="Estimated gross yield is below 3%, "
                "which may not cover costs and provide adequate return.",
                data_source="Zoopla / Rightmove",
            )
        )

    return risks


def _identify_opportunities(
    scores: ViabilityScores,
    epc: dict,
    planning: dict,
    broadband: dict,
    market: MarketComparison,
) -> list[ViabilityOpportunity]:
    """Identify positive factors from the data."""
    opps: list[ViabilityOpportunity] = []

    if market.price_vs_market == "below_market":
        opps.append(
            ViabilityOpportunity(
                category="price",
                impact="high",
                description="Purchase price is below the local market average. "
                "Potential for immediate equity uplift.",
                data_source="HM Land Registry / Rightmove",
            )
        )

    if scores.yield_score is not None and scores.yield_score >= 7:
        opps.append(
            ViabilityOpportunity(
                category="yield",
                impact="high",
                description="Strong gross yield potential (5%+). "
                "Good cash-flow opportunity.",
                data_source="Zoopla / Rightmove",
            )
        )

    if scores.epc_score is not None and scores.epc_score < 5:
        # Poor EPC can be an opportunity for value-add
        opps.append(
            ViabilityOpportunity(
                category="value_add",
                impact="medium",
                description="Low EPC rating suggests scope for energy efficiency "
                "improvements that could increase value and reduce running costs.",
                data_source="MHCLG EPC API",
            )
        )

    if scores.planning_activity_score is not None and scores.planning_activity_score >= 6:
        opps.append(
            ViabilityOpportunity(
                category="regeneration",
                impact="medium",
                description="Active development and planning activity in the area. "
                "This may indicate regeneration and future price growth.",
                data_source="Planning Data (DLUHC)",
            )
        )

    if scores.broadband_score is not None and scores.broadband_score >= 8:
        opps.append(
            ViabilityOpportunity(
                category="connectivity",
                impact="low",
                description="Excellent broadband connectivity. "
                "Attractive to remote workers and young professionals.",
                data_source="ThinkBroadband / Ofcom",
            )
        )

    if scores.crime_score is not None and scores.crime_score >= 8:
        opps.append(
            ViabilityOpportunity(
                category="safety",
                impact="medium",
                description="Very low crime area. "
                "Strong tenant demand and retention likely.",
                data_source="UK Police API",
            )
        )

    if scores.price_growth_score is not None and scores.price_growth_score >= 7:
        opps.append(
            ViabilityOpportunity(
                category="capital_growth",
                impact="high",
                description="Strong recent price growth trend. "
                "Good potential for capital appreciation.",
                data_source="HM Land Registry",
            )
        )

    return opps


# ---------------------------------------------------------------------------
# Private helpers – overall scoring
# ---------------------------------------------------------------------------


def _calculate_viability_score(
    scores: ViabilityScores,
    market: MarketComparison,
) -> float:
    """Calculate an overall viability score (0-100).

    Weighted combination of individual scores.
    """
    weights = {
        "yield": 25,
        "crime": 15,
        "flood": 15,
        "epc": 10,
        "broadband": 5,
        "planning": 10,
        "price_growth": 15,
        "market_position": 5,
    }

    total = 0.0
    weight_sum = 0

    if scores.yield_score is not None:
        total += scores.yield_score * weights["yield"]
        weight_sum += weights["yield"]

    if scores.crime_score is not None:
        total += scores.crime_score * weights["crime"]
        weight_sum += weights["crime"]

    if scores.flood_risk_score is not None:
        total += scores.flood_risk_score * weights["flood"]
        weight_sum += weights["flood"]

    if scores.epc_score is not None:
        total += scores.epc_score * weights["epc"]
        weight_sum += weights["epc"]

    if scores.broadband_score is not None:
        total += scores.broadband_score * weights["broadband"]
        weight_sum += weights["broadband"]

    if scores.planning_activity_score is not None:
        total += scores.planning_activity_score * weights["planning"]
        weight_sum += weights["planning"]

    if scores.price_growth_score is not None:
        total += scores.price_growth_score * weights["price_growth"]
        weight_sum += weights["price_growth"]

    # Market position bonus
    if market.price_vs_market == "below_market":
        total += 10 * weights["market_position"]
    elif market.price_vs_market == "at_market":
        total += 5 * weights["market_position"]
    else:
        total += 2 * weights["market_position"]
    weight_sum += weights["market_position"]

    if weight_sum == 0:
        return 50.0

    # Normalise to 0-100
    return round((total / weight_sum) * 10, 1)


def _determine_verdict(score: float) -> str:
    """Determine a verdict label from the viability score."""
    if score >= 80:
        return "strong_buy"
    elif score >= 65:
        return "buy"
    elif score >= 50:
        return "hold"
    elif score >= 35:
        return "caution"
    else:
        return "avoid"


def _build_summary(
    verdict: str,
    score: float,
    risks: list[ViabilityRisk],
    opportunities: list[ViabilityOpportunity],
) -> str:
    """Build a human-readable summary."""
    verdict_labels = {
        "strong_buy": "This property scores very well across all indicators "
        "and represents a strong investment opportunity.",
        "buy": "This property shows good fundamentals and is likely "
        "a worthwhile investment.",
        "hold": "This property has a mixed profile. Further due diligence "
        "is recommended before committing.",
        "caution": "Several risk factors have been identified. "
        "Proceed with caution and investigate further.",
        "avoid": "Significant risks outweigh the potential rewards. "
        "This project may not be viable.",
    }

    high_risks = [r for r in risks if r.severity == "high"]
    high_opps = [o for o in opportunities if o.impact == "high"]

    parts = [f"Viability Score: {score}/100. {verdict_labels.get(verdict, '')}"]

    if high_risks:
        risk_cats = ", ".join(r.category for r in high_risks)
        parts.append(f"Key risks: {risk_cats}.")

    if high_opps:
        opp_cats = ", ".join(o.category for o in high_opps)
        parts.append(f"Key opportunities: {opp_cats}.")

    return " ".join(parts)
