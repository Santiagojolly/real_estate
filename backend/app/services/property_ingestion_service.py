"""
Property Ingestion Service V8
Strategy: INSERT FIRST, GEOCODE AFTER.
- Only requires: title + location + price > 0 + Kerala
- Coordinates are added AFTER insert via background geocode backfill
- This prevents Nominatim timeouts from rejecting valid properties
"""

from datetime import datetime, timezone
from app.core.supabase import supabase
from app.core.local_db import get_connection
from app.collectors.property_collector import collect_properties, collect_all_kerala
from app.services.normalize_service import normalize_service
from app.services.property_metrics_service import property_metrics_service
from app.services.scoring_service import scoring_service


# ─── Dynamic column filter ────────────────────────────────────────────────────
_ALLOWED_COLUMNS: list = []


def _get_allowed_columns() -> list:
    global _ALLOWED_COLUMNS
    if _ALLOWED_COLUMNS:
        return _ALLOWED_COLUMNS
    try:
        res = supabase.table("properties").select("*").limit(1).execute()
        if res.data:
            _ALLOWED_COLUMNS = list(res.data[0].keys())
            return _ALLOWED_COLUMNS
    except Exception:
        pass
    _ALLOWED_COLUMNS = [
        "title", "location", "district", "state", "price", "area",
        "latitude", "longitude", "description", "investment_score",
        "growth_score", "risk_score", "roi_forecast", "collector_name",
        "scraped_at", "source", "source_url", "property_type",
        "listing_status", "enrichment_status",
    ]
    return _ALLOWED_COLUMNS


def _filter_payload(payload: dict) -> dict:
    allowed = _get_allowed_columns()
    return {k: v for k, v in payload.items() if k in allowed and k != "id"}


