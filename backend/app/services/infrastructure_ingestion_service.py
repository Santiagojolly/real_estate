from app.core.supabase import supabase
from app.core.local_db import get_connection
from app.collectors.metro_collector import collect_metro_projects
from app.collectors.airport_collector import collect_airport_projects
from app.collectors.road_collector import collect_road_projects
from app.collectors.smart_city_collector import collect_smart_city_projects
from app.collectors.it_park_collector import collect_it_park_projects

class InfrastructureIngestionService:
    def ingest_projects(self, location: str):
        """Collects, normalizes, deduplicates, and saves infrastructure projects for a location."""
        print(f"[INFRA INGESTION] Starting collection for location: {location}")
        
        # 1. Collect from all sources
        scraped_projects = []
        scraped_projects.extend(collect_metro_projects(location))
        scraped_projects.extend(collect_airport_projects(location))
        scraped_projects.extend(collect_road_projects(location))
        scraped_projects.extend(collect_smart_city_projects(location))
        scraped_projects.extend(collect_it_park_projects(location))

        # 2. Fetch existing projects from Supabase to prevent duplicates
        try:
            res = supabase.table("infrastructure_projects").select("project_name, latitude, longitude").eq("location", location).execute()
            existing_projects = {p["project_name"].lower().strip(): p for p in res.data or []}
            existing_names = set(existing_projects.keys())
        except Exception as e:
            print(f"[INFRA INGESTION] Fetching existing projects failed: {e}")
            existing_projects = {}
            existing_names = set()

        conn = get_connection()
        cursor = conn.cursor()
        
        bulk_payloads = []
        local_db_payloads = []
        ingested_count = 0
        
        for p in scraped_projects:
            name = p["project_name"]
            normalized_name = name.lower().strip()
            
            # Find if there is a similar project already existing
            matched_existing_name = None
            for existing_name in existing_names:
                if self._are_similar_projects(normalized_name, existing_name):
                    matched_existing_name = existing_name
                    break
            
            # 3. Prevent duplicate insertion, but update coordinates if they are null
            if matched_existing_name is not None:
                existing_p = existing_projects.get(matched_existing_name)
                if existing_p:
                    if existing_p.get("latitude") is None or existing_p.get("longitude") is None:
                        lat = p.get("latitude")
                        lon = p.get("longitude")
                        if lat is not None and lon is not None:
                            try:
                                # Update in Supabase
                                supabase.table("infrastructure_projects")\
                                    .update({"latitude": lat, "longitude": lon})\
                                    .eq("project_name", existing_p["project_name"])\
                                    .execute()
                                print(f"[INFRA INGESTION] Updated coordinates for existing project: {existing_p['project_name']} ({lat}, {lon})")
                            except Exception as e:
                                print(f"[INFRA INGESTION] Failed to update coordinates for {name}: {e}")
                else:
                    print(f"[INFRA INGESTION] Skip recently inserted duplicate project: {name}")
                continue

            # 4. Insert base fields to Supabase
            supabase_payload = {
                "project_name": p["project_name"],
                "project_type": p["project_type"],
                "location": p["location"],
                "district": p["district"],
                "state": p["state"],
                "status": p["status"],
                "expected_completion": p["expected_completion"],
                "impact_score": p["impact_score"],
                "description": p["description"],
                "latitude": p.get("latitude"),
                "longitude": p.get("longitude")
            }
            
            bulk_payloads.append(supabase_payload)
            local_db_payloads.append((p["project_name"], p.get("source"), p.get("source_id"), p.get("expected_completion")))
            existing_names.add(normalized_name)
            ingested_count += 1
            print(f"[INFRA INGESTION] Prepared project: {name}")

        if bulk_payloads:
            try:
                print(f"[INFRA INGESTION] Bulk inserting {len(bulk_payloads)} projects to Supabase...")
                supabase.table("infrastructure_projects").insert(bulk_payloads).execute()
                print(f"[INFRA INGESTION] ✓ Bulk insert successful.")
            except Exception as e:
                print(f"[INFRA INGESTION] ✗ Bulk insert failed: {e}")

        if local_db_payloads:
            try:
                cursor.executemany("""
                INSERT OR REPLACE INTO infrastructure_projects_extra (project_name, source, source_id, completion_date)
                VALUES (?, ?, ?, ?)
                """, local_db_payloads)
            except Exception as e:
                print(f"[INFRA INGESTION] Local DB bulk insert error: {e}")

        conn.commit()
        conn.close()
        print(f"[INFRA INGESTION] Completed. Ingested {ingested_count} new projects.")
        return ingested_count

    def _are_similar_projects(self, name1: str, name2: str) -> bool:
        """Checks if two project names are highly similar (e.g. 'Kochi Metro Phase 2' and 'Kochi Metro Expansion Phase 2')."""
        n1 = name1.lower().strip()
        n2 = name2.lower().strip()
        
        if n1 == n2:
            return True
            
        # Strip common fillers
        for filler in ["project", "expansion", "widening", "upgrade", "hub", "mission", "corridor", "development"]:
            n1 = n1.replace(filler, "")
            n2 = n2.replace(filler, "")
            
        n1_words = set(n1.split())
        n2_words = set(n2.split())
        
        if not n1_words or not n2_words:
            return False
            
        intersection = n1_words.intersection(n2_words)
        union = n1_words.union(n2_words)
        similarity = len(intersection) / len(union)
        
        return similarity >= 0.6

infrastructure_ingestion_service = InfrastructureIngestionService()
