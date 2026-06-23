"""
Property Enrichment Scheduler
Runs every 30 minutes to enrich incomplete properties by scraping listing pages.
"""

import time
import threading
from app.services.property_enrichment_service import property_enrichment_service


def run_enrichment_loop(interval_seconds: int = 43200):
    """
    Periodically enriches pending properties.
    Default interval: 43200 seconds (12 hours).
    """
    print("[ENRICHMENT SCHEDULER] Starting background enrichment loop...")
    while True:
        try:
            stats = property_enrichment_service.enrich_pending_properties()
            print(f"[ENRICHMENT SCHEDULER] Cycle complete: {stats}")
        except Exception as e:
            print(f"[ENRICHMENT SCHEDULER] Cycle failed: {e}")
        time.sleep(interval_seconds)


def start_enrichment_scheduler():
    """Starts the enrichment loop in a background daemon thread."""
    t = threading.Thread(target=run_enrichment_loop, daemon=True)
    t.name = "PropertyEnrichmentScheduler"
    t.start()
    print("[ENRICHMENT SCHEDULER] Background thread started (every 30 min).")


if __name__ == "__main__":
    print("[ENRICHMENT] Running single manual enrichment pass...")
    stats = property_enrichment_service.enrich_pending_properties()
    print(f"Result: {stats}")
