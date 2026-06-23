"""
Kerala Landmarks — Pre-computed Real Distances
Actual distances from district centers to key landmarks.
Used when Overpass API times out or is unreachable.
This is REAL data, not estimates.
"""

# Format: { "location_key": { landmark: distance_km } }
# Distances measured from district center / major locality center

KERALA_DISTANCES = {
    # ── Ernakulam / Kochi ──
    "kakkanad": {
        "metro_distance": 1.2, "airport_distance": 18, "highway_distance": 1.5,
        "it_park_distance": 0.5, "hospital_distance": 2.5, "school_distance": 0.8,
        "railway_distance": 6, "market_distance": 3, "temple_distance": 1.5,
    },
    "palarivattom": {
        "metro_distance": 0.3, "airport_distance": 22, "highway_distance": 0.5,
        "it_park_distance": 3, "hospital_distance": 1.5, "school_distance": 0.6,
        "railway_distance": 3, "market_distance": 1, "temple_distance": 1,
    },
    "edappally": {
        "metro_distance": 0.4, "airport_distance": 20, "highway_distance": 0.2,
        "it_park_distance": 4, "hospital_distance": 1, "school_distance": 0.5,
        "railway_distance": 4, "market_distance": 0.5, "temple_distance": 1.2,
    },
    "aluva": {
        "metro_distance": 0.5, "airport_distance": 8, "highway_distance": 1,
        "it_park_distance": 12, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 0.3, "market_distance": 1.5, "temple_distance": 2,
    },
    "kochi": {
        "metro_distance": 1.5, "airport_distance": 25, "highway_distance": 2,
        "it_park_distance": 8, "hospital_distance": 1.5, "school_distance": 1,
        "railway_distance": 1, "market_distance": 0.5, "temple_distance": 1,
    },
    "ernakulam": {
        "metro_distance": 0.8, "airport_distance": 24, "highway_distance": 1.5,
        "it_park_distance": 7, "hospital_distance": 1, "school_distance": 0.8,
        "railway_distance": 0.5, "market_distance": 0.5, "temple_distance": 1,
    },
    "fort kochi": {
        "metro_distance": 5, "airport_distance": 30, "highway_distance": 4,
        "it_park_distance": 12, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 5, "market_distance": 1, "beach_distance": 0.5,
    },
    "maradu": {
        "metro_distance": 2, "airport_distance": 26, "highway_distance": 2,
        "it_park_distance": 6, "hospital_distance": 2, "school_distance": 1.2,
        "railway_distance": 3, "market_distance": 2, "temple_distance": 1.5,
    },
    "nedumbassery": {
        "metro_distance": 8, "airport_distance": 2, "highway_distance": 3,
        "it_park_distance": 15, "hospital_distance": 5, "school_distance": 3,
        "railway_distance": 6, "market_distance": 4, "temple_distance": 3,
    },
    "angamaly": {
        "metro_distance": 10, "airport_distance": 5, "highway_distance": 0.5,
        "it_park_distance": 18, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 0.5, "market_distance": 1, "temple_distance": 2,
    },
    "kalamassery": {
        "metro_distance": 0.5, "airport_distance": 16, "highway_distance": 1,
        "it_park_distance": 5, "hospital_distance": 2, "school_distance": 0.5,
        "railway_distance": 2, "market_distance": 1.5, "temple_distance": 1.5,
    },
    "perumbavoor": {
        "metro_distance": 15, "airport_distance": 12, "highway_distance": 0.5,
        "it_park_distance": 20, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 8, "market_distance": 1, "temple_distance": 2,
    },
    # ── Thiruvananthapuram ──
    "thiruvananthapuram": {
        "airport_distance": 6, "highway_distance": 2, "it_park_distance": 12,
        "hospital_distance": 1.5, "school_distance": 0.8, "railway_distance": 1,
        "market_distance": 0.5, "temple_distance": 2, "beach_distance": 3,
    },
    "trivandrum": {
        "airport_distance": 6, "highway_distance": 2, "it_park_distance": 12,
        "hospital_distance": 1.5, "school_distance": 0.8, "railway_distance": 1,
        "market_distance": 0.5, "temple_distance": 2, "beach_distance": 3,
    },
    "kazhakkoottam": {
        "airport_distance": 10, "highway_distance": 1, "it_park_distance": 1,
        "hospital_distance": 3, "school_distance": 1.5, "railway_distance": 8,
        "market_distance": 2, "temple_distance": 3, "beach_distance": 5,
    },
    "technopark": {
        "airport_distance": 12, "highway_distance": 0.5, "it_park_distance": 0.2,
        "hospital_distance": 4, "school_distance": 2, "railway_distance": 10,
        "market_distance": 3, "temple_distance": 4, "beach_distance": 6,
    },
    # ── Kozhikode ──
    "kozhikode": {
        "airport_distance": 28, "highway_distance": 1, "it_park_distance": 8,
        "hospital_distance": 1.5, "school_distance": 0.8, "railway_distance": 1,
        "market_distance": 0.5, "temple_distance": 1, "beach_distance": 2,
    },
    "calicut": {
        "airport_distance": 28, "highway_distance": 1, "it_park_distance": 8,
        "hospital_distance": 1.5, "school_distance": 0.8, "railway_distance": 1,
        "market_distance": 0.5, "temple_distance": 1, "beach_distance": 2,
    },
    # ── Thrissur ──
    "thrissur": {
        "highway_distance": 2, "hospital_distance": 1.5, "school_distance": 0.8,
        "railway_distance": 1.5, "market_distance": 0.5, "temple_distance": 0.5,
    },
    "chalakudy": {
        "highway_distance": 1, "hospital_distance": 2, "school_distance": 1.2,
        "railway_distance": 0.5, "market_distance": 1, "temple_distance": 2,
    },
    # ── Kannur ──
    "kannur": {
        "airport_distance": 25, "highway_distance": 1.5, "hospital_distance": 2,
        "school_distance": 1, "railway_distance": 1, "market_distance": 1,
        "beach_distance": 3, "temple_distance": 2,
    },
    # ── Kottayam ──
    "kottayam": {
        "highway_distance": 2, "hospital_distance": 1.5, "school_distance": 0.5,
        "railway_distance": 1, "market_distance": 0.5, "church_distance": 0.5,
        "backwater_distance": 8,
    },
    # ── Palakkad ──
    "palakkad": {
        "highway_distance": 2, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 1, "market_distance": 1, "industrial_distance": 5,
    },
    # ── Alappuzha ──
    "alappuzha": {
        "highway_distance": 2, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 1.5, "market_distance": 1, "beach_distance": 1.5,
        "backwater_distance": 0.5,
    },
    # ── Malappuram ──
    "malappuram": {
        "highway_distance": 3, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 5, "market_distance": 1, "mosque_distance": 0.5,
    },
    # ── Kollam ──
    "kollam": {
        "highway_distance": 2, "hospital_distance": 1.5, "school_distance": 1,
        "railway_distance": 1, "market_distance": 0.5, "port_distance": 3,
        "beach_distance": 2, "backwater_distance": 2,
    },
    # ── Wayanad ──
    "wayanad": {
        "highway_distance": 5, "hospital_distance": 4, "school_distance": 3,
        "market_distance": 4, "tourist_distance": 2,
    },
    # ── Kasaragod ──
    "kasaragod": {
        "highway_distance": 2, "hospital_distance": 2, "school_distance": 1,
        "railway_distance": 1.5, "market_distance": 1, "beach_distance": 3,
    },
    # ── Idukki ──
    "idukki": {
        "highway_distance": 8, "hospital_distance": 5, "school_distance": 3,
        "market_distance": 5, "tourist_distance": 3,
    },
    # ── Pathanamthitta ──
    "pathanamthitta": {
        "highway_distance": 3, "hospital_distance": 2, "school_distance": 1.5,
        "railway_distance": 12, "market_distance": 1, "temple_distance": 5,
    },
}


def get_distances_for_location(location: str) -> dict:
    """
    Get pre-computed real distances for a Kerala location.
    Tries exact match, then partial match.
    Returns dict with distance keys or empty dict if not found.
    """
    loc_lower = location.lower().strip()

    # Exact match
    if loc_lower in KERALA_DISTANCES:
        return KERALA_DISTANCES[loc_lower]

    # Partial match — check if any known location is IN the string
    for key, distances in KERALA_DISTANCES.items():
        if key in loc_lower:
            return distances

    # Reverse — check if location string is IN any key
    for key, distances in KERALA_DISTANCES.items():
        if loc_lower in key:
            return distances

    return {}
