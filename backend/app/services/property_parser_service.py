"""
Property Parser Service
Pure regex extraction — ZERO LLM calls.

Parses RSS headline strings like:
  "Residential land / Plot for sale in Kakkanad West Kochi - 145 Sqyd"
  "3 BHK Villa for Sale in Whitefield, Bangalore | 1800 sqft"
  "5 Cents Land Near Metro Station Ernakulam"

Into structured dicts:
  {"title", "location", "area", "property_type", "city", "district"}
"""

import re
from typing import Optional

# ─────────────────────────────────────────────────────────────────────────────
# Compiled Regex Patterns
# ─────────────────────────────────────────────────────────────────────────────

# Area patterns — ordered from most specific to least
_AREA_PATTERNS = [
    # "145 Sqyd" / "145 sq yd" / "145 sq.yd"
    re.compile(r"(\d[\d.,]*)\s*(?:sq\.?\s*yd|sqyd|square\s*yard)", re.I),
    # "5 Cents" / "10.5 cents"
    re.compile(r"(\d[\d.,]*)\s*(?:cents?|guntha|gunta)", re.I),
    # "0.5 Acre" / "1.5 Acres"
    re.compile(r"(\d[\d.,]*)\s*(?:acres?)", re.I),
    # "1200 sqft" / "1200 sq.ft" / "1200 sq ft" / "1200 Sq.Ft"
    re.compile(r"(\d[\d.,]*)\s*(?:sq\.?\s*ft|sqft|square\s*feet|sft)", re.I),
    # "200 sqm" / "200 sq.m"
    re.compile(r"(\d[\d.,]*)\s*(?:sq\.?\s*m|sqm|square\s*met)", re.I),
    # "3 Grounds" (Tamil Nadu unit)
    re.compile(r"(\d[\d.,]*)\s*(?:grounds?)", re.I),
]

# Property type patterns
_TYPE_LAND = re.compile(
    r"\b(land|plot|site|vacant\s+land|open\s+plot|residential\s+plot|"
    r"agricultural\s+land|farm\s+land|na\s+plot|layout\s+plot)\b", re.I
)
_TYPE_VILLA = re.compile(
    r"\b(villa|bungalow|independent\s+house|row\s+house|duplex\s+house)\b", re.I
)
_TYPE_APARTMENT = re.compile(
    r"\b(\d\s*bhk|apartment|flat|studio|penthouse|2bhk|3bhk|4bhk)\b", re.I
)
_TYPE_COMMERCIAL = re.compile(
    r"\b(commercial|office\s+space|shop|showroom|warehouse|godown|industrial)\b", re.I
)

# Price patterns — INR amounts in headlines
_PRICE_PATTERNS = [
    # "₹45 Lakhs" / "Rs 45 L" / "INR 45 Lakh" / "@ 85 Lakhs"
    re.compile(r"(?:₹|rs\.?\s*|inr\s*|@\s*)(\d[\d.,]*)\s*(crore|cr|lakhs?|lac|l)\b", re.I),
    # "45 Lakhs" / "1.5 Crores" / "45 Lakh" standalone
    re.compile(r"\b(\d[\d.,]*)\s*(crores?|cr|lakhs?|lac)\b", re.I),
    # "₹4500000" / "Rs 4500000" — raw digit
    re.compile(r"(?:₹|rs\.?\s*|inr\s*)(\d{5,})", re.I),
]

# Location extraction — after "in", "at", "near", "|" separators
_LOCATION_AFTER_IN = re.compile(
    r"(?:\bin\b|\bat\b|\bnear\b|\bin\s+the\b)\s+([A-Z][A-Za-z\s,]+?)(?:\s*[-|,]|\s*\d|\s*$)",
    re.I,
)
_LOCATION_AFTER_PIPE = re.compile(r"\|\s*([A-Za-z\s,]+?)(?:\s*\||\s*₹|\s*Rs|\s*$)", re.I)

# Strip source attribution like " - 99acres" / " - MagicBricks.com"
_SOURCE_SUFFIX = re.compile(r"\s*[-–|]\s*(?:99acres|magicbricks|housing\.com|nobroker|makaan|commonfloor|realty|com)\b.*$", re.I)

