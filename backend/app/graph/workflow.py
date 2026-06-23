"""
Workflow Module
Uses the Orchestrator Agent to control the pipeline.
Falls back to linear execution if orchestrator itself fails.
"""

from app.agents.orchestrator_agent import orchestrator


def run_workflow(state: dict) -> dict:
    """
    Main workflow entry point.
    Uses orchestrator for intelligent pipeline execution.
    Falls back to basic linear execution if orchestrator fails.
    """
    try:
        return orchestrator.run(state)
    except Exception as e:
        print(f"[WORKFLOW] Orchestrator failed critically: {e}")
        print("[WORKFLOW] Falling back to basic linear execution...")
        return _linear_fallback(state)


def _linear_fallback(state: dict) -> dict:
    """
    Emergency fallback — basic linear execution without orchestration.
    Used only if the orchestrator itself crashes.
    """
    from app.agents.requirement_agent import requirement_agent
    from app.agents.search_agent import search_agent
    from app.agents.infrastructure_agent import infrastructure_agent
    from app.agents.maps_agent import maps_agent
    from app.agents.growth_corridor_agent import growth_corridor_agent
    from app.agents.hotspot_ranking_agent import hotspot_ranking_agent
    from app.agents.market_agent import market_agent
    from app.agents.timeline_agent import timeline_agent
    from app.agents.rag_agent import rag_agent
    from app.agents.risk_agent import risk_agent
    from app.agents.roi_agent import roi_agent
    from app.agents.value_prediction_agent import value_prediction_agent
    from app.agents.multi_property_ranking_agent import multi_property_ranking_agent
    from app.agents.land_acquisition_ai_agent import land_acquisition_ai_agent
    from app.agents.recommendation_agent import recommendation_agent
    from app.services.scoring_service import scoring_service

    try:
        state = requirement_agent(state)
    except Exception:
        state["risk_profile"] = "Medium"
        state["investment_type"] = "Land Appreciation"

    try:
        state = search_agent(state)
    except Exception:
        state["properties"] = []

    try:
        state = infrastructure_agent(state)
    except Exception:
        state["infrastructure_projects"] = []

    try:
        state = maps_agent(state)
    except Exception:
        state["location_score"] = 50
        state["metro_distance"] = 999.0
        state["airport_distance"] = 999.0
        properties = state.get("properties", [])
        if properties:
            prop = properties[0]
            prop["location_score"] = 50
            prop["metro_distance"] = 999.0
            prop["airport_distance"] = 999.0
            prop["highway_distance"] = 999.0
            prop["it_park_distance"] = 999.0
            prop["hospital_distance"] = 999.0
            prop["school_distance"] = 999.0

    try:
        state = growth_corridor_agent(state)
    except Exception:
        state["growth_corridor_score"] = 0
        state["corridor_type"] = "Unknown"
        state["expected_appreciation"] = "0-5%"

    try:
        state = hotspot_ranking_agent(state)
    except Exception:
        state["hotspots"] = []

    try:
        state = market_agent(state)
    except Exception:
        state["market_intelligence"] = {
            "market_sentiment": "Stable",
            "price_trend": "Stable",
            "demand_score": 50
        }

    try:
        state = timeline_agent(state)
    except Exception:
        import datetime
        state["timeline"] = {
            "development_phase": "Stable Area",
            "peak_appreciation_year": datetime.datetime.now().year + 2,
            "timeline_events": [],
            "summary": "Development timeline temporarily unavailable."
        }

    try:
        state = rag_agent(state)
    except Exception:
        state["rag_context"] = "No document intelligence reports retrieved for this location."

    try:
        state = risk_agent(state)
    except Exception:
        state["risk_score"] = 50

    try:
        state = roi_agent(state)
    except Exception:
        state["roi_score"] = 0

    try:
        state = value_prediction_agent(state)
    except Exception:
        budget = state.get("budget", 0)
        state["future_value_prediction"] = {
            "current_price": budget,
            "predicted_1_year": int(budget * 1.08),
            "predicted_3_year": int(budget * 1.25),
            "predicted_5_year": int(budget * 1.45)
        }

    try:
        state = multi_property_ranking_agent(state)
    except Exception:
        state["property_rankings"] = []

    try:
        state = land_acquisition_ai_agent(state)
    except Exception:
        state["land_acquisition_ai"] = {
            "best_buy_now": False,
            "reason": "Analysis fallback applied"
        }

    try:
        state = recommendation_agent(state)
    except Exception:
        state["recommendation"] = "Unable to Analyze"
        state["recommendation_why"] = ["Analysis fallback applied"]

    # Compute Opportunity Score fallback
    try:
        roi = state.get("roi_score", 0)
        growth = state.get("growth_corridor_score", 0)
        risk = state.get("risk_score", 50)
        market = state.get("market_intelligence", {}).get("demand_score", 50)
        state["opportunity_score"] = scoring_service.calculate_opportunity_score(
            roi_score=roi,
            growth_corridor_score=growth,
            risk_score=risk,
            market_demand=market
        )
    except Exception:
        state["opportunity_score"] = 50

    state["ai_analysis"] = {
        "summary": "Analysis completed with limited functionality.",
        "_note": "Orchestrator was unavailable. Basic pipeline used.",
    }

    return state
