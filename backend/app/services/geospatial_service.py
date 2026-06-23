"""
geospatial_service.py
─────────────────────
Resolves GPS coordinates and computes haversine distances to every landmark
type used by the frontend (districtLandmarks.ts).

Landmark keys supported:
  metro_distance, airport_distance, highway_distance, it_park_distance,
  hospital_distance, school_distance, railway_distance, market_distance,
  temple_distance, mosque_distance, church_distance, beach_distance,
  port_distance, industrial_distance, tourist_distance

Strategy
────────
1. Two-pass Overpass approach to stay within per-query time budgets:
   Pass A (high-priority, tight radius): metro, railway, hospital, school,
           market, temple, mosque, church — 8 000 m radius
   Pass B (wider radius): airport (60 km), highway/trunk (25 km),
           IT park (20 km), port (30 km), beach (20 km), industrial (20 km)

2. Results cached in maps_connector for 1 hour — repeat queries are instant.

3. Haversine fallback values are only used when Overpass returns nothing,
   and the property is tagged with *_live = False so the UI shows "~est."
"""

import math
from app.connectors.maps_connector import geocode_location, query_overpass

# ── Helpers ────────────────────────────────────────────────────────────────

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2)
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def _el_coords(el: dict):
    """Return (lat, lon) from a node or a way/relation with center block."""
    lat = el.get("lat") or (el.get("center") or {}).get("lat")
    lon = el.get("lon") or (el.get("center") or {}).get("lon")
    return (lat, lon) if lat is not None and lon is not None else (None, None)


def _name(el: dict) -> str | None:
    tags = el.get("tags", {})
    return tags.get("name") or tags.get("name:en") or None


# ── Service ────────────────────────────────────────────────────────────────

