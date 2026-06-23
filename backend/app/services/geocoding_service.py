"""
Geocoding Service V2 — Kerala Focused
- Cleans junk RSS text from location before geocoding
- Extracts actual city name from messy location strings
- Falls back to known Kerala city detection
- Validates coordinates within Kerala bounds
"""

import re
import json
import time
import urllib.request
import urllib.parse
from typing import Optional

from app.core.supabase import supabase
from app.cache.redis_service import redis_service

USER_AGENT = "LAIS/3.0 (Land Acquisition Intelligence System Kerala)"

# Kerala bounding box
KERALA_LAT_MIN = 8.2
KERALA_LAT_MAX = 12.8
KERALA_LON_MIN = 74.8
KERALA_LON_MAX = 77.5

# Known Kerala cities for fallback extraction
KERALA_CITIES = [
    "Kochi", "Kakkanad", "Ernakulam", "Thiruvananthapuram", "Trivandrum",
    "Kozhikode", "Calicut", "Thrissur", "Kannur", "Kollam", "Palakkad",
    "Malappuram", "Kottayam", "Alappuzha", "Wayanad", "Kasaragod",
    "Pathanamthitta", "Aluva", "Edappally", "Palarivattom", "Angamaly",
    "Nedumbassery", "Perumbavoor", "Kalamassery", "Maradu", "Vypin",
    "Fort Kochi", "Chalakudy", "Vadakara", "Kazhakkoottam", "Technopark",
    "Infopark", "Guruvayur", "Thalassery", "Payyanur", "Manjeri",
    "Tirur", "Cherthala", "Changanassery", "Muvattupuzha", "Tripunithura",
]

_cache: dict = {}


def _clean_location(raw: str) -> str:
    """
    Extract actual place name from messy RSS-sourced location strings.
    Example: 'Kakkanad Kochi for Sale Below' → 'Kakkanad Kochi'
             '/ Plots for Sale in Kochi below ₹10 Lakhs' → 'Kochi'
             'Trivandrum for Sale Below' → 'Trivandrum'
    """
    clean = raw.strip()

    # Remove leading slashes, numbers, special chars
    clean = re.sub(r'^[/\d\s]+', '', clean)

    # Remove "X Plots for Sale in" prefix
    clean = re.sub(r'(?i)^\d+\s*(plots?|lands?|properties?)\s+(for\s+sale\s+)?in\s+', '', clean)

    # Remove "Land in" / "Plot in" prefix
    clean = re.sub(r'(?i)^(land|plot|property|residential|commercial|agricultural)\s+(in|at|near)\s+', '', clean)

    # Remove everything after "for sale", "below", "under", "above", price patterns
    clean = re.sub(r'(?i)\s+(for\s+sale|below|under|above|near|starting|from)\b.*$', '', clean)

    # Remove price patterns (₹, Lakhs, Crore, numbers at end)
    clean = re.sub(r'[₹].*$', '', clean)
    clean = re.sub(r'\s+\d+[\d,]*\s*(lakh|lac|crore|cr|l)\b.*$', '', clean, flags=re.I)

    # Clean whitespace
    clean = re.sub(r'\s+', ' ', clean).strip()

    # If still garbage or too short, try to find a Kerala city in the original string
    if len(clean) < 3 or not re.search(r'[a-zA-Z]{3,}', clean):
        for city in KERALA_CITIES:
            if city.lower() in raw.lower():
                return city
        return ""

    return clean


