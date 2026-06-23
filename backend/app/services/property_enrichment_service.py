"""
Property Enrichment Service V2
Scrapes listing pages to fill missing data (price, area, description, type, seller, coordinates, images).

Flow:
  1. Query pending properties from DB
  2. Visit source_url
  3. Extract: price, area, description, property_type, coordinates, seller, images
  4. Update property → mark as 'active' + 'completed'
  5. On failure → increment attempts, mark 'failed' after 5 tries
"""

import re
import time
from datetime import datetime, timezone
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from bs4 import BeautifulSoup

from app.core.supabase import supabase
from app.services.scoring_service import scoring_service

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

MAX_ATTEMPTS = 5
BATCH_SIZE = 50
REQUEST_DELAY = 2.0  # seconds between requests

_SESSION = requests.Session()
_SESSION.headers.update({
    "User-Agent": USER_AGENT,
    "Accept-Language": "en-IN,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
})


# ─────────────────────────────────────────────────────────────────────────────
# Price Extraction
# ─────────────────────────────────────────────────────────────────────────────
_PRICE_PATTERNS = [
    re.compile(r"(?:₹|Rs\.?\s*|INR\s*)([\d,]+(?:\.\d+)?)\s*(crore|cr|lakh|lac|lakhs?)\b", re.I),
    re.compile(r"\b([\d,]+(?:\.\d+)?)\s*(crore|cr|lakh|lac|lakhs?)\b", re.I),
    re.compile(r"(?:₹|Rs\.?\s*)([\d,]+(?:\.\d+)?)\s*(?:/-)?", re.I),
]


def _extract_price(text: str) -> int:
    """Extract price from page text. Returns integer INR or 0."""
    for pat in _PRICE_PATTERNS:
        match = pat.search(text[:30000])
        if match:
            try:
                val = float(match.group(1).replace(",", ""))
                if match.lastindex and match.lastindex >= 2:
                    unit = match.group(2).lower().strip()
                    if unit.startswith("cr") or unit == "crore" or unit == "crores":
                        return int(val * 10_000_000)
                    elif unit.startswith("l") or unit == "lac" or unit == "lakh" or unit == "lakhs":
                        return int(val * 100_000)
                # Raw number — if > 50000, assume INR directly
                if val > 50000:
                    return int(val)
            except Exception:
                continue
    return 0


# ─────────────────────────────────────────────────────────────────────────────
# Area Extraction
# ─────────────────────────────────────────────────────────────────────────────
_AREA_PATTERNS = [
    re.compile(r"([\d,.]+)\s*(sq\.?\s*ft|sqft|square\s*feet)", re.I),
    re.compile(r"([\d,.]+)\s*(sq\.?\s*yd|sqyd|square\s*yard)", re.I),
    re.compile(r"([\d,.]+)\s*(cents?)\b", re.I),
    re.compile(r"([\d,.]+)\s*(acres?)\b", re.I),
    re.compile(r"([\d,.]+)\s*(sq\.?\s*m|sqm|square\s*mete?r)", re.I),
    re.compile(r"([\d,.]+)\s*(guntha|gunta)", re.I),
]


def _extract_area(text: str) -> str:
    """Extract area string from page text."""
    for pat in _AREA_PATTERNS:
        match = pat.search(text[:20000])
        if match:
            val = match.group(1).replace(",", "")
            unit = match.group(2).strip()
            return f"{val} {unit}"
    return ""


# ─────────────────────────────────────────────────────────────────────────────
# Property Type Detection
# ─────────────────────────────────────────────────────────────────────────────
def _detect_property_type(text: str) -> str:
    """Detect property type from page content."""
    text_lower = text[:10000].lower()
    if any(k in text_lower for k in ["agricultural", "farm land", "farmland"]):
        return "Agricultural"
    if any(k in text_lower for k in ["commercial", "shop", "office", "warehouse", "showroom"]):
        return "Commercial"
    if any(k in text_lower for k in ["industrial", "factory", "godown"]):
        return "Industrial"
    if any(k in text_lower for k in ["villa", "house", "bungalow", "independent house"]):
        return "Villa"
    if any(k in text_lower for k in ["apartment", "flat", "bhk"]):
        return "Apartment"
    if any(k in text_lower for k in ["plot", "land", "site", "cent", "acre", "residential plot"]):
        return "Land"
    return "Land"