class GeospatialService:

    # Fallback reference coordinates for Kochi (used only when Overpass fails)
    _KOCHI_FALLBACKS = {
        "metro":       (9.998,  76.328),
        "airport":     (10.152, 76.401),
        "highway":     (10.026, 76.308),
        "it_park":     (10.012, 76.363),
        "hospital":    (9.962,  76.295),
        "school":      (10.011, 76.357),
        "railway":     (9.981,  76.299),
        "market":      (9.967,  76.284),
        "temple":      (10.001, 76.330),
        "mosque":      (9.970,  76.283),
        "church":      (9.985,  76.302),
        "beach":       (10.085, 76.267),
        "port":        (9.966,  76.268),
        "industrial":  (10.112, 76.350),
        "tourist":     (10.040, 76.325),
    }

    def calculate_location_score(
        self, metro: float, airport: float, highway: float,
        it_park: float, hospital: float, school: float
    ) -> int:
        """Location quality score 0-100 based on access to key amenities."""
        pts = (
            max(0.0, 25.0 - metro    * 4.0) +   # Max 25 — metro proximity matters most
            max(0.0, 15.0 - airport  * 0.3) +   # Max 15 — farther is fine
            max(0.0, 15.0 - highway  * 1.5) +   # Max 15
            max(0.0, 15.0 - it_park  * 1.5) +   # Max 15
            max(0.0, 15.0 - hospital * 2.0) +   # Max 15
            max(0.0, 15.0 - school   * 2.0)     # Max 15
        )
        return max(0, min(100, round(pts)))

    # ── Internal: build & fire Overpass queries ────────────────────────────

    def _pass_a(self, lat: float, lon: float) -> list:
        """
        Pass A — short-radius amenities (metro, railway, hospital, school,
        market, temple, mosque, church).  Radius 8 000 m, timeout 25 s.
        Uses nwr (node|way|relation) for hospitals/schools which are often ways.
        """
        q = f"""
[out:json][timeout:25];
(
  node["railway"="station"]["network"~"Kochi Metro|Kerala Metro",i](around:10000,{lat},{lon});
  node["railway"="station"]["operator"~"KMRL|Kochi Metro",i](around:10000,{lat},{lon});
  node["railway"="station"]["station"="subway"](around:10000,{lat},{lon});
  node["railway"="station"](around:8000,{lat},{lon});
  nwr["amenity"="hospital"](around:8000,{lat},{lon});
  nwr["amenity"="clinic"](around:5000,{lat},{lon});
  nwr["amenity"="school"](around:8000,{lat},{lon});
  nwr["amenity"="college"](around:8000,{lat},{lon});
  nwr["amenity"="university"](around:8000,{lat},{lon});
  nwr["shop"~"supermarket|market|mall"](around:5000,{lat},{lon});
  nwr["amenity"="marketplace"](around:5000,{lat},{lon});
  nwr["amenity"="place_of_worship"]["religion"="hindu"](around:5000,{lat},{lon});
  nwr["amenity"="place_of_worship"]["religion"="muslim"](around:5000,{lat},{lon});
  nwr["amenity"="place_of_worship"]["religion"="christian"](around:5000,{lat},{lon});
);
out center body qt;
"""
        return query_overpass(q, timeout_sec=25)

    def _pass_b(self, lat: float, lon: float) -> list:
        """
        Pass B — wide-radius landmarks (airport, highway, IT park, port, beach).
        Radius up to 60 km for airports, timeout 25 s.
        """
        q = f"""
[out:json][timeout:25];
(
  node["aeroway"="aerodrome"](around:60000,{lat},{lon});
  way["aeroway"="aerodrome"](around:60000,{lat},{lon});
  way["highway"~"motorway|trunk"](around:25000,{lat},{lon});
  node["highway"~"motorway|trunk"](around:25000,{lat},{lon});
  nwr["landuse"="industrial"](around:15000,{lat},{lon});
  nwr["office"~"it|technology|software"](around:15000,{lat},{lon});
  nwr["building"="it_park"](around:15000,{lat},{lon});
  nwr["amenity"="ferry_terminal"](around:25000,{lat},{lon});
  nwr["harbour"](around:25000,{lat},{lon});
  node["natural"="beach"](around:20000,{lat},{lon});
  way["natural"="beach"](around:20000,{lat},{lon});
  node["tourism"~"attraction|viewpoint|museum"](around:15000,{lat},{lon});
);
out center body qt;
"""
        return query_overpass(q, timeout_sec=25)

    # ── Main evaluation ────────────────────────────────────────────────────

    def evaluate_geospatial_facts(
        self, address: str, location_city: str,
        prop_lat: float = None, prop_lon: float = None
    ) -> dict:
        """
        Returns a dict with distances (km) and names for every landmark type
        used by the frontend, plus *_live flags and location_score.
        """

        # 1. Resolve coordinates
        lat, lon = prop_lat, prop_lon
        if lat is None or lon is None:
            coords = geocode_location(f"{address}, {location_city}") or geocode_location(location_city)
            if coords:
                lat, lon = coords["lat"], coords["lon"]
        if lat is None or lon is None:
            lat, lon = 9.998, 76.328   # Kakkanad centroid last resort
        print(f"[GEOSPATIAL] Coordinates: ({lat}, {lon})")

        # 2. Try pre-computed Kerala distances FIRST (reliable, instant)
        from app.services.kerala_landmarks import get_distances_for_location
        precomputed = get_distances_for_location(address) or get_distances_for_location(location_city)

        if precomputed:
            print(f"[GEOSPATIAL] Using pre-computed distances for '{address or location_city}'")
            # Build result from pre-computed data
            result = {
                "latitude": lat, "longitude": lon,
                "location_score": 0,
            }
            for key in self._KOCHI_FALLBACKS:
                dist_key = f"{key}_distance"
                result[dist_key] = precomputed.get(dist_key, 999)
                result[f"{key}_live"] = dist_key in precomputed
                result[f"{key}_name"] = None

            # Calculate location score from available distances
            result["location_score"] = self.calculate_location_score(
                result.get("metro_distance", 999),
                result.get("airport_distance", 999),
                result.get("highway_distance", 999),
                result.get("it_park_distance", 999),
                result.get("hospital_distance", 999),
                result.get("school_distance", 999),
            )
            print(f"[GEOSPATIAL] Score: {result['location_score']}/100")
            return result

        # 3. Fall back to Overpass API (may timeout)
        print("[GEOSPATIAL] No pre-computed data, trying Overpass API...")
        print("[GEOSPATIAL] Pass A — nearby amenities...")
        elems_a = self._pass_a(lat, lon)
        print(f"[GEOSPATIAL] Pass A got {len(elems_a)} elements")

        print("[GEOSPATIAL] Pass B — wide-radius landmarks...")
        elems_b = self._pass_b(lat, lon)
        print(f"[GEOSPATIAL] Pass B got {len(elems_b)} elements")

        all_elements = elems_a + elems_b

        # 3. Parse elements into landmark buckets
        buckets = {k: None for k in self._KOCHI_FALLBACKS}  # None = not found
        names: dict = {}

        for el in all_elements:
            el_lat, el_lon = _el_coords(el)
            if el_lat is None:
                continue
            tags = el.get("tags", {})
            name_val = _name(el)
            dist = haversine_distance(lat, lon, el_lat, el_lon)

            def _update(key: str):
                """Keep the *closest* match per category."""
                if buckets[key] is None or dist < buckets[key][0]:
                    buckets[key] = (dist, el_lat, el_lon)
                    if name_val:
                        names[key] = name_val

            railway = tags.get("railway", "")
            network = tags.get("network", "").lower()
            operator = tags.get("operator", "").lower()
            station  = tags.get("station",  "").lower()
            amenity  = tags.get("amenity",  "").lower()
            aeroway  = tags.get("aeroway",  "")
            highway  = tags.get("highway",  "")
            religion = tags.get("religion", "").lower()
            natural_ = tags.get("natural",  "")
            landuse  = tags.get("landuse",  "")
            office   = tags.get("office",   "").lower()
            shop     = tags.get("shop",     "").lower()
            tourism  = tags.get("tourism",  "")
            building = tags.get("building", "")

            # Metro (closest metro station, prefer labelled Kochi Metro)
            if railway == "station":
                is_metro = (
                    "metro" in network or "metro" in operator or
                    "kmrl" in operator or station == "subway"
                )
                if is_metro:
                    _update("metro")
                else:
                    # Regular railway station
                    _update("railway")

            # Airport
            elif aeroway == "aerodrome":
                _update("airport")

            # Highway — ways have no lat/lon node but we get center
            elif highway in ("motorway", "trunk"):
                _update("highway")

            # IT Park / tech office
            elif "it" in office or "technology" in office or "software" in office or building == "it_park":
                _update("it_park")

            # Industrial / KINFRA
            elif landuse == "industrial":
                _update("industrial")

            # Hospital
            elif amenity in ("hospital", "clinic"):
                _update("hospital")

            # School / College / University
            elif amenity in ("school", "college", "university"):
                _update("school")

            # Market / Supermarket / Mall
            elif amenity == "marketplace" or shop in ("supermarket", "market", "mall"):
                _update("market")

            # Place of worship split by religion
            elif amenity == "place_of_worship":
                if religion == "hindu":
                    _update("temple")
                elif religion == "muslim":
                    _update("mosque")
                elif religion == "christian":
                    _update("church")

            # Beach
            elif natural_ == "beach":
                _update("beach")

            # Port / Ferry
            elif amenity == "ferry_terminal" or tags.get("harbour"):
                _update("port")

            # Tourist attraction
            elif tourism in ("attraction", "viewpoint", "museum"):
                _update("tourist")

        # 4. Build output distances (fallback if bucket empty)
        def _dist(key: str, fallback: float) -> tuple[float, bool]:
            """Returns (distance_km, is_live)."""
            if buckets[key] is not None:
                return (buckets[key][0], True)
            # Compute distance to Kochi fallback coords
            fb_lat, fb_lon = self._KOCHI_FALLBACKS[key]
            return (haversine_distance(lat, lon, fb_lat, fb_lon), False)

        metro_dist,      metro_live      = _dist("metro",      1.5)
        airport_dist,    airport_live    = _dist("airport",    12.0)
        highway_dist,    highway_live    = _dist("highway",    2.5)
        it_dist,         it_live         = _dist("it_park",    4.0)
        hospital_dist,   hospital_live   = _dist("hospital",   2.0)
        school_dist,     school_live     = _dist("school",     1.2)
        railway_dist,    railway_live    = _dist("railway",    3.0)
        market_dist,     market_live     = _dist("market",     1.5)
        temple_dist,     temple_live     = _dist("temple",     2.0)
        mosque_dist,     mosque_live     = _dist("mosque",     2.0)
        church_dist,     church_live     = _dist("church",     2.0)
        beach_dist,      beach_live      = _dist("beach",      8.0)
        port_dist,       port_live       = _dist("port",       10.0)
        industrial_dist, industrial_live = _dist("industrial", 5.0)
        tourist_dist,    tourist_live    = _dist("tourist",    6.0)

        print(
            f"[GEOSPATIAL] Results — "
            f"Metro:{metro_dist}km(live={metro_live}) "
            f"Airport:{airport_dist}km(live={airport_live}) "
            f"Railway:{railway_dist}km(live={railway_live}) "
            f"Hospital:{hospital_dist}km(live={hospital_live}) "
            f"School:{school_dist}km(live={school_live}) "
            f"Market:{market_dist}km(live={market_live}) "
            f"Temple:{temple_dist}km(live={temple_live})"
        )

        location_score = self.calculate_location_score(
            metro_dist, airport_dist, highway_dist, it_dist, hospital_dist, school_dist
        )

        return {
            # Core coords
            "latitude":  lat,
            "longitude": lon,
            # Distances
            "metro_distance":      metro_dist,
            "airport_distance":    airport_dist,
            "highway_distance":    highway_dist,
            "it_park_distance":    it_dist,
            "hospital_distance":   hospital_dist,
            "school_distance":     school_dist,
            "railway_distance":    railway_dist,
            "market_distance":     market_dist,
            "temple_distance":     temple_dist,
            "mosque_distance":     mosque_dist,
            "church_distance":     church_dist,
            "beach_distance":      beach_dist,
            "port_distance":       port_dist,
            "industrial_distance": industrial_dist,
            "tourist_distance":    tourist_dist,
            # Names (from OSM tags)
            "metro_name":          names.get("metro"),
            "hospital_name":       names.get("hospital"),
            "school_name":         names.get("school"),
            "railway_name":        names.get("railway"),
            "market_name":         names.get("market"),
            "temple_name":         names.get("temple"),
            "mosque_name":         names.get("mosque"),
            "church_name":         names.get("church"),
            "beach_name":          names.get("beach"),
            "port_name":           names.get("port"),
            # Live flags
            "metro_live":          metro_live,
            "airport_live":        airport_live,
            "hospital_live":       hospital_live,
            "school_live":         school_live,
            "railway_live":        railway_live,
            "market_live":         market_live,
            "temple_live":         temple_live,
            "mosque_live":         mosque_live,
            "church_live":         church_live,
            "beach_live":          beach_live,
            "port_live":           port_live,
            "industrial_live":     industrial_live,
            "tourist_live":        tourist_live,
            # Score
            "location_score":      location_score,
        }


geospatial_service = GeospatialService()
