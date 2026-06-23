import time
from app.services.infrastructure_ingestion_service import infrastructure_ingestion_service

cities = ["Thrissur", "Kozhikode", "Trivandrum", "Bangalore", "Chennai", "Pune", "Hyderabad", "Mumbai"]

print(f"[INGEST ALL] Starting ingestion for cities: {cities}")
for city in cities:
    print(f"\n[INGEST ALL] === Starting {city} ===")
    try:
        count = infrastructure_ingestion_service.ingest_projects(city)
        print(f"[INGEST ALL] Finished {city}. Ingested: {count} projects.")
    except Exception as e:
        print(f"[INGEST ALL] Error ingesting {city}: {e}")
    print("[INGEST ALL] Sleeping for 5 seconds to avoid Overpass rate limit...")
    time.sleep(5)

print("\n[INGEST ALL] Completed ingestion for all cities!")
