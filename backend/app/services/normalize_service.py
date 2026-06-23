"""
Property Normalizer
Standardizes raw scraped property values into a clean, consistent schema.
Adds geocoding via Nominatim to populate latitude/longitude.
"""

import re
import time
import json
import urllib.request
import urllib.parse
from typing import Optional

USER_AGENT = "LAIS/2.0 (Land Acquisition Intelligence System; contact: admin@lais.io)"


# ──────────────────────────────────────────────────────────────────────────────
# Indian State/District Resolver
# ──────────────────────────────────────────────────────────────────────────────
KERALA_CITIES = {
    "kochi", "cochin", "ernakulam", "thiruvananthapuram", "trivandrum",
    "kozhikode", "calicut", "thrissur", "malappuram", "kannur", "kollam",
    "palakkad", "alappuzha", "allepey", "kottayam", "idukki", "wayanad",
    "kasaragod", "pathanamthitta", "kakkanad", "aluva", "angamaly",
    "perumbavoor", "nedumbassery", "cherai", "vypin", "kalamassery",
    "edappally", "palarivattom", "maradu", "tripunithura", "fort kochi",
    "mattancherry", "chalakudy", "guruvayur", "kunnamkulam",
}

# Kerala district mapping
KERALA_DISTRICTS = {
    "kochi": "Ernakulam", "cochin": "Ernakulam", "ernakulam": "Ernakulam",
    "kakkanad": "Ernakulam", "aluva": "Ernakulam", "angamaly": "Ernakulam",
    "perumbavoor": "Ernakulam", "nedumbassery": "Ernakulam", "cherai": "Ernakulam",
    "vypin": "Ernakulam", "kalamassery": "Ernakulam", "edappally": "Ernakulam",
    "palarivattom": "Ernakulam", "maradu": "Ernakulam", "tripunithura": "Ernakulam",
    "fort kochi": "Ernakulam", "mattancherry": "Ernakulam",
    "thiruvananthapuram": "Thiruvananthapuram", "trivandrum": "Thiruvananthapuram",
    "kozhikode": "Kozhikode", "calicut": "Kozhikode",
    "thrissur": "Thrissur", "chalakudy": "Thrissur", "guruvayur": "Thrissur",
    "malappuram": "Malappuram", "kannur": "Kannur", "kollam": "Kollam",
    "palakkad": "Palakkad", "alappuzha": "Alappuzha", "allepey": "Alappuzha",
    "kottayam": "Kottayam", "idukki": "Idukki", "wayanad": "Wayanad",
    "kasaragod": "Kasaragod", "pathanamthitta": "Pathanamthitta",
}


def _resolve_state_district(location: str) -> tuple:
    """Returns (state='Kerala', district) based on location keywords."""
    loc_lower = location.lower().strip()

    # Check against known Kerala locations
    for city, district in KERALA_DISTRICTS.items():
        if city in loc_lower:
            return "Kerala", district

    # Any Kerala city match
    for city in KERALA_CITIES:
        if city in loc_lower:
            return "Kerala", location.title()

    # Default — everything is Kerala for this platform
    return "Kerala", location.title()


# ──────────────────────────────────────────────────────────────────────────────
# Geocoder (Nominatim)
# ──────────────────────────────────────────────────────────────────────────────
_geocode_cache: dict = {}

def _geocode(location: str) -> tuple[Optional[float], Optional[float]]:
    """
    Resolves a location string to (latitude, longitude) using Nominatim.
    Returns (None, None) on failure. Caches results in-memory.
    """
    key = location.lower().strip()
    if key in _geocode_cache:
        return _geocode_cache[key]

    search_q = f"{location}, India"
    url = (
        "https://nominatim.openstreetmap.org/search?"
        + urllib.parse.urlencode({"q": search_q, "format": "json", "limit": 1})
    )
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=8) as res:
            data = json.loads(res.read())
        if data:
            lat = float(data[0]["lat"])
            lon = float(data[0]["lon"])
            _geocode_cache[key] = (lat, lon)
            print(f"[NORMALIZER] Geocoded '{location}' → ({lat:.4f}, {lon:.4f})")
            time.sleep(1.1)  # Nominatim rate limit: 1 req/sec
            return lat, lon
    except Exception as e:
        print(f"[NORMALIZER] Geocoding failed for '{location}': {e}")

    _geocode_cache[key] = (None, None)
    return None, None


