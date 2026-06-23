"""
Dataset Cleaner Agent
─────────────────────
Identifies and removes duplicate entries in the database to ensure high data quality.
Can be run on a schedule or triggered manually via API.

Rules for Duplicates:
- Properties: Same title, latitude, and longitude. Keeps the most recently scraped/updated entry.
- Infrastructure: Same project_name and location. Keeps the one with the highest impact_score.
"""

from app.core.supabase import supabase
import time


class DatasetCleanerService:

    def clean_properties(self) -> dict:
        """Find and remove duplicate properties based on title, location, and price."""
        print("[CLEANER] Starting property cleanup...")
        
        try:
            # Fetch all properties (only needed fields to save memory)
            res = supabase.table("properties").select("id, title, latitude, longitude, created_at").execute()
            all_props = res.data or []
            
            if not all_props:
                return {"status": "success", "removed": 0, "total_scanned": 0}

            # Group by unique fingerprint
            grouped = {}
            for p in all_props:
                # Normalize fingerprint
                title = (p.get("title") or "").strip().lower()
                lat = p.get("latitude")
                lon = p.get("longitude")
                
                # Exclude completely broken entries or those without coordinates from this specific fingerprint
                if not title or lat is None or lon is None:
                    continue
                    
                # Format to 4 decimal places to catch very slight floating point differences
                fingerprint = f"{title}|{lat:.4f}|{lon:.4f}"
                
                if fingerprint not in grouped:
                    grouped[fingerprint] = []
                grouped[fingerprint].append(p)
                
            duplicates_to_delete = []
            
            # For each group, keep the newest one (by created_at or id)
            for fingerprint, group in grouped.items():
                if len(group) > 1:
                    # Sort by id descending (assuming higher id = newer)
                    group.sort(key=lambda x: x.get("id", 0), reverse=True)
                    
                    # The first element is the keeper. The rest are duplicates.
                    for dup in group[1:]:
                        duplicates_to_delete.append(dup["id"])
                        
            # Execute batch deletions if any
            if duplicates_to_delete:
                print(f"[CLEANER] Found {len(duplicates_to_delete)} duplicate properties. Deleting...")
                # Delete in chunks of 50 to avoid URL length issues or payload limits
                chunk_size = 50
                for i in range(0, len(duplicates_to_delete), chunk_size):
                    chunk = duplicates_to_delete[i:i + chunk_size]
                    supabase.table("properties").delete().in_("id", chunk).execute()
                    time.sleep(0.5)  # Yield slightly
                    
            print(f"[CLEANER] Property cleanup complete. Removed {len(duplicates_to_delete)}.")
            return {
                "status": "success", 
                "removed": len(duplicates_to_delete), 
                "total_scanned": len(all_props)
            }
            
        except Exception as e:
            print(f"[CLEANER] Property cleanup failed: {e}")
            return {"status": "error", "message": str(e)}

    def clean_infrastructure(self) -> dict:
        """Find and remove duplicate infrastructure projects based on name and location."""
        print("[CLEANER] Starting infrastructure cleanup...")
        
        try:
            res = supabase.table("infrastructure_projects").select("id, project_name, location, impact_score").execute()
            all_infra = res.data or []
            
            if not all_infra:
                return {"status": "success", "removed": 0, "total_scanned": 0}

            grouped = {}
            for p in all_infra:
                name = (p.get("project_name") or "").strip().lower()
                loc = (p.get("location") or "").strip().lower()
                
                if not name:
                    continue
                    
                fingerprint = f"{name}|{loc}"
                if fingerprint not in grouped:
                    grouped[fingerprint] = []
                grouped[fingerprint].append(p)
                
            duplicates_to_delete = []
            
            # For each group, keep the one with the highest impact score
            for fingerprint, group in grouped.items():
                if len(group) > 1:
                    group.sort(key=lambda x: x.get("impact_score", 0), reverse=True)
                    
                    for dup in group[1:]:
                        duplicates_to_delete.append(dup["id"])
                        
            if duplicates_to_delete:
                print(f"[CLEANER] Found {len(duplicates_to_delete)} duplicate infra projects. Deleting...")
                chunk_size = 50
                for i in range(0, len(duplicates_to_delete), chunk_size):
                    chunk = duplicates_to_delete[i:i + chunk_size]
                    supabase.table("infrastructure_projects").delete().in_("id", chunk).execute()
                    time.sleep(0.5)
                    
            print(f"[CLEANER] Infra cleanup complete. Removed {len(duplicates_to_delete)}.")
            return {
                "status": "success", 
                "removed": len(duplicates_to_delete), 
                "total_scanned": len(all_infra)
            }
            
        except Exception as e:
            print(f"[CLEANER] Infrastructure cleanup failed: {e}")
            return {"status": "error", "message": str(e)}

    def clean_all(self) -> dict:
        """Run all cleanup routines."""
        prop_stats = self.clean_properties()
        infra_stats = self.clean_infrastructure()
        
        return {
            "properties": prop_stats,
            "infrastructure": infra_stats
        }


dataset_cleaner_service = DatasetCleanerService()
