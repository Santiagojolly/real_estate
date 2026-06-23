import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.supabase import supabase
from app.services.title_optimizer_service import title_optimizer_service

def main():
    print("Fetching active properties to optimize titles...")
    result = supabase.table("properties").select("id, title, location, property_type, area").eq("listing_status", "active").execute()
    properties = result.data or []
    print(f"Found {len(properties)} properties to optimize.")
    
    state = {"_llm_metrics": []}
    
    for i, prop in enumerate(properties):
        original = prop.get("title", "")
        print(f"[{i+1}/{len(properties)}] Original: {original}")
        
        try:
            new_title = title_optimizer_service.optimize_title(
                state, 
                original, 
                prop.get("location", ""), 
                prop.get("property_type", "Land"), 
                prop.get("area", "")
            )
            print(f"  -> Optimized: {new_title}")
            
            if new_title and new_title != original:
                supabase.table("properties").update({"title": new_title}).eq("id", prop["id"]).execute()
        except Exception as e:
            print(f"  -> Failed to optimize: {e}")
            
    print("Title optimization backfill complete.")

if __name__ == "__main__":
    main()
