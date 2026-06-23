"""
Dataset Cleaner Scheduler
Runs the dataset cleaner service every 12 hours to maintain database health.
"""
import time
import threading
from app.services.dataset_cleaner_service import dataset_cleaner_service

def run_cleaner_loop(interval_seconds: int = 43200):
    """Periodically runs dataset cleaner."""
    print("[SCHEDULER] Starting dataset cleaner loop...")
    while True:
        try:
            dataset_cleaner_service.clean_all()
        except Exception as e:
            print(f"[SCHEDULER] Dataset cleaner failed: {e}")
        time.sleep(interval_seconds)

def start_cleaner_scheduler():
    t = threading.Thread(target=run_cleaner_loop, daemon=True)
    t.name = "DatasetCleanerScheduler"
    t.start()
    print("[SCHEDULER] Dataset cleaner scheduled to run every 12 hours.")
