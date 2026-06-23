from app.services.scoring_service import scoring_service

def growth_corridor_agent(state):

    projects = state.get(
        "infrastructure_projects",
        []
    )

    if not projects:
        if state.get("growth_score") is None:
            # Check property data first
            properties = state.get("properties", [])
            prop_growth = properties[0].get("growth_score", 0) if properties else 0
            state["growth_score"] = prop_growth
            state["growth_corridor_score"] = prop_growth
            state["corridor_type"] = "Unknown"
            state["expected_appreciation"] = "0-5%"
        return state

    avg_impact = sum(
        p.get("impact_score", 0)
        for p in projects
    ) / len(projects)

    project_count = len(projects)

    # Job growth factor based on proximity to IT Park (if maps agent has run and properties exist)
    properties = state.get("properties", [])
    job_growth_factor = 0.7  # default baseline
    if properties:
        prop = properties[0]
        it_dist = prop.get("it_park_distance")
        if it_dist is not None:
            if it_dist < 5.0:
                job_growth_factor = 0.95
            elif it_dist < 10.0:
                job_growth_factor = 0.85

    market_demand = state.get("market_intelligence", {}).get("demand_score", 50)

    score = scoring_service.calculate_growth_corridor_score(
        project_count=project_count,
        avg_impact=avg_impact,
        job_growth_factor=job_growth_factor,
        market_demand=market_demand
    )
    
    current_growth = state.get("growth_score")
    print(f"[GROWTH READ] state['growth_score'] = {current_growth}")
    
    # Try reading from property_data as baseline
    prop_growth = 0
    if properties:
        prop_growth = properties[0].get("growth_score", 0)
        print(f"[GROWTH READ] property_data['growth_score'] = {prop_growth}")
        if current_growth is None:
            current_growth = prop_growth
            print(f"[GROWTH UPDATE] Bootstrapping state['growth_score'] from property_data: {current_growth}")

    if current_growth is not None and score == 0:
        score = current_growth
        print(f"[GROWTH SET] Preserving existing score: {score}")
    else:
        print(f"[GROWTH SET] Calculated new score: {score}")

    if score >= 85:
        corridor_type = "High Growth"
        appreciation = "25-35%"
    elif score >= 70:
        corridor_type = "Growth Corridor"
        appreciation = "15-25%"
    elif score >= 50:
        corridor_type = "Emerging Area"
        appreciation = "10-15%"
    else:
        corridor_type = "Stable Area"
        appreciation = "5-10%"

    state["growth_score"] = score
    state["growth_corridor_score"] = score  # Keep for backwards compatibility
    state["corridor_type"] = corridor_type
    state["expected_appreciation"] = appreciation
    
    print(f"[GROWTH AFTER] state['growth_score'] = {state['growth_score']}")

    return state