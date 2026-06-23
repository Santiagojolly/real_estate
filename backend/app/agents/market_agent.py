"""
Market Agent
Analyzes supply-demand and queries market trends.
Handles service failures gracefully.
"""

from app.services.market_analysis_service import market_analysis_service


def market_agent(state: dict) -> dict:
    location = state.get("location", "Kochi")
    growth_corridor_score = state.get("growth_corridor_score", 50)

    try:
        trends = market_analysis_service.get_trends_for_location(location)
    except Exception as e:
        print(f"[MARKET AGENT] Service failed: {e}")
        trends = {"growth_rate": 12.0, "market_sentiment": "Stable", "demand_score": 50}

    if growth_corridor_score >= 70:
        price_trend = "Rising"
    elif growth_corridor_score >= 50:
        price_trend = "Stable"
    else:
        price_trend = "Declining"

    state["market_intelligence"] = {
        "growth_rate": trends.get("growth_rate", 12.0),
        "market_sentiment": trends.get("market_sentiment", "Stable"),
        "demand_score": trends.get("demand_score", 50),
        "price_trend": price_trend,
    }

    return state