def geocode_kerala(location: str) -> tuple[Optional[float], Optional[float]]:
    """
    Geocode a location with Kerala bias.
    Cleans junk from location string first.
    Returns (lat, lon) or (None, None).
    """
    # Clean the location
    clean = _clean_location(location)

    if not clean or len(clean) < 3:
        # Last resort: try to extract any Kerala city from raw
        for city in KERALA_CITIES:
            if city.lower() in location.lower():
                clean = city
                break
        if not clean or len(clean) < 3:
            return None, None

    key = f"geo:{clean.lower().strip()}"
    cached = redis_service.get(key)
    if cached:
        return cached.get("lat"), cached.get("lon")

    search_q = f"{clean}, Kerala, India"
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode({
        "q": search_q,
        "format": "json",
        "limit": 1,
        "countrycodes": "in",
    })

    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        time.sleep(1.1)
        with urllib.request.urlopen(req, timeout=10) as res:
            data = json.loads(res.read())

        if data:
            lat = float(data[0]["lat"])
            lon = float(data[0]["lon"])

            if is_in_kerala(lat, lon):
                redis_service.set(key, {"lat": lat, "lon": lon}, ttl_seconds=86400 * 30) # 30 days
                print(f"[GEOCODE] ✓ '{clean}' → ({lat:.4f}, {lon:.4f})")
                return lat, lon
            else:
                print(f"[GEOCODE] ✗ '{clean}' → ({lat:.4f}, {lon:.4f}) OUTSIDE Kerala")
                redis_service.set(key, {"lat": None, "lon": None}, ttl_seconds=86400) # 1 day for misses
                return None, None
    except Exception as e:
        print(f"[GEOCODE] ✗ Nominatim failed for '{clean}': {e}")

    redis_service.set(key, {"lat": None, "lon": None}, ttl_seconds=86400)
    return None, None


def is_in_kerala(lat: float, lon: float) -> bool:
    """Check if coordinates fall within Kerala's bounding box."""
    return (KERALA_LAT_MIN <= lat <= KERALA_LAT_MAX and
            KERALA_LON_MIN <= lon <= KERALA_LON_MAX)


def backfill_missing_coordinates() -> dict:
    """
    Find all properties with missing/zero lat/lon and geocode them.
    Uses cleaned location + Kerala city extraction.
    """
    print("[GEOCODE BACKFILL] Starting...")

    try:
        res1 = (
            supabase.table("properties")
            .select("id, location, district, title")
            .is_("latitude", "null")
            .limit(200)
            .execute()
        )
        res2 = (
            supabase.table("properties")
            .select("id, location, district, title")
            .eq("latitude", 0)
            .limit(200)
            .execute()
        )
        missing = (res1.data or []) + (res2.data or [])
        seen_ids = set()
        unique = []
        for p in missing:
            if p["id"] not in seen_ids:
                seen_ids.add(p["id"])
                unique.append(p)
        missing = unique
    except Exception as e:
        print(f"[GEOCODE BACKFILL] Query failed: {e}")
        return {"attempted": 0, "updated": 0, "failed": 0}

    if not missing:
        print("[GEOCODE BACKFILL] All properties have coordinates. ✓")
        return {"attempted": 0, "updated": 0, "failed": 0}

    print(f"[GEOCODE BACKFILL] Found {len(missing)} properties to geocode.")

    updated = 0
    failed = 0

    for prop in missing:
        loc = prop.get("location", "")
        district = prop.get("district", "")
        title = prop.get("title", "")
        prop_id = prop["id"]

        # Try location field first
        lat, lon = geocode_kerala(loc)

        # Fallback: try district
        if not lat and district:
            lat, lon = geocode_kerala(district)

        # Fallback: try to extract city from title
        if not lat and title:
            lat, lon = geocode_kerala(title)

        if lat and lon:
            try:
                # Also clean the location field while we're at it
                clean_loc = _clean_location(loc)
                update_data = {"latitude": lat, "longitude": lon}
                if clean_loc and len(clean_loc) >= 3 and clean_loc != loc:
                    update_data["location"] = clean_loc

                supabase.table("properties").update(update_data).eq("id", prop_id).execute()
                updated += 1
                print(f"[GEOCODE BACKFILL] ✓ id={prop_id} '{loc[:40]}' → ({lat:.4f}, {lon:.4f})")
            except Exception as e:
                print(f"[GEOCODE BACKFILL] ✗ Update failed id={prop_id}: {e}")
                failed += 1
        else:
            # Delete properties we absolutely cannot geocode (they're useless without location)
            try:
                supabase.table("properties").delete().eq("id", prop_id).execute()
                print(f"[GEOCODE BACKFILL] 🗑️ Deleted ungeocodable: id={prop_id} '{loc[:40]}'")
            except Exception:
                pass
            failed += 1

    stats = {"attempted": len(missing), "updated": updated, "failed": failed}
    print(f"[GEOCODE BACKFILL] Complete: {stats}")
    return stats