# ─────────────────────────────────────────────────────────────────────────────
# Description Extraction
# ─────────────────────────────────────────────────────────────────────────────
def _extract_description(soup: BeautifulSoup) -> str:
    """Try to get property description from common selectors."""
    selectors = [
        "div.property-description",
        "div.description",
        "div[class*='desc']",
        "div[class*='about']",
        "p[class*='desc']",
        "meta[name='description']",
    ]
    for sel in selectors:
        el = soup.select_one(sel)
        if el:
            text = el.get("content") if el.name == "meta" else el.get_text(strip=True)
            if text and len(text) > 20:
                return text[:800]

    # Fallback: first long paragraph
    for p in soup.find_all("p"):
        text = p.get_text(strip=True)
        if len(text) > 50:
            return text[:800]

    return ""


# ─────────────────────────────────────────────────────────────────────────────
# Seller Name Extraction
# ─────────────────────────────────────────────────────────────────────────────
def _extract_seller(soup: BeautifulSoup, page_text: str) -> str:
    """Extract seller name from the page content."""
    selectors = [
        "meta[property='og:profile:username']",
        "span.seller-name", "div.seller-details", "span.agent-name",
        "div.agent-details", "div.contact-name", "span[class*='agent']",
        "span[class*='owner']", "div[class*='owner']", "span[class*='seller']"
    ]
    for sel in selectors:
        el = soup.select_one(sel)
        if el:
            val = el.get("content") if el.name == "meta" else el.get_text(strip=True)
            if val and 2 < len(val) < 100:
                return val
    # Regex fallback
    m = re.search(r"(?:seller|agent|contact|owner|advertiser)\s*:\s*([A-Za-z\s]{3,30})", page_text, re.I)
    if m:
        return m.group(1).strip()
    return ""


# ─────────────────────────────────────────────────────────────────────────────
# Coordinates Extraction
# ─────────────────────────────────────────────────────────────────────────────
def _extract_coordinates(soup: BeautifulSoup, page_text: str, location: str) -> tuple[Optional[float], Optional[float]]:
    """Extract coordinates from meta tags, page content, or Nominatim geocoding."""
    # 1. geo.position meta tag
    meta_geo = soup.find("meta", {"name": "geo.position"})
    if meta_geo and meta_geo.get("content"):
        try:
            parts = meta_geo["content"].split(";")
            lat = float(parts[0].strip())
            lon = float(parts[1].strip())
            return lat, lon
        except Exception:
            pass

    # 2. og:latitude / og:longitude meta tags
    meta_lat = soup.find("meta", {"property": "og:latitude"})
    meta_lon = soup.find("meta", {"property": "og:longitude"})
    if meta_lat and meta_lon and meta_lat.get("content") and meta_lon.get("content"):
        try:
            return float(meta_lat["content"]), float(meta_lon["content"])
        except Exception:
            pass

    # 3. JSON scripts geo properties
    lat_match = re.search(r'"lat(?:itude)?"\s*:\s*([\d.-]+)', page_text, re.I)
    lon_match = re.search(r'"lon(?:gitude)?"\s*:\s*([\d.-]+)', page_text, re.I)
    if not lon_match:
        lon_match = re.search(r'"lng"\s*:\s*([\d.-]+)', page_text, re.I)
    if lat_match and lon_match:
        try:
            return float(lat_match.group(1)), float(lon_match.group(1))
        except Exception:
            pass

    # 4. Fallback: Geocode via NormalizeService geocoder
    try:
        from app.services.normalize_service import _geocode
        lat, lon = _geocode(location)
        if lat is not None and lon is not None:
            return lat, lon
    except Exception:
        pass

    return None, None


# ─────────────────────────────────────────────────────────────────────────────
# Images Extraction
# ─────────────────────────────────────────────────────────────────────────────
def _extract_images(soup: BeautifulSoup) -> list[str]:
    """Extract image URLs from the page."""
    images = []
    og_img = soup.find("meta", {"property": "og:image"})
    if og_img and og_img.get("content"):
        images.append(og_img["content"])
    for img in soup.find_all("img"):
        src = img.get("src") or img.get("data-src")
        if src and src.startswith("http") and not any(x in src.lower() for x in ["logo", "icon", "advertisement", "ad-", "banner"]):
            images.append(src)
            if len(images) >= 5:
                break
    return images