# ─── Main Service ─────────────────────────────────────────────────────────────
class PropertyIngestionService:

    def ingest_properties_for_location(self, location: str) -> int:
        """Ingest properties for a single Kerala location."""
        print(f"\n{'='*60}")
        print(f"[INGESTION] Starting for: {location}")
        print(f"{'='*60}")
        raw_list = collect_properties(location)
        return self._process_listings(raw_list, location)

    def ingest_all_kerala(self) -> int:
        """Full Kerala sweep — all districts."""
        print(f"\n{'='*60}")
        print(f"[INGESTION] FULL KERALA SWEEP")
        print(f"{'='*60}")
        raw_list = collect_all_kerala()
        return self._process_listings(raw_list, "Kerala")

    def _process_listings(self, raw_list: list, context: str) -> int:
        if not raw_list:
            print(f"[INGESTION] No listings collected for '{context}'.")
            property_metrics_service.record_metrics(rss_seen=0, extracted=0, duplicates=0, success=0, failed=0)
            return 0

        conn = get_connection()
        cursor = conn.cursor()

        extracted = 0
        inserted = 0
        skipped_dup = 0
        skipped_quality = 0
        insert_failed = 0
        now_str = datetime.now(timezone.utc).isoformat()

        # ── Bulk Fetch Existing Properties for Deduplication (Avoids N+1 queries) ──
        existing_fingerprints = set()
        try:
            res = supabase.table("properties").select("location, price, investment_score").order("created_at", desc=True).limit(5000).execute()
            for p in (res.data or []):
                l = (p.get("location") or "").strip().lower()
                pr = p.get("price") or 0
                sc = p.get("investment_score") or 0
                existing_fingerprints.add(f"{l}_{pr}_{sc}")
            print(f"[INGESTION] Loaded {len(existing_fingerprints)} existing properties for fast deduplication.")
        except Exception as e:
            print(f"[INGESTION] Bulk fetch for deduplication failed: {e}")

        bulk_payloads = []
        local_db_payloads = []

        for raw in raw_list:
            extracted += 1

            try:
                norm = normalize_service.normalize_property(raw)
            except Exception as e:
                print(f"[INGESTION] Normalize error: {e}")
                insert_failed += 1
                continue

            title = norm.get("title", "").strip()
            loc = norm.get("location", "").strip()
            price = norm.get("price") or 0
            prop_type = norm.get("property_type") or "Land"
            url = norm.get("listing_url") or raw.get("listing_url") or ""
            source = norm.get("source") or raw.get("source") or "Unknown"
            area = norm.get("area", "") or "10 cents"
            state = norm.get("state", "")

            # ══════════ VALIDATION (NO coordinates required) ══════════

            if not title or len(title) < 5:
                skipped_quality += 1
                continue

            # Reject garbage RSS titles that are not real property names
            title_lower = title.lower()
            if any(junk in title_lower for junk in [
                'plots for sale in', 'for sale below', 'for sale under',
                'below ₹', 'under ₹', 'land in /', '/ plots',
                'properties for sale', 'property for sale in',
            ]):
                print(f"[INGESTION] REJECTED: RSS headline (not a real title) | '{title[:50]}'")
                skipped_quality += 1
                continue

            # Title must not start with "Land in X for Sale" pattern
            import re as _re
            if _re.match(r'^Land in .*(for sale|below|under|above)', title, _re.I):
                print(f"[INGESTION] REJECTED: Generic RSS pattern | '{title[:50]}'")
                skipped_quality += 1
                continue

            if not loc:
                skipped_quality += 1
                continue

            if state and state != "Kerala":
                skipped_quality += 1
                continue

            if price <= 0:
                skipped_quality += 1
                continue

            if price < 100_000 or price > 1_000_000_000:
                skipped_quality += 1
                continue

            # ── Pydantic Validation (Phase 12) ──
            from pydantic import BaseModel, Field, ValidationError

            class PropertySchema(BaseModel):
                title: str = Field(..., min_length=5)
                location: str = Field(..., min_length=2)
                price: float = Field(..., gt=0)
                state: str = Field(..., pattern="Kerala")
                property_type: str

            try:
                # This ensures we don't insert malformed data
                PropertySchema(
                    title=title,
                    location=loc,
                    price=price,
                    state=state if state else "Kerala",
                    property_type=prop_type
                )
            except ValidationError as ve:
                print(f"[INGESTION] Validation failed: {ve}")
                skipped_quality += 1
                continue

            # ── Dynamic Base Scores ──
            base_scores = scoring_service.calculate_base_property_scores(
                price=price,
                area=area,
                prop_type=prop_type,
                location=loc
            )

            # ── Deduplication (O(1) in-memory) ──
            fingerprint = f"{loc.lower()}_{price}_{base_scores['investment_score']}"
            if fingerprint in existing_fingerprints:
                skipped_dup += 1
                continue
            
            # Add to local set to prevent duplicates within the same batch
            existing_fingerprints.add(fingerprint)

            # ── Use coordinates if available, otherwise NULL (backfill later) ──
            lat = norm.get("latitude")
            lon = norm.get("longitude")

            # ── Optimize Title via LLM ──
            from app.services.title_optimizer_service import title_optimizer_service
            state_mock = {"_llm_metrics": []}
            optimized_title = title_optimizer_service.optimize_title(
                state_mock, title, loc, prop_type, area
            )

            # ── Build payload ──
            payload = {
                "title": optimized_title,
                "location": loc,
                "district": norm.get("district", ""),
                "state": "Kerala",
                "price": price,
                "area": area,
                "description": raw.get("description", f"Property listing from {source}.")[:1000],
                "property_type": prop_type,
                "source": source,
                "source_url": url,
                "scraped_at": now_str,
                "collector_name": source.lower().replace(" ", "_"),
                "listing_status": "active",
                "enrichment_status": "completed" if lat else "pending_geocode",
                "investment_score": base_scores["investment_score"],
                "growth_score": base_scores["growth_score"],
                "risk_score": base_scores["risk_score"],
                "roi_forecast": base_scores["roi_forecast"],
            }

            # Only add coordinates if we have them
            if lat and lon:
                payload["latitude"] = lat
                payload["longitude"] = lon

            safe_payload = _filter_payload(payload)

            # ── Collect for Bulk Insert ──
            try:
                bulk_payloads.append(safe_payload)
                local_db_payloads.append((title, source, norm.get("source_id", ""), url))
                
                inserted += 1
                coord_status = f"({lat:.3f},{lon:.3f})" if lat else "⏳ pending geocode"
                print(f"[INGESTION] Prepared: '{title[:50]}' | ₹{price:,} | {loc} | {coord_status}")

            except Exception as e:
                print(f"[INGESTION] ✗ PREPARATION FAILED: '{title[:40]}' — {str(e)[:80]}")
                insert_failed += 1

        # ── Bulk Insert to Supabase ──
        if bulk_payloads:
            try:
                # Chunking if there are too many, but Supabase can handle 1000 at once
                print(f"[INGESTION] Executing bulk insert of {len(bulk_payloads)} properties to Supabase...")
                # The python supabase client supports passing a list of dicts for bulk insert
                supabase.table("properties").insert(bulk_payloads).execute()
                print(f"[INGESTION] ✓ Bulk insert successful.")
            except Exception as e:
                print(f"[INGESTION] ✗ BULK INSERT FAILED: {e}")
                # We could implement a fallback to individual inserts here if needed, 
                # but bulk is preferred for performance.
                
        # ── Bulk Insert to Local DB ──
        if local_db_payloads:
            try:
                cursor.executemany(
                    "INSERT OR REPLACE INTO properties_extra (title, source, source_id, listing_url) VALUES (?, ?, ?, ?)",
                    local_db_payloads
                )
            except Exception as e:
                print(f"[INGESTION] Local DB bulk insert error: {e}")

        conn.commit()
        conn.close()

        property_metrics_service.record_metrics(
            rss_seen=extracted * 2, extracted=extracted,
            duplicates=skipped_dup, success=inserted,
            failed=insert_failed + skipped_quality
        )

        print(f"\n[INGESTION] ═══ SUMMARY for '{context}' ═══")
        print(f"  Extracted:    {extracted}")
        print(f"  Inserted:     {inserted}")
        print(f"  Duplicates:   {skipped_dup}")
        print(f"  Rejected:     {skipped_quality}")
        print(f"  Failures:     {insert_failed}")
        print(f"{'='*60}\n")

        # Trigger geocode backfill for newly inserted properties
        self._trigger_geocode_backfill()

        return inserted

    def _trigger_geocode_backfill(self):
        """After ingestion, geocode any properties missing coordinates."""
        try:
            from app.services.geocoding_service import backfill_missing_coordinates
            print("[INGESTION] Running geocode backfill for new properties...")
            stats = backfill_missing_coordinates()
            print(f"[INGESTION] Geocode backfill: {stats}")
        except Exception as e:
            print(f"[INGESTION] Geocode backfill failed (non-fatal): {e}")


property_ingestion_service = PropertyIngestionService()