# Indian city → (state, district) lookup
CITY_MAP = {
    "kochi": ("Kerala", "Ernakulam"),
    "cochin": ("Kerala", "Ernakulam"),
    "ernakulam": ("Kerala", "Ernakulam"),
    "kakkanad": ("Kerala", "Ernakulam"),
    "edappally": ("Kerala", "Ernakulam"),
    "aluva": ("Kerala", "Ernakulam"),
    "perumbavoor": ("Kerala", "Ernakulam"),
    "angamaly": ("Kerala", "Ernakulam"),
    "thrissur": ("Kerala", "Thrissur"),
    "thiruvananthapuram": ("Kerala", "Thiruvananthapuram"),
    "trivandrum": ("Kerala", "Thiruvananthapuram"),
    "kozhikode": ("Kerala", "Kozhikode"),
    "calicut": ("Kerala", "Kozhikode"),
    "malappuram": ("Kerala", "Malappuram"),
    "kannur": ("Kerala", "Kannur"),
    "kollam": ("Kerala", "Kollam"),
    "palakkad": ("Kerala", "Palakkad"),
    "alappuzha": ("Kerala", "Alappuzha"),
    "kottayam": ("Kerala", "Kottayam"),
    "idukki": ("Kerala", "Idukki"),
    "wayanad": ("Kerala", "Wayanad"),
    "kasaragod": ("Kerala", "Kasaragod"),
    "bangalore": ("Karnataka", "Bengaluru Urban"),
    "bengaluru": ("Karnataka", "Bengaluru Urban"),
    "whitefield": ("Karnataka", "Bengaluru Urban"),
    "electronic city": ("Karnataka", "Bengaluru Urban"),
    "mysuru": ("Karnataka", "Mysuru"),
    "mysore": ("Karnataka", "Mysuru"),
    "hubli": ("Karnataka", "Dharwad"),
    "mangalore": ("Karnataka", "Dakshina Kannada"),
    "mangaluru": ("Karnataka", "Dakshina Kannada"),
    "chennai": ("Tamil Nadu", "Chennai"),
    "coimbatore": ("Tamil Nadu", "Coimbatore"),
    "madurai": ("Tamil Nadu", "Madurai"),
    "trichy": ("Tamil Nadu", "Tiruchirappalli"),
    "hyderabad": ("Telangana", "Hyderabad"),
    "secunderabad": ("Telangana", "Hyderabad"),
    "gachibowli": ("Telangana", "Hyderabad"),
    "kondapur": ("Telangana", "Hyderabad"),
    "warangal": ("Telangana", "Warangal"),
    "pune": ("Maharashtra", "Pune"),
    "mumbai": ("Maharashtra", "Mumbai"),
    "thane": ("Maharashtra", "Thane"),
    "nagpur": ("Maharashtra", "Nagpur"),
    "delhi": ("Delhi", "New Delhi"),
    "noida": ("Uttar Pradesh", "Gautam Buddh Nagar"),
    "gurgaon": ("Haryana", "Gurugram"),
    "gurugram": ("Haryana", "Gurugram"),
    "ahmedabad": ("Gujarat", "Ahmedabad"),
    "surat": ("Gujarat", "Surat"),
    "jaipur": ("Rajasthan", "Jaipur"),
    "lucknow": ("Uttar Pradesh", "Lucknow"),
    "kolkata": ("West Bengal", "Kolkata"),
    "bhubaneswar": ("Odisha", "Khordha"),
    "chandigarh": ("Chandigarh", "Chandigarh"),
}


# ─────────────────────────────────────────────────────────────────────────────
# Public API
# ─────────────────────────────────────────────────────────────────────────────

