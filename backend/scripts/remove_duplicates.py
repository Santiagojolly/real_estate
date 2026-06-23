import os
import sys

# Ensure backend directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.supabase import supabase

def main():
    print("Fetching all properties from Supabase...")
    
    # We will fetch all properties. By default Supabase limits to 1000.
    result = supabase.table("properties").select("id, location, price, investment_score").execute()
    properties = result.data or []
    print(f"Total properties fetched: {len(properties)}")
    
    seen_keys = set()
    ids_to_delete = []
    
    for prop in properties:
        loc = prop.get("location", "").lower().strip() if prop.get("location") else ""
        price = prop.get("price", 0)
        score = prop.get("investment_score", 0)
        dedup_key = f"{loc}_{price}_{score}"
        
        if dedup_key not in seen_keys:
            seen_keys.add(dedup_key)
        else:
            ids_to_delete.append(prop["id"])
            
    print(f"Found {len(ids_to_delete)} duplicate properties to delete.")
    
    if ids_to_delete:
        # Delete in batches of 100 to avoid URL length limits in REST APIs
        batch_size = 100
        for i in range(0, len(ids_to_delete), batch_size):
            batch = ids_to_delete[i:i + batch_size]
            print(f"Deleting batch of {len(batch)} properties...")
            supabase.table("properties").delete().in_("id", batch).execute()
        print("Duplicates deleted successfully.")
    else:
        print("No duplicates to delete.")

if __name__ == "__main__":
    main()