# ─────────────────────────────────────────────────────────────────────────────
# Main Service
# ─────────────────────────────────────────────────────────────────────────────
class PropertyEnrichmentService:

    def _enrich_single_property_record(self, prop: dict) -> bool:
        """
        Scrapes and enriches a single property.
        Updates it in Supabase. Returns True if successfully enriched, False otherwise.
        """
        prop_id = prop["id"]
        title = prop.get("title") or "Unknown"
        url = prop.get("source_url") or ""
        attempts = prop.get("enrichment_attempts") or 0
        current_price = prop.get("price") or 0
        current_area = prop.get("area") or ""
        location = prop.get("location") or ""

        print(f"\n[ENRICHMENT] Processing: '{title[:50]}'")
        print(f"  URL: {url[:80]}")

        if not url:
            self._mark_failed(prop_id, attempts, "No source_url available")
            return False

        # ── Scrape the page ──
        try:
            time.sleep(REQUEST_DELAY)
            resp = _SESSION.get(url, timeout=15, allow_redirects=True)

            if resp.status_code != 200:
                self._mark_failed(prop_id, attempts, f"HTTP {resp.status_code}")
                return False

            soup = BeautifulSoup(resp.text, "html.parser")
            page_text = soup.get_text(separator=" ", strip=True)

        except Exception as e:
            self._mark_failed(prop_id, attempts, str(e)[:100])
            return False

        # ── Extract data ──
        extracted_price = _extract_price(page_text) if current_price == 0 else current_price
        extracted_area = _extract_area(page_text) if not current_area else current_area
        extracted_type = _detect_property_type(page_text)
        extracted_desc = _extract_description(soup)
        extracted_seller = _extract_seller(soup, page_text)
        lat, lon = _extract_coordinates(soup, page_text, location)
        extracted_images = _extract_images(soup)

        # Log details
        print(f"  [EXTRACTED] price={extracted_price}, area='{extracted_area}', type='{extracted_type}', seller='{extracted_seller}', coords=({lat}, {lon}), images={len(extracted_images)}")

        # ── Determine if enrichment succeeded ──
        has_price = extracted_price > 0
        has_area = len(extracted_area) > 0

        if has_price or has_area:
            # Success — update property
            update_data = {
                "enrichment_status": "completed",
                "enrichment_attempts": attempts + 1,
                "last_enriched_at": datetime.now(timezone.utc).isoformat(),
                "listing_status": "active" if has_price else "incomplete",
            }

            if has_price and current_price == 0:
                update_data["price"] = extracted_price
            if has_area and not current_area:
                update_data["area"] = extracted_area
            if extracted_type:
                update_data["property_type"] = extracted_type
            if extracted_desc:
                update_data["description"] = extracted_desc[:1000]
            if extracted_seller:
                update_data["seller_name"] = extracted_seller
            if lat is not None:
                update_data["latitude"] = lat
            if lon is not None:
                update_data["longitude"] = lon
            if has_price:
                # Calculate dynamic base scores based on extracted info
                base_scores = scoring_service.calculate_base_property_scores(
                    price=extracted_price if extracted_price > 0 else current_price,
                    area=extracted_area or current_area,
                    prop_type=extracted_type or prop.get("property_type", "Land"),
                    location=location
                )
                update_data["investment_score"] = base_scores["investment_score"]
                update_data["growth_score"] = base_scores["growth_score"]
                update_data["risk_score"] = base_scores["risk_score"]
                update_data["roi_forecast"] = base_scores["roi_forecast"]

            try:
                supabase.table("properties").update(update_data).eq("id", prop_id).execute()
                print(f"  [OK] Enriched and Activated: price={'₹'+str(extracted_price) if has_price else 'N/A'}, area={extracted_area or 'N/A'}, type={extracted_type}")
                return True
            except Exception as e:
                print(f"  [ERR] Update failed: {e}")
                return False
        else:
            # Could not extract useful data
            self._mark_failed(prop_id, attempts, "No price or area found on page")
            return False

    def enrich_property(self, property_id: str) -> bool:
        """
        Enrich a single property by its ID.
        Queries the property, visits source_url, extracts data, and updates DB.
        """
        try:
            res = (
                supabase.table("properties")
                .select("id, title, location, source_url, enrichment_attempts, price, area, property_type")
                .eq("id", property_id)
                .execute()
            )
            if not res.data:
                print(f"[ENRICHMENT] Property {property_id} not found.")
                return False
            prop = res.data[0]
        except Exception as e:
            print(f"[ENRICHMENT] Failed to fetch property {property_id}: {e}")
            return False

        return self._enrich_single_property_record(prop)

    def enrich_pending_properties(self) -> dict:
        """
        Fetch pending properties and attempt enrichment via page scraping.
        Returns stats dict.
        """
        print(f"\n{'='*60}")
        print("[ENRICHMENT] Starting enrichment cycle...")
        print(f"{'='*60}")

        # Get pending properties
        try:
            res = (
                supabase.table("properties")
                .select("id, title, location, source_url, enrichment_attempts, price, area, property_type")
                .eq("enrichment_status", "pending")
                .lt("enrichment_attempts", 6)
                .order("created_at", desc=False)
                .limit(BATCH_SIZE)
                .execute()
            )
            pending = res.data or []
        except Exception as e:
            print(f"[ENRICHMENT] Failed to fetch pending properties: {e}")
            return {"attempted": 0, "enriched": 0, "failed": 0}

        if not pending:
            print("[ENRICHMENT] No pending properties to enrich.")
            return {"attempted": 0, "enriched": 0, "failed": 0}

        print(f"[ENRICHMENT] Found {len(pending)} pending properties.")

        enriched = 0
        failed = 0

        with ThreadPoolExecutor(max_workers=5) as executor:
            futures = {executor.submit(self._enrich_single_property_record, prop): prop for prop in pending}
            for future in as_completed(futures):
                try:
                    success = future.result()
                    if success:
                        enriched += 1
                    else:
                        failed += 1
                except Exception as e:
                    failed += 1
                    print(f"[ENRICHMENT] Worker thread failed: {e}")

        # Summary
        stats = {"attempted": len(pending), "enriched": enriched, "failed": failed}
        print(f"\n[ENRICHMENT] === SUMMARY ===")
        print(f"  Attempted:  {stats['attempted']}")
        print(f"  Enriched:   {stats['enriched']}")
        print(f"  Failed:     {stats['failed']}")
        print(f"{'='*60}\n")

        return stats

    def _mark_failed(self, prop_id, current_attempts: int, reason: str):
        """Increment attempts. Mark as 'failed' if max reached."""
        new_attempts = current_attempts + 1
        update = {
            "enrichment_attempts": new_attempts,
            "last_enriched_at": datetime.now(timezone.utc).isoformat(),
        }

        if new_attempts > 5:
            update["listing_status"] = "incomplete"
            update["enrichment_status"] = "failed"
            print(f"  [FAILED] Max attempts reached (> 5). Reason: {reason}")
        else:
            print(f"  [RETRY] Attempt {new_attempts}/5. Reason: {reason}")

        try:
            supabase.table("properties").update(update).eq("id", prop_id).execute()
        except Exception as e:
            print(f"  [ERR] Failed to mark progress: {e}")

    def get_enrichment_stats(self) -> dict:
        """Get enrichment pipeline stats."""
        try:
            total = supabase.table("properties").select("id", count="exact").execute()
            pending = supabase.table("properties").select("id", count="exact").eq("enrichment_status", "pending").execute()
            completed = supabase.table("properties").select("id", count="exact").eq("enrichment_status", "completed").execute()
            failed = supabase.table("properties").select("id", count="exact").eq("enrichment_status", "failed").execute()
            active = supabase.table("properties").select("id", count="exact").eq("listing_status", "active").execute()

            return {
                "total_properties": total.count or 0,
                "pending_enrichment": pending.count or 0,
                "enrichment_completed": completed.count or 0,
                "enrichment_failed": failed.count or 0,
                "active_listings": active.count or 0,
                "completion_rate": round((completed.count or 0) / max((total.count or 1), 1) * 100, 1),
            }
        except Exception as e:
            return {"error": str(e)}


property_enrichment_service = PropertyEnrichmentService()
