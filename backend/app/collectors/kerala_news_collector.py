"""
Kerala News Intelligence Collector
Extracts infrastructure announcements from news for Kerala.
Converts news into structured project intelligence.
"""

import re
import time
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

USER_AGENT = "LAIS/3.0 Kerala Land Intelligence"

# Kerala infrastructure keywords
INFRA_KEYWORDS = [
    "metro", "airport", "highway", "expressway", "bypass",
    "smart city", "IT park", "infopark", "technopark",
    "railway", "bridge", "flyover", "industrial",
    "waterway", "port", "vizhinjam",
]


def collect_kerala_infra_news() -> list:
    """Fetch recent Kerala infrastructure news from Google News RSS."""
    print("[KERALA NEWS] Collecting infrastructure news...")
    articles = []

    queries = [
        "Kerala metro expansion 2025 2026",
        "Kerala highway project approved",
        "Kochi infrastructure development",
        "Kerala airport expansion",
        "Kerala smart city project",
        "Kerala IT park expansion",
    ]

    for query in queries:
        url = f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en-IN&gl=IN&ceid=IN:en"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=10) as res:
                root = ET.fromstring(res.read())

            for item in root.findall(".//item")[:5]:
                title = item.find("title")
                link = item.find("link")
                pub = item.find("pubDate")
                if title is None:
                    continue

                title_text = title.text or ""
                # Only keep if it mentions Kerala or a Kerala city
                if not _is_kerala_related(title_text):
                    continue

                articles.append({
                    "title": title_text.strip(),
                    "link": (link.text or "").strip() if link is not None else "",
                    "published": (pub.text or "").strip() if pub is not None else "",
                    "project_type": _detect_project_type(title_text),
                })

            time.sleep(1)
        except Exception as e:
            print(f"[KERALA NEWS] Feed error: {e}")

    # Deduplicate
    seen = set()
    unique = []
    for a in articles:
        key = a["title"].lower()[:60]
        if key not in seen:
            seen.add(key)
            unique.append(a)

    print(f"[KERALA NEWS] Collected {len(unique)} infrastructure articles")
    return unique


def _is_kerala_related(text: str) -> bool:
    """Check if text mentions Kerala or a Kerala location."""
    text_lower = text.lower()
    kerala_terms = [
        "kerala", "kochi", "cochin", "ernakulam", "trivandrum",
        "thiruvananthapuram", "kozhikode", "calicut", "thrissur",
        "kannur", "kollam", "palakkad", "malappuram", "kottayam",
        "alappuzha", "wayanad", "kasaragod", "pathanamthitta",
        "infopark", "technopark", "vizhinjam",
    ]
    return any(term in text_lower for term in kerala_terms)


def _detect_project_type(text: str) -> str:
    """Detect infrastructure project type from headline."""
    text_lower = text.lower()
    if "metro" in text_lower:
        return "Metro"
    if "airport" in text_lower:
        return "Airport"
    if "highway" in text_lower or "expressway" in text_lower or "bypass" in text_lower:
        return "Highway"
    if "smart city" in text_lower:
        return "Smart City"
    if "it park" in text_lower or "infopark" in text_lower or "technopark" in text_lower:
        return "IT Park"
    if "railway" in text_lower or "rail" in text_lower:
        return "Railway"
    if "port" in text_lower or "vizhinjam" in text_lower:
        return "Port"
    return "Infrastructure"
