from app.connectors.maps_connector import geocode_location, query_overpass

# Cities that actually have operational / under-construction metro systems
METRO_CITIES = {
    "kochi", "cochin",
    "bangalore", "bengaluru",
    "chennai",
    "hyderabad",
    "mumbai",
    "pune",
    "delhi",
}

def collect_metro_projects(location: str) -> list:
    """Collects metro rail projects and stations within the search region.
    Only proceeds if the city is known to have a real metro system.
    """
    print(f"[METRO COLLECTOR] Collecting for: {location}")

    if location.lower().strip() not in METRO_CITIES:
        print(f"[METRO COLLECTOR] {location} has no known metro system — skipping.")
        return []

    coords = geocode_location(location)
    projects = []

    if coords:
        lat, lon = coords["lat"], coords["lon"]
        query = f"""
        [out:json];
        node["railway"="station"]["station"="subway"](around:15000, {lat}, {lon});
        out body;
        """
        elements = query_overpass(query)
        for el in elements[:5]:
            name = el.get("tags", {}).get("name", "Metro Station")
            projects.append({
                "project_name": f"Metro Station: {name}",
                "project_type": "Metro",
                "location": location,
                "district": location,
                "state": "Kerala",
                "status": "In Progress",
                "expected_completion": "2027-12-31",
                "impact_score": 88,
                "description": f"Subway station {name} connected to the metropolitan transit system. Enhances local footfall and property valuation.",
                "latitude": el.get("lat"),
                "longitude": el.get("lon"),
                "source": "OpenStreetMap",
                "source_id": str(el.get("id"))
            })

    # No fake fallback — if OSM returns nothing, we return nothing
    if not projects:
        print(f"[METRO COLLECTOR] No real metro stations found for {location} on OSM.")

    return projects
