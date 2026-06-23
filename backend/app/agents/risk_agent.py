"""
Risk Agent (v2)
Uses ScoringService for intelligent risk calculation.

Input: state with properties, infrastructure_projects
Output: state["risk_score"] (0-100, lower = safer)
"""

from app.services.scoring_service import scoring_service


def risk_agent(state):

    properties = state.get("properties", [])

    if not properties:
        state["risk_score"] = 100
        return state

    property_data = properties[0]
    infra_impact = state.get("infrastructure_score", 50)
    market_strength = state.get("market_intelligence", {}).get("demand_score", 50)
    location_strength = state.get("location_score", 50)

    from app.cache.redis_service import redis_service
    
    base_risk = property_data.get("risk_score", 50)
    loc = property_data.get("location", "")
    
    # Phase 2: Risk Cache
    cache_key = f"scoring:risk:{base_risk}:{infra_impact}:{market_strength}:{location_strength}:{loc}"
    cached_risk = redis_service.get(cache_key)
    
    if cached_risk is not None:
        print(f"[RISK CACHE HIT] {cached_risk}")
        state["risk_score"] = int(cached_risk)
    else:
        state["risk_score"] = scoring_service.calculate_risk_score(
            property_data,
            infra_impact=infra_impact,
            market_strength=market_strength,
            location_strength=location_strength
        )
        redis_service.set(cache_key, state["risk_score"], ttl_seconds=86400 * 7)

    return state
