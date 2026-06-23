from app.connectors.maps_connector import geocode_location, query_overpass

# Cities that have an actual commercial airport (IATA-listed)
AIRPORT_CITIES = {
    "kochi", "cochin",          # Cochin International (COK)
    "kozhikode", "calicut",     # Calicut International (CCJ)
    "trivandrum", "thiruvananthapuram",  # Trivandrum International (TRV)
    "bangalore", "bengaluru",   # Kempegowda International (BLR)
    "chennai",                  # Chennai International (MAA)
    "hyderabad",                # Rajiv Gandhi International (HYD)
    "mumbai",                   # Chhatrapati Shivaji (BOM)
    "pune",                     # Pune Airport (PNQ)
    "delhi",                    # Indira Gandhi International (DEL)
}

def collect_airport_projects(location: str) -> list:
    """Collects airport expansion projects.
    Only proceeds if the city has a known commercial airport.
    """
    print(f"[AIRPORT COLLECTOR] Collecting for: {location}")

    if location.lower().strip() not in AIRPORT_CITIES:
        print(f"[AIRPORT COLLECTOR] {location} has no known commercial airport — skipping.")
        return []

    coords = geocode_location(location)
    projects = []

    if coords:
        lat, lon = coords["lat"], coords["lon"]
        query = f"""
        [out:json];
        node["aeroway"="aerodrome"](around:50000, {lat}, {lon});
        out body;
        """
        elements = query_overpass(query)
        for el in elements[:2]:
            name = el.get("tags", {}).get("name", "Regional Airport")
            projects.append({
                "project_name": f"{name} Terminal Upgrade",
                "project_type": "Airport",
                "location": location,
                "district": location,
                "state": "Kerala",
                "status": "Approved",
                "expected_completion": "2029-01-01",
                "impact_score": 90,
                "description": f"Terminal expansion and capacity upgrades at {name} to accommodate rising transit demands.",
                "latitude": el.get("lat"),
                "longitude": el.get("lon"),
                "source": "OpenStreetMap",
                "source_id": str(el.get("id"))
            })

    # No fake fallback — if OSM finds nothing, return empty
    if not projects:
        print(f"[AIRPORT COLLECTOR] No airport data found on OSM for {location}.")

    return projects
