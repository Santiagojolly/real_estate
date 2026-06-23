"""
Maps Agent — FAST MODE
Uses pre-computed Kerala distance data. NO Overpass API calls.
Instant execution (< 50ms).
"""

from app.services.kerala_landmarks import get_distances_for_location

DISTANCE_KEYS = [
    "metro_distance", "airport_distance", "highway_distance", "it_park_distance",
    "hospital_distance", "school_distance", "railway_distance", "market_distance",
    "temple_distance", "mosque_distance", "church_distance", "beach_distance",
    "port_distance", "industrial_distance", "tourist_distance",
]


def maps_agent(state: dict) -> dict:
    """
    Fast geospatial evaluation using pre-computed Kerala distances.
    No external API calls.
    """
    properties = state.get("properties", [])
    location_city = state.get("location", "Kochi")

    if not properties:
        state["location_score"] = 0
        state["metro_distance"] = 999.0
        state["airport_distance"] = 999.0
        return state

    prop = properties[0]
    address = prop.get("location", location_city)

    # Get pre-computed distances (instant)
    distances = get_distances_for_location(address)
    if not distances:
        distances = get_distances_for_location(location_city)

    if not distances:
        # Final fallback — generic Kochi distances
        distances = {
            "metro_distance": 3.0, "airport_distance": 20.0,
            "highway_distance": 2.0, "it_park_distance": 5.0,
            "hospital_distance": 2.0, "school_distance": 1.0,
            "railway_distance": 3.0, "market_distance": 1.5,
        }

    # Calculate location score
    metro = distances.get("metro_distance", 999)
    airport = distances.get("airport_distance", 999)
    highway = distances.get("highway_distance", 999)
    it_park = distances.get("it_park_distance", 999)
    hospital = distances.get("hospital_distance", 999)
    school = distances.get("school_distance", 999)

    score = int(
        max(0, 25 - metro * 4) +
        max(0, 15 - airport * 0.3) +
        max(0, 15 - highway * 1.5) +
        max(0, 15 - it_park * 1.5) +
        max(0, 15 - hospital * 2) +
        max(0, 15 - school * 2)
    )
    score = max(0, min(100, score))

    # Write to state
    state["location_score"] = score
    state["metro_distance"] = distances.get("metro_distance", 999)
    state["airport_distance"] = distances.get("airport_distance", 999)

    # Write to property
    prop["location_score"] = score
    for key in DISTANCE_KEYS:
        prop[key] = distances.get(key, 999)
        prop[f"{key.replace('_distance', '')}_live"] = key in distances

    return state