# ──────────────────────────────────────────────────────────────────────────────
# Area Parser
# ──────────────────────────────────────────────────────────────────────────────
def _parse_area_sqft(area_str: str) -> float:
    """Converts various area strings to a canonical sqft float for comparison."""
    area_lower = area_str.lower().strip()
    try:
        num_match = re.search(r"[\d.]+", area_lower)
        if not num_match:
            return 0.0
        val = float(num_match.group())

        if "acre" in area_lower:
            return val * 43560
        elif "cent" in area_lower or "guntha" in area_lower or "gunta" in area_lower:
            return val * 435.6
        elif "sqft" in area_lower or "sq.ft" in area_lower or "sq ft" in area_lower:
            return val
        elif "sqm" in area_lower or "sq.m" in area_lower:
            return val * 10.764
        else:
            return val
    except Exception:
        return 0.0


# ──────────────────────────────────────────────────────────────────────────────
# Price Sanitizer
# ──────────────────────────────────────────────────────────────────────────────
def _parse_price(raw) -> int:
    """Converts price to integer INR. Handles lakh/crore strings."""
    if isinstance(raw, (int, float)):
        return int(raw)
    if isinstance(raw, str):
        s = raw.lower().replace(",", "")
        match = re.search(r"[\d.]+", s)
        if not match:
            return 0
        val = float(match.group())
        if "crore" in s or "cr" in s:
            return int(val * 10_000_000)
        elif "lakh" in s or "lac" in s or "l" in s:
            return int(val * 100_000)
        return int(val)
    return 0


# ──────────────────────────────────────────────────────────────────────────────
# Main Normalizer
# ──────────────────────────────────────────────────────────────────────────────
class NormalizeService:
    def normalize_property(self, raw_prop: dict) -> dict:
        """
        Standardizes raw scraped property values into a clean normalized schema.
        Populates latitude/longitude via Nominatim geocoding.
        """
        title = (raw_prop.get("title") or "Unnamed Property").strip()
        location = (raw_prop.get("location") or "Kochi").strip()

        # Clean location: remove RSS junk like "for Sale Below", "under ₹X"
        import re
        location = re.sub(r'(?i)\s+(for\s+sale|below|under|above|starting|from)\b.*$', '', location)
        location = re.sub(r'(?i)^\d+\s*(plots?|lands?)\s+(for\s+sale\s+)?in\s+', '', location)
        location = re.sub(r'[₹/].*$', '', location)
        location = re.sub(r'\s+', ' ', location).strip()

        # If location is still junk, extract Kerala city from raw location or title
        if len(location) < 3:
            kerala_fallback = [
                "Kochi", "Kakkanad", "Ernakulam", "Thiruvananthapuram", "Trivandrum",
                "Kozhikode", "Calicut", "Thrissur", "Kannur", "Kollam", "Palakkad",
                "Malappuram", "Kottayam", "Alappuzha", "Wayanad", "Aluva", "Edappally",
            ]
            raw_loc = raw_prop.get("location", "") + " " + title
            for city in kerala_fallback:
                if city.lower() in raw_loc.lower():
                    location = city
                    break
            if len(location) < 3:
                location = "Kochi"

        price = _parse_price(raw_prop.get("price", 0))

        area_raw = str(raw_prop.get("area") or "Unknown").strip()
        area = area_raw if area_raw else "Unknown"
        area_sqft = _parse_area_sqft(area)

        # Property type normalization
        raw_type = str(raw_prop.get("property_type") or "Land").strip().lower()
        if any(kw in raw_type for kw in ["plot", "land", "site", "cent", "acre"]):
            property_type = "Land"
        elif any(kw in raw_type for kw in ["villa", "house", "bungalow", "independent"]):
            property_type = "Villa"
        elif any(kw in raw_type for kw in ["apartment", "flat", "bhk"]):
            property_type = "Apartment"
        elif any(kw in raw_type for kw in ["commercial", "shop", "office", "warehouse"]):
            property_type = "Commercial"
        else:
            property_type = "Land"

        # State/district resolution
        state, district = _resolve_state_district(location)

        # Geocoding
        lat, lon = _geocode(location)

        return {
            "source": raw_prop.get("source") or "Unknown",
            "source_id": raw_prop.get("source_id") or "",
            "title": title,
            "location": location,
            "district": district,
            "state": state,
            "price": price,
            "area": area,
            "area_sqft": area_sqft,
            "property_type": property_type,
            "listing_url": (raw_prop.get("listing_url") or "").strip(),
            "latitude": lat,
            "longitude": lon,
        }


normalize_service = NormalizeService()
