"""
Property Collector V4 — Kerala Maximum Collection Mode
Sources:
  1. 99acres RSS (site-filtered Google News)
  2. MagicBricks RSS
  3. Housing.com RSS
  4. NoBroker RSS
  5. CommonFloor RSS
  6. Direct portal scraping (99acres search pages)

STRICT: Only Kerala. Every listing must have extractable price.
"""

import re
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup
from app.services.property_parser_service import property_parser_service

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)
_MAX_PER_SOURCE = 30
_INTER_SOURCE_DELAY = 1.5

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": USER_AGENT, "Accept-Language": "en-IN,en;q=0.9"})

# ─── Kerala locations for multi-query coverage ────────────────────────────────
KERALA_SEARCH_TERMS = [
    "Kochi", "Ernakulam", "Kakkanad", "Aluva", "Edappally",
    "Thiruvananthapuram", "Trivandrum", "Kazhakkoottam",
    "Kozhikode", "Calicut",
    "Thrissur",
    "Kannur",
    "Kottayam",
    "Palakkad",
    "Alappuzha", "Alleppey",
    "Malappuram",
    "Kollam",
    "Kasaragod",
    "Wayanad",
    "Pathanamthitta",
]


def _build_sources(location: str) -> list:
    q = urllib.parse.quote(f"{location} Kerala")
    return [
        {"name": "99acres", "url": f"https://news.google.com/rss/search?q={q}+plot+land+sale+site%3A99acres.com&hl=en-IN&gl=IN&ceid=IN:en", "timeout": 12},
        {"name": "MagicBricks", "url": f"https://news.google.com/rss/search?q={q}+property+land+sale+site%3Amagicbricks.com&hl=en-IN&gl=IN&ceid=IN:en", "timeout": 12},
        {"name": "Housing.com", "url": f"https://news.google.com/rss/search?q={q}+plot+land+sale+site%3Ahousing.com&hl=en-IN&gl=IN&ceid=IN:en", "timeout": 12},
        {"name": "NoBroker", "url": f"https://news.google.com/rss/search?q={q}+plot+land+sale+site%3Anobroker.com&hl=en-IN&gl=IN&ceid=IN:en", "timeout": 12},
        {"name": "GeneralRealty", "url": f"https://news.google.com/rss/search?q={urllib.parse.quote(f'{location} Kerala land plot for sale cents acres')}&hl=en-IN&gl=IN&ceid=IN:en", "timeout": 12},
        {"name": "OLX_RSS", "url": f"https://news.google.com/rss/search?q={q}+land+sale+site%3Aolx.in&hl=en-IN&gl=IN&ceid=IN:en", "timeout": 10},
    ]


# ─── Headline Filters ────────────────────────────────────────────────────────
_PROPERTY_KW = re.compile(
    r"\b(for\s+sale|plot|land\s+for|villa|apartment|flat|\d+\s*bhk|cents?|sqft|sq\.?\s*ft|"
    r"acres?|residential|site\s+for|properties\s+for|buy\s+property|"
    r"below\s+\d+\s+lakh|under\s+\d+|gunta|guntha)\b", re.I
)
_REJECT_KW = re.compile(
    r"\b(killed|arrested|police|election|court|hospital|flood|accident|protest|minister|"
    r"government|budget|inflation|sensex|stock|breaking|obituary|covid|ipo|"
    r"revenue|lawsuit|verdict|demolition|price\s+trends|real\s+estate\s+news|"
    r"market\s+sector|boom\s+-|luxury\s+market)\b", re.I
)
_SOURCE_STRIP = re.compile(r"\s*[-–]\s*(99\s*acres?|magicbricks|housing\.com|nobroker|olx)\s*$", re.I)

# ─── Price Extraction ─────────────────────────────────────────────────────────
_PRICE_RE = [
    re.compile(r"(?:₹|Rs\.?\s*|@\s*)(\d[\d.,]*)\s*(crore|cr|lakhs?|lac|l)\b", re.I),
    re.compile(r"\b(\d[\d.,]*)\s*(crores?|cr|lakhs?|lac)\b", re.I),
    re.compile(r"(?:below|under|upto)\s+(\d[\d.,]*)\s*(lakh|crore|l|cr)\b", re.I),
]


def _extract_price(text: str) -> int:
    for pat in _PRICE_RE:
        m = pat.search(text)
        if m:
            try:
                val = float(m.group(1).replace(",", ""))
                unit = m.group(2).lower().strip()
                if unit.startswith("cr"):
                    return int(val * 10_000_000)
                elif unit.startswith("l"):
                    return int(val * 100_000)
            except Exception:
                continue
    return 0


def _is_property_headline(title: str) -> bool:
    clean = _SOURCE_STRIP.sub("", title)
    return bool(_PROPERTY_KW.search(clean)) and not bool(_REJECT_KW.search(clean))


