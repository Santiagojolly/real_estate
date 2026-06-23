from app.core.supabase import supabase
from app.services.scoring_service import scoring_service
import time

def backfill_property_scores():
    print("Fetching properties...")
    res = supabase.table("properties").select("id, price, area, property_type, location, investment_score").execute()
    properties = res.data or []
    
    print(f"Found {len(properties)} properties. Filtering for defaults...")
    
    # We only want to update those that have exactly 50 for investment_score (or if they are missing it)
    to_update = [p for p in properties if p.get("investment_score") == 50]
    
    print(f"Updating {len(to_update)} properties...")
    
    updated = 0
    for p in to_update:
        try:
            scores = scoring_service.calculate_base_property_scores(
                price=p.get("price") or 0,
                area=p.get("area") or "",
                prop_type=p.get("property_type") or "Land",
                location=p.get("location") or ""
            )
            
            supabase.table("properties").update({
                "investment_score": scores["investment_score"],
                "growth_score": scores["growth_score"],
                "risk_score": scores["risk_score"],
                "roi_forecast": scores["roi_forecast"]
            }).eq("id", p["id"]).execute()
            
            updated += 1
            if updated % 50 == 0:
                print(f"Updated {updated} / {len(to_update)}")
                time.sleep(0.2)
        except Exception as e:
            print(f"Failed to update {p['id']}: {e}")
            
    print(f"Backfill complete! Updated {updated} properties.")

if __name__ == "__main__":
    backfill_property_scores()
