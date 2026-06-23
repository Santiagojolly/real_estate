from app.services.scoring_service import scoring_service

def multi_property_ranking_agent(state: dict) -> dict:
    """
    Evaluates, ranks, and filters the top 5 investment opportunities from all matched properties.
    """
    properties = state.get("properties", [])
    infra_projects = state.get("infrastructure_projects", [])
    infra_count = len(infra_projects)
    infra_score = state.get("infrastructure_score", 0)

    from app.cache.redis_service import redis_service
    
    rankings = []
    for prop in properties:
        # Cache logic for risk
        base_risk = prop.get("risk_score", 50)
        loc = prop.get("location", "")
        market_strength = state.get("market_intelligence", {}).get("demand_score", 50)
        location_strength = state.get("location_score", 50)
        
        risk_cache_key = f"scoring:risk:{base_risk}:{infra_count}:{market_strength}:{location_strength}:{loc}"
        cached_risk = redis_service.get(risk_cache_key)
        
        if cached_risk is not None:
            risk = int(cached_risk)
        else:
            risk = scoring_service.calculate_risk_score(prop, infra_count, market_strength, location_strength)
            redis_service.set(risk_cache_key, risk, ttl_seconds=86400 * 7)

        # Cache logic for ROI using single source of truth
        from app.agents.roi_agent import get_cached_roi
        roi = get_cached_roi(prop, infra_score, risk, location_strength, market_strength)

        rankings.append({
            "prop": prop,
            "score": roi
        })

    # Sort properties by score descending
    sorted_rankings = sorted(rankings, key=lambda x: x["score"], reverse=True)

    # Take top 5 opportunities
    top_5 = sorted_rankings[:5]

    # Format the ranking results
    state["property_rankings"] = [
        {
            "rank": idx,
            "property": item["prop"].get("title", "Unknown"),
            "score": item["score"]
        }
        for idx, item in enumerate(top_5, start=1)
    ]

    return state