def _fetch_rss(url: str, timeout: int) -> list:
    items = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=timeout) as res:
            root = ET.fromstring(res.read())
        for item in root.findall(".//item"):
            title_el = item.find("title")
            link_el = item.find("link")
            if title_el is None:
                continue
            items.append({
                "title": (title_el.text or "").strip(),
                "link": (link_el.text or "").strip() if link_el is not None else "",
            })
    except Exception as e:
        print(f"[COLLECTOR] RSS error: {e}")
    return items


# ─── Portal Direct Scraper (99acres Kerala search page) ──────────────────────
def _scrape_99acres_kerala(location: str) -> list:
    """Scrape 99acres search results page for Kerala land listings."""
    results = []
    url = f"https://www.99acres.com/search/property/buy/residential-land-plot/{location.lower()}-kerala/?search_type=QS"
    try:
        time.sleep(2)
        resp = _SESSION.get(url, timeout=15, allow_redirects=True)
        if resp.status_code != 200:
            return results
        soup = BeautifulSoup(resp.text, "html.parser")
        # Extract listing cards
        for card in soup.select("[class*='tupleNew']")[:15]:
            title_el = card.select_one("[class*='tupleNew__heading']") or card.select_one("h2") or card.select_one("a[title]")
            price_el = card.select_one("[class*='tupleNew__priceVal']") or card.select_one("[class*='price']")
            if not title_el:
                continue
            title = title_el.get_text(strip=True) or title_el.get("title", "")
            price_text = price_el.get_text(strip=True) if price_el else ""
            price = _extract_price(price_text) if price_text else 0
            link = title_el.get("href", "") if title_el.name == "a" else ""
            if link and not link.startswith("http"):
                link = "https://www.99acres.com" + link
            if title and price > 0:
                results.append({
                    "title": title[:200],
                    "price": price,
                    "link": link,
                    "source": "99acres_direct",
                    "location": location,
                })
        print(f"[COLLECTOR] [99acres_direct] Scraped {len(results)} listings for {location}")
    except Exception as e:
        print(f"[COLLECTOR] [99acres_direct] Scrape failed: {e}")
    return results


# ─── Main Entry ───────────────────────────────────────────────────────────────
def collect_properties(location: str) -> list:
    """Collect Kerala property listings from all free sources."""
    print(f"[COLLECTOR] Starting collection for: {location} (Kerala)")

    results: list = []
    seen_titles: set = set()
    sources = _build_sources(location)

    for source in sources:
        name = source["name"]
        rss_items = _fetch_rss(source["url"], source["timeout"])
        source_count = 0

        for item in rss_items[:_MAX_PER_SOURCE]:
            raw_title = item["title"]
            link = item["link"]
            if not raw_title:
                continue

            clean_title = _SOURCE_STRIP.sub("", raw_title).strip()
            if not _is_property_headline(clean_title):
                continue

            norm_key = re.sub(r"\s+", " ", clean_title.lower().strip())
            if norm_key in seen_titles:
                continue
            seen_titles.add(norm_key)

            parsed = property_parser_service.parse(clean_title, fallback_location=location)
            if not parsed:
                continue

            price = parsed.get("price", 0) or _extract_price(raw_title)
            if price <= 0:
                continue  # STRICT: price must exist

            listing = {
                "source": name,
                "source_id": parsed.get("source_id", ""),
                "title": parsed["title"],
                "location": parsed.get("location") or location,
                "district": parsed.get("district", ""),
                "state": "Kerala",
                "area": parsed.get("area", ""),
                "property_type": parsed.get("property_type", "Land"),
                "price": price,
                "listing_url": link,
            }

            results.append(listing)
            source_count += 1

        print(f"[COLLECTOR] [{name}] Accepted {source_count} listings")
        time.sleep(_INTER_SOURCE_DELAY)

    # ── Direct portal scrape ──
    direct = _scrape_99acres_kerala(location)
    for d in direct:
        norm_key = re.sub(r"\s+", " ", d["title"].lower().strip())
        if norm_key not in seen_titles:
            seen_titles.add(norm_key)
            results.append({
                "source": d["source"],
                "source_id": "",
                "title": d["title"],
                "location": d.get("location", location),
                "district": "",
                "state": "Kerala",
                "area": "",
                "property_type": "Land",
                "price": d["price"],
                "listing_url": d.get("link", ""),
            })

    print(f"[COLLECTOR] Total valid listings for {location}: {len(results)}")
    return results


def collect_all_kerala() -> list:
    """Run collection across ALL Kerala districts."""
    all_results = []
    seen = set()

    for loc in KERALA_SEARCH_TERMS:
        print(f"\n[COLLECTOR] ══ Collecting: {loc} ══")
        listings = collect_properties(loc)
        for l in listings:
            key = f"{l['title'].lower()}|{l['price']}"
            if key not in seen:
                seen.add(key)
                all_results.append(l)
        time.sleep(2)

    print(f"\n[COLLECTOR] ═══ TOTAL KERALA LISTINGS: {len(all_results)} ═══")
    return all_results
