"""
Hotspot Ranking Agent
Dynamically identifies and ranks high-growth hotspots based on infrastructure projects.
Works for ALL Kerala districts — not hardcoded to Kochi.
"""


# Kerala hotspot candidates by district
KERALA_HOTSPOT_CANDIDATES = {
    "Kochi": [
        {"name": "Kakkanad IT Corridor", "keywords": ["kakkanad", "infopark", "it corridor"]},
        {"name": "Nedumbassery Airport Belt", "keywords": ["nedumbassery", "airport"]},
        {"name": "Edappally NH Junction", "keywords": ["edappally", "nh", "lulu"]},
        {"name": "Kalamassery Metro Hub", "keywords": ["kalamassery", "cusat"]},
        {"name": "Aluva Transit Zone", "keywords": ["aluva", "periyar"]},
        {"name": "Marine Drive Waterfront", "keywords": ["marine drive", "fort kochi"]},
    ],
    "Thiruvananthapuram": [
        {"name": "Technopark Corridor", "keywords": ["technopark", "kazhakkoottam", "technocity"]},
        {"name": "Vizhinjam Port Belt", "keywords": ["vizhinjam", "port", "kovalam"]},
        {"name": "Kazhakoottam NH Bypass", "keywords": ["bypass", "nh"]},
    ],
    "Kozhikode": [
        {"name": "Cyberpark IT Hub", "keywords": ["cyberpark", "it", "nit"]},
        {"name": "Ramanattukara NH66 Belt", "keywords": ["ramanattukara", "nh66", "bypass"]},
        {"name": "West Hill-Beypore Corridor", "keywords": ["west hill", "beypore"]},
    ],
    "Thrissur": [
        {"name": "Puzhakkal Growth Zone", "keywords": ["puzhakkal", "sobha"]},
        {"name": "Guruvayur Corridor", "keywords": ["guruvayur"]},
        {"name": "Chalakudy Industrial Belt", "keywords": ["chalakudy"]},
    ],
    "Kannur": [
        {"name": "Airport Development Zone", "keywords": ["airport", "mattanur"]},
        {"name": "Thalassery Smart City", "keywords": ["thalassery", "smart city"]},
    ],
    "Palakkad": [
        {"name": "KINFRA Industrial Park", "keywords": ["kinfra", "industrial"]},
        {"name": "Palakkad-Coimbatore Corridor", "keywords": ["coimbatore", "walayar"]},
    ],
}


def hotspot_ranking_agent(state: dict) -> dict:
    """
    Identifies and ranks hotspots based on nearby infrastructure projects.
    Dynamically picks candidates based on search location.
    """
    projects = state.get("infrastructure_projects", [])
    location = state.get("location", "Kochi")

    if not projects:
        state["hotspots"] = []
        return state

    # Pick candidates based on location
    candidates = []
    loc_lower = location.lower()
    for city, areas in KERALA_HOTSPOT_CANDIDATES.items():
        if city.lower() in loc_lower or loc_lower in city.lower():
            candidates = areas
            break

    # Fallback: if no match, use all candidates
    if not candidates:
        for areas in KERALA_HOTSPOT_CANDIDATES.values():
            candidates.extend(areas)

    hotspots = []

    for area in candidates:
        matched_projects = []
        for p in projects:
            name = (p.get("project_name", "") + " " + p.get("description", "")).lower()
            loc = p.get("location", "").lower()
            if any(kw in name or kw in loc for kw in area["keywords"]):
                matched_projects.append(p)

        if matched_projects:
            avg_impact = sum(p.get("impact_score", 0) for p in matched_projects) / len(matched_projects)
            score = min(100, round(avg_impact + len(matched_projects) * 3))
            hotspots.append({"area": area["name"], "score": score})

    # Sort and rank
    hotspots.sort(key=lambda x: x["score"], reverse=True)
    for rank, h in enumerate(hotspots, 1):
        h["rank"] = rank

    state["hotspots"] = hotspots[:6]  # Top 6
    return state
