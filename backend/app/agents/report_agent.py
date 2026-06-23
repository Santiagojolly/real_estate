def report_agent(state):

    properties = state.get("properties", [])

    property_data = {}

    if properties:
        property_data = properties[0]

    state["final_report"] = {

        "property": property_data,

        "risk_score":
        state.get("risk_score", 0),

        "roi_score":
        state.get("roi_score", 0),

        "location_score":
        state.get("location_score", 0),

        "metro_distance":
        state.get("metro_distance", 0.0),

        "airport_distance":
        state.get("airport_distance", 0.0),

        "rag_context":
        state.get("rag_context", ""),

        "recommendation":
        state.get("recommendation", ""),

        "ai_analysis":
        state.get("ai_analysis", {}),

        "infrastructure_projects":
        state.get(
            "infrastructure_projects",
            []
        ),

        "growth_corridor_score":
        state.get("growth_corridor_score", 0),

        "corridor_type":
        state.get("corridor_type", "Unknown"),

        "expected_appreciation":
        state.get("expected_appreciation", "0-5%"),

        "hotspots":
        state.get("hotspots", []),

        "future_value_prediction":
        state.get("future_value_prediction", {}),

        "land_acquisition_ai":
        state.get("land_acquisition_ai", {}),

        "market_intelligence":
        state.get("market_intelligence", {}),

        "why":
        state.get("recommendation_why", []),

        "property_rankings":
        state.get("property_rankings", []),

        "search_memory":
        state.get("search_memory", {}),

        "timeline":
        state.get("timeline", {}),

        "opportunity_score":
        state.get("opportunity_score", 0)

    }

    return state