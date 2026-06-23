import time
import threading
from app.services.infrastructure_ingestion_service import infrastructure_ingestion_service

def run_refresh_loop(interval_seconds: int = 86400):
    """Periodically refreshes infrastructure projects in the background."""
    print("[SCHEDULER] Starting background infrastructure refresh loop...")
    while True:
        try:
            # Refresh projects for Kochi (the primary market location)
            print("[SCHEDULER] Triggering scheduled refresh for Kochi...")
            infrastructure_ingestion_service.ingest_projects("Kochi")
        except Exception as e:
            print(f"[SCHEDULER] Scheduled refresh failed: {e}")
        time.sleep(interval_seconds)

def start_refresh_scheduler():
    """Starts the refresh loop in a background daemon thread so it doesn't block FastAPI."""
    t = threading.Thread(target=run_refresh_loop, daemon=True)
    t.start()

if __name__ == "__main__":
    # If run directly from command line, perform a single refresh pass
    print("[SCHEDULER] Running standalone manual infrastructure refresh pass...")
    infrastructure_ingestion_service.ingest_projects("Kochi")
