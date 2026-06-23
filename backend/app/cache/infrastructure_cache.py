import time
import threading
from typing import List, Dict, Any
from app.core.supabase import supabase

class InfrastructureCache:
    """
    Preloads all infrastructure projects from Supabase into memory.
    Refreshes every 6 hours to eliminate DB calls during user searches.
    """
    def __init__(self):
        self.projects: List[Dict[str, Any]] = []
        self.last_refresh: float = 0
        self.refresh_interval: int = 6 * 3600  # 6 hours
        self.is_loading = False
        self._lock = threading.Lock()

    def load_all(self):
        """Loads all projects from Supabase."""
        if self.is_loading:
            return
            
        with self._lock:
            self.is_loading = True
            try:
                print("[INFRA CACHE] Preloading infrastructure projects from Supabase...")
                # Fetch all infrastructure projects
                result = (
                    supabase
                    .table("infrastructure_projects")
                    .select("*")
                    .execute()
                )
                if hasattr(result, "data"):
                    self.projects = result.data
                else:
                    self.projects = result[0] if isinstance(result, tuple) else result
                    
                self.last_refresh = time.time()
                print(f"[INFRA CACHE] Successfully loaded {len(self.projects)} projects into memory.")
            except Exception as e:
                print(f"[INFRA CACHE ERROR] Failed to load projects: {e}")
            finally:
                self.is_loading = False

    def _ensure_loaded(self):
        if not self.projects or (time.time() - self.last_refresh) > self.refresh_interval:
            self.load_all()

    def get_projects_for_location(self, location: str) -> List[Dict[str, Any]]:
        self._ensure_loaded()
        if not location:
            return []
            
        location_lower = location.lower()
        
        # 1. Location match
        matched = [p for p in self.projects if p.get("location") and location_lower in p["location"].lower()]
        if matched:
            return sorted(matched, key=lambda x: x.get("impact_score", 0), reverse=True)
            
        # 2. District match
        matched = [p for p in self.projects if p.get("district") and location_lower in p["district"].lower()]
        if matched:
            return sorted(matched, key=lambda x: x.get("impact_score", 0), reverse=True)
            
        # 3. State match
        matched = [p for p in self.projects if p.get("state") and location_lower in p["state"].lower()]
        return sorted(matched, key=lambda x: x.get("impact_score", 0), reverse=True)

infra_cache = InfrastructureCache()
