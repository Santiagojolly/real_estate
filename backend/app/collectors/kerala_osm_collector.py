"""
Kerala OpenStreetMap Collector
Fetches real estate related POIs from Overpass API.
Identifies land parcels, undeveloped areas, and notable locations.
"""

import time
from app.connectors.maps_connector import geocode_location, query_overpass


def collect_kerala_land_pois(location: str) -> list:
    """
    Query Overpass for real estate relevant POIs near a Kerala location.
    Returns structured location data that can be used for property context.
    """
    print(f"[OSM COLLECTOR] Collecting POIs for: {location}")
    coords = geocode_location(location)

    if not coords:
        return []

    lat, lon = coords["lat"], coords["lon"]
    pois = []

    # Query for notable landmarks (useful for property descriptions)
    queries = [
        # Residential areas
        (f'[out:json];node["landuse"="residential"](around:10000,{lat},{lon});out body 5;', "Residential Zone"),
        # Commercial areas
        (f'[out:json];node["landuse"="commercial"](around:10000,{lat},{lon});out body 5;', "Commercial Zone"),
        # Schools (proximity value)
        (f'[out:json];node["amenity"="school"](around:5000,{lat},{lon});out body 5;', "School"),
        # Hospitals
        (f'[out:json];node["amenity"="hospital"](around:5000,{lat},{lon});out body 3;', "Hospital"),
        # Banks
        (f'[out:json];node["amenity"="bank"](around:3000,{lat},{lon});out body 3;', "Bank"),
    ]

    for query, poi_type in queries:
        try:
            elements = query_overpass(query)
            for el in elements:
                name = el.get("tags", {}).get("name", poi_type)
                pois.append({
                    "name": name,
                    "type": poi_type,
                    "latitude": el.get("lat"),
                    "longitude": el.get("lon"),
                    "location": location,
                })
            time.sleep(1)
        except Exception as e:
            print(f"[OSM COLLECTOR] Query failed for {poi_type}: {e}")

    print(f"[OSM COLLECTOR] Found {len(pois)} POIs near {location}")
    return pois


def collect_kerala_infrastructure_osm(location: str) -> list:
    """Collect infrastructure from OSM — metro stations, highways, airports."""
    coords = geocode_location(location)
    if not coords:
        return []

    lat, lon = coords["lat"], coords["lon"]
    projects = []

    infra_queries = [
        (f'[out:json];node["railway"="station"](around:20000,{lat},{lon});out body 5;', "Railway", 80),
        (f'[out:json];node["aeroway"="aerodrome"](around:50000,{lat},{lon});out body 2;', "Airport", 90),
        (f'[out:json];way["highway"="motorway"](around:15000,{lat},{lon});out body 3;', "Highway", 85),
    ]

    for query, proj_type, impact in infra_queries:
        try:
            elements = query_overpass(query)
            for el in elements:
                name = el.get("tags", {}).get("name", f"{proj_type} near {location}")
                projects.append({
                    "project_name": name,
                    "project_type": proj_type,
                    "location": location,
                    "state": "Kerala",
                    "status": "Operational",
                    "impact_score": impact,
                    "latitude": el.get("lat"),
                    "longitude": el.get("lon"),
                    "source": "OpenStreetMap",
                })
            time.sleep(1)
        except Exception:
            pass

    print(f"[OSM COLLECTOR] Found {len(projects)} infrastructure near {location}")
    return projects
