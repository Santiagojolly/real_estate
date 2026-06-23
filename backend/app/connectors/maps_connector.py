import urllib.request
import urllib.parse
import json
import time

USER_AGENT = "LandAIApp/1.0 (contact@landai.com)"

# Simple in-process cache: {query_hash: (timestamp, result)}
_overpass_cache: dict = {}
_geocode_cache: dict = {}
CACHE_TTL_SECONDS = 3600  # 1 hour


def geocode_location(location_name: str) -> dict:
    """Queries Nominatim API to get coordinates of a location (with caching)."""
    key = location_name.lower().strip()
    cached = _geocode_cache.get(key)
    if cached:
        return cached

    url = (
        f"https://nominatim.openstreetmap.org/search"
        f"?q={urllib.parse.quote(location_name)}&format=json&limit=1&addressdetails=0"
    )
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        time.sleep(1)  # Respect Nominatim 1 req/sec policy
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read().decode("utf-8"))
            if data:
                result = {
                    "lat": float(data[0]["lat"]),
                    "lon": float(data[0]["lon"]),
                    "display_name": data[0]["display_name"],
                }
                _geocode_cache[key] = result
                return result
    except Exception as e:
        print(f"[MAPS CONNECTOR] Geocoding failed for '{location_name}': {e}")
    return None


def query_overpass(query_string: str, timeout_sec: int = 3) -> list:
    """
    Queries OSM Overpass API with the given QL script.
    - Tries 3 public mirrors in order, moves to next on failure.
    - HTTP connection timeout = timeout_sec (Phase 8). First success wins.
    - Results cached in Redis for 30 days (Phase 7).
    """
    import hashlib
    from app.cache.redis_service import redis_service
    
    # Phase 7: Maps Cache using Redis
    cache_key = f"maps:overpass:{hashlib.md5(query_string.encode()).hexdigest()}"
    
    cached = redis_service.get(cache_key)
    if cached:
        print(f"[REDIS HIT] Returning cached Overpass result ({len(cached)} elements)")
        return cached

    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.n.osm.ch/api/interpreter",
    ]
    data = urllib.parse.urlencode({"data": query_string}).encode("utf-8")
    
    # Phase 8: Overpass Optimization (3s timeout)
    http_timeout = timeout_sec

    for url in endpoints:
        req = urllib.request.Request(
            url,
            data=data,
            headers={
                "User-Agent": USER_AGENT,
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
        )
        try:
            print(f"[MAPS CONNECTOR] Querying Overpass: {url}")
            with urllib.request.urlopen(req, timeout=http_timeout) as res:
                response_data = json.loads(res.read().decode("utf-8"))
                elements = response_data.get("elements", [])
                print(f"[MAPS CONNECTOR] Got {len(elements)} elements from {url}. (First Success Wins)")
                
                # Phase 7: Store in Redis with 30 days TTL
                redis_service.set(cache_key, elements, ttl_seconds=86400 * 30)
                return elements
        except Exception as e:
            print(f"[MAPS CONNECTOR] Overpass failed at {url} (timeout/error): {e}")

    print("[MAPS CONNECTOR] All Overpass endpoints failed — returning empty list")
    return []
