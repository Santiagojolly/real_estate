"""
ROI Agent (v2)
ROI = investment_score * 0.4 + growth_score * 0.3 + infra_score * 0.2 + safety * 0.1
"""

from app.services.scoring_service import scoring_service


def get_cached_roi(property_data, infra_score, risk_score, location_score, market_score):
    from app.cache.redis_service import redis_service
    
    inv = property_data.get('investment_score', 0)
    growth = property_data.get('growth_score', 0)
    loc = property_data.get("location", "")
    
    cache_key = f"scoring:roi:{inv}:{growth}:{infra_score}:{location_score}:{market_score}:{loc}"
    cached_roi = redis_service.get(cache_key)
    
    if cached_roi is not None:
        print(f"[ROI CACHE HIT] Key: {cache_key} -> {cached_roi}")
        return int(cached_roi)
        
    roi = scoring_service.calculate_roi(
        property_data,
        infra_score=infra_score,
        risk_score=risk_score,
        location_score=location_score,
        market_score=market_score
    )
    redis_service.set(cache_key, roi, ttl_seconds=86400 * 7)
    return roi

def roi_agent(state):

    properties = state.get("properties", [])

    if not properties:
        state["roi_score"] = 0
        print("[ROI AGENT] No properties, roi_score = 0")
        return state

    property_data = properties[0]
    infra_score = state.get("infrastructure_score", 0)
    risk_score = state.get("risk_score", 0)
    location_score = state.get("location_score", 50)
    market_score = state.get("market_intelligence", {}).get("demand_score", 50)

    print(f"[GROWTH READ] property_data['growth_score'] = {property_data.get('growth_score', 0)}")
    print(f"[ROI AGENT] Input: investment={property_data.get('investment_score', 0)}, growth={property_data.get('growth_score', 0)}, infra={infra_score}, risk={risk_score}, location={location_score}, market={market_score}")

    state["roi_score"] = get_cached_roi(property_data, infra_score, risk_score, location_score, market_score)

    print(f"[ROI AGENT] Output: roi_score={state['roi_score']}")

    return state
