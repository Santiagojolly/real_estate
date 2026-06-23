
def fallback_agent(state: dict, failed_agent: str, error: str) -> dict:
    """
    Apply agent-specific fallback when an agent fails.
    Ensures the pipeline can continue even with partial data.
    """

    print(f"[FALLBACK] Handling failure for: {failed_agent}")
    print(f"[FALLBACK] Error: {error}")

    if failed_agent == "requirement_agent":
        # Default risk classification
        state["risk_profile"] = "Medium"
        state["investment_type"] = "Land Appreciation"

    elif failed_agent == "search_agent":
        # Return empty properties — downstream agents will handle gracefully
        state["properties"] = []
        state["_fallback_message"] = (
            "Property search failed. This could be due to a database "
            "connectivity issue. Please try again in a moment."
        )

    elif failed_agent == "infrastructure_agent":
        # Continue without infrastructure data
        state["infrastructure_projects"] = []
        state["_fallback_message"] = (
            "Infrastructure data temporarily unavailable. "
            "Analysis will proceed without infrastructure impact scoring."
        )

    elif failed_agent == "risk_agent":
        # Conservative default — assume medium risk
        state["risk_score"] = 50
        state["_fallback_message"] = (
            "Risk calculation encountered an error. "
            "A conservative medium-risk score has been applied."
        )

    elif failed_agent == "roi_agent":
        # Can't calculate ROI — use property's stored score if available
        properties = state.get("properties", [])
        if properties and "investment_score" in properties[0]:
            state["roi_score"] = properties[0]["investment_score"]
        else:
            state["roi_score"] = 0
        state["_fallback_message"] = (
            "ROI calculation partially failed. "
            "Score based on available property data only."
        )

    elif failed_agent == "recommendation_agent":
        # Generate a safe recommendation based on whatever ROI we have
        roi = state.get("roi_score", 0)
        if roi >= 70:
            state["recommendation"] = "Likely Positive (verify manually)"
        elif roi >= 40:
            state["recommendation"] = "Needs Further Review"
        else:
            state["recommendation"] = "Insufficient Data"

    elif failed_agent == "ai_recommendation_agent":
        # LLM failed — generate a basic structured response without AI
        properties = state.get("properties", [])
        infra = state.get("infrastructure_projects", [])
        roi = state.get("roi_score", 0)
        risk = state.get("risk_score", 50)

        state["ai_analysis"] = {
            "summary": _generate_basic_summary(properties, infra, roi, risk),
            "key_risks": _generate_basic_risks(state),
            "growth_potential": _generate_basic_growth(state),
            "recommendation": state.get("recommendation", "Needs Review"),
            "_note": "AI analysis unavailable. This is a rule-based fallback summary.",
        }
        if "hotspots" not in state:
            state["hotspots"] = []
        if state.get("growth_corridor_score") is None:
            state["growth_corridor_score"] = 0
        if "corridor_type" not in state:
            state["corridor_type"] = "Unknown"
            state["expected_appreciation"] = "0-5%"

    elif failed_agent == "growth_corridor_agent":
        state["growth_corridor_score"] = 0
        state["corridor_type"] = "Unknown"
        state["expected_appreciation"] = "0-5%"

    elif failed_agent == "hotspot_ranking_agent":
        state["hotspots"] = []

    elif failed_agent == "market_agent":
        state["market_intelligence"] = {
            "market_sentiment": "Stable",
            "price_trend": "Stable",
            "demand_score": 50
        }

    elif failed_agent == "value_prediction_agent":
        budget = state.get("budget", 0)
        state["future_value_prediction"] = {
            "current_price": budget,
            "predicted_1_year": int(round(budget * 1.08, -5)),
            "predicted_3_year": int(round(budget * 1.25, -5)),
            "predicted_5_year": int(round(budget * 1.45, -5))
        }

    elif failed_agent == "multi_property_ranking_agent":
        state["property_rankings"] = []

    elif failed_agent == "land_acquisition_ai_agent":
        state["land_acquisition_ai"] = {
            "best_buy_now": False,
            "reason": "Analysis fallback applied"
        }

    elif failed_agent == "maps_agent":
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

    elif failed_agent == "rag_agent":
        state["rag_context"] = "No document intelligence reports retrieved for this location."

    elif failed_agent == "timeline_agent":
        import datetime
        state["timeline"] = {
            "development_phase": "Stable Area",
            "peak_appreciation_year": datetime.datetime.now().year + 2,
            "timeline_events": [],
            "summary": "Development timeline temporarily unavailable."
        }

    else:
        # Unknown agent — just log and continue
        print(f"[FALLBACK] No specific handler for: {failed_agent}")

    return state


def _generate_basic_summary(properties: list, infra: list, roi: int, risk: int) -> str:
    """Generate a basic text summary without LLM."""
    if not properties:
        return "No properties were found matching your criteria."

    prop = properties[0]
    summary = f"Found {len(properties)} properties. "
    summary += f"Top match: {prop.get('title', 'Unknown')} in {prop.get('location', 'Unknown')}. "

    if roi >= 70:
        summary += "ROI indicators are positive. "
    elif roi >= 40:
        summary += "ROI indicators are moderate. "
    else:
        summary += "ROI indicators are low. "

    if infra:
        summary += f"{len(infra)} infrastructure projects found nearby. "

    if risk < 30:
        summary += "Risk level appears low."
    elif risk < 60:
        summary += "Risk level is moderate."
    else:
        summary += "Risk level is elevated — review carefully."

    return summary


def _generate_basic_risks(state: dict) -> list:
    """Generate risk points without LLM."""
    risks = []
    if state.get("risk_score", 50) > 50:
        risks.append("Property risk score is above average")
    if not state.get("infrastructure_projects"):
        risks.append("No major infrastructure projects identified nearby")
    if state.get("risk_profile") == "High":
        risks.append("Budget range carries higher investment risk")
    if not risks:
        risks.append("No significant risks identified in available data")
    return risks


def _generate_basic_growth(state: dict) -> str:
    """Generate growth assessment without LLM."""
    infra = state.get("infrastructure_projects", [])
    properties = state.get("properties", [])

    if infra and len(infra) >= 3:
        return "High — multiple infrastructure projects indicate strong growth corridor"
    elif infra and len(infra) >= 1:
        return "Moderate — some infrastructure development planned"
    elif properties:
        return "Low-Moderate — limited infrastructure visibility in this area"
    else:
        return "Unable to assess — insufficient data"
