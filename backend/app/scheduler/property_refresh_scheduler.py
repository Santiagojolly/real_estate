"""
Property Refresh Scheduler — Kerala Full Sweep
Runs every 12 hours. Covers all 14 Kerala districts.
"""

import time
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.services.property_ingestion_service import property_ingestion_service

# All Kerala districts
KERALA_LOCATIONS = [
    "Kochi", "Kakkanad", "Thiruvananthapuram", "Kozhikode",
    "Thrissur", "Kannur", "Kottayam", "Palakkad", "Alappuzha",
    "Malappuram", "Kollam", "Kasaragod", "Wayanad",
    "Pathanamthitta", "Aluva", "Edappally",
]

def run_property_refresh_loop():
    """Periodically ingests properties for all Kerala locations."""
    print(f"[PROPERTY SCHEDULER] Starting sweep for {len(KERALA_LOCATIONS)} locations...")
    total = 0
    for location in KERALA_LOCATIONS:
        try:
            count = property_ingestion_service.ingest_properties_for_location(location)
            total += count
            print(f"[PROPERTY SCHEDULER] {location}: {count} new")
        except Exception as e:
            print(f"[PROPERTY SCHEDULER] Failed '{location}': {e}")
        time.sleep(3)

    print(f"[PROPERTY SCHEDULER] Sweep complete. Total new: {total}.")

def start_property_scheduler():
    """Starts the refresh loop using APScheduler."""
    scheduler = BackgroundScheduler()
    # Run every day at midnight (00:00)
    scheduler.add_job(
        run_property_refresh_loop,
        trigger=CronTrigger(hour=0, minute=0),
        id="property_refresh_job",
        name="Kerala Property Refresh",
        replace_existing=True
    )
    scheduler.start()
    print("[PROPERTY SCHEDULER] APScheduler started. Next run at midnight.")