class PropertyParserService:
    """Zero-LLM regex extractor for Indian property listings."""

    def parse(self, headline: str, fallback_location: str = "") -> Optional[dict]:
        """
        Parse a raw property headline into structured fields.
        Returns None if parsing confidence is too low (not a real property listing).
        """
        if not headline:
            return None

        # Strip source attribution suffixes
        clean = _SOURCE_SUFFIX.sub("", headline).strip()

        property_type = self._extract_type(clean)
        area = self._extract_area(clean)
        location = self._extract_location(clean, fallback_location)
        price = self._extract_price(clean)
        city, state, district = self._resolve_geo(location)
        title = self._build_title(property_type, area, location)
        source_id = f"prop-{city[:3].lower()}-{abs(hash(headline)) % 99999}"

        # Confidence gate: must have at minimum a property_type
        if not property_type:
            return None

        return {
            "title": title,
            "location": location or fallback_location,
            "city": city,
            "district": district,
            "state": state,
            "area": area,
            "property_type": property_type,
            "price": price,
            "source_id": source_id,
            "raw_headline": headline,
        }

    # ── Private Helpers ───────────────────────────────────────────────────────

    def _extract_type(self, text: str) -> str:
        if _TYPE_APARTMENT.search(text):
            return "Apartment"
        if _TYPE_VILLA.search(text):
            return "Villa"
        if _TYPE_COMMERCIAL.search(text):
            return "Commercial"
        if _TYPE_LAND.search(text):
            return "Land"
        # Weak fallback — "for sale" with no type clue
        if re.search(r"for\s+sale", text, re.I):
            return "Land"
        return ""

    def _extract_area(self, text: str) -> str:
        for pattern in _AREA_PATTERNS:
            m = pattern.search(text)
            if m:
                raw_num = m.group(1).replace(",", "")
                unit_match = re.search(
                    r"(sq\.?\s*yd|sqyd|cents?|guntha|gunta|acres?|sq\.?\s*ft|sqft|sft|sq\.?\s*m|sqm|grounds?|square\s*\w+)",
                    m.group(0), re.I
                )
                unit = unit_match.group(0).strip() if unit_match else ""
                return f"{raw_num} {unit}".strip()
        return ""

    def _extract_location(self, text: str, fallback: str) -> str:
        # Try "in <Location>" pattern first
        m = _LOCATION_AFTER_IN.search(text)
        if m:
            loc = m.group(1).strip().strip(",").strip()
            if len(loc) > 3:
                return loc

        # Try after pipe "|"
        m = _LOCATION_AFTER_PIPE.search(text)
        if m:
            loc = m.group(1).strip().strip(",").strip()
            if len(loc) > 3:
                return loc

        # Look for known city names directly in the text
        text_lower = text.lower()
        for city in CITY_MAP:
            if city in text_lower:
                # Extract surrounding context (5 words around city)
                idx = text_lower.find(city)
                snippet = text[max(0, idx - 20):idx + len(city) + 30].strip()
                return snippet.strip(",.-").strip()

        return fallback

    def _extract_price(self, text: str) -> int:
        for pattern in _PRICE_PATTERNS:
            m = pattern.search(text)
            if m:
                groups = m.groups()
                num_str = groups[0].replace(",", "")
                try:
                    val = float(num_str)
                except ValueError:
                    continue
                unit = groups[1].lower().strip() if (len(groups) >= 2 and groups[1]) else ""
                if unit.startswith("cr"):      # crore, crores, cr
                    return int(val * 10_000_000)
                elif unit.startswith("l"):     # lakh, lakhs, lac, l
                    return int(val * 100_000)
                return int(val)
        return 0

    def _resolve_geo(self, location: str) -> tuple:
        """Returns (city, state, district) from location string."""
        if not location:
            return ("", "India", "")
        loc_lower = location.lower()
        for city_key, (state, district) in CITY_MAP.items():
            if city_key in loc_lower:
                return (city_key.title(), state, district)
        # Fallback: use first word as city
        words = location.split()
        return (words[0] if words else "", "India", location.title())

    def _build_title(self, property_type: str, area: str, location: str) -> str:
        """Build a clean, realistic property title."""
        import re as _re
        import random

        # Clean location of any RSS junk
        loc = location or ""
        loc = _re.sub(r'(?i)\s*(for sale|below|under|above|starting).*$', '', loc)
        loc = _re.sub(r'(?i)^\d+\s*(plots?|lands?)\s+(for\s+sale\s+)?in\s+', '', loc)
        loc = _re.sub(r'[₹/\d,]+.*$', '', loc)
        loc = _re.sub(r'\s+', ' ', loc).strip()

        if len(loc) < 3:
            loc = "Kerala"

        # Build a natural-sounding title
        descriptors = [
            "Prime", "Premium", "Residential", "Investment",
            "Well-Located", "Corner", "Main Road", "Scenic",
        ]
        desc = random.choice(descriptors)

        prop = property_type or "Land"

        if area and area != "Unknown" and area != "10 cents":
            return f"{desc} {prop} ({area}) in {loc}"
        else:
            return f"{desc} {prop} in {loc}"


property_parser_service = PropertyParserService()
