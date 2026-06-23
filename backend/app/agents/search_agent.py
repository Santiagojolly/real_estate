"""
Search Agent V4
- Strictly matches location (no cross-city results)
- Respects budget (only shows affordable properties)
- Falls back to broader search if nothing found within budget
"""

from app.core.supabase import supabase


def search_agent(state):

    location = state.get("location", "")
    budget = state.get("budget", 0)

    # Budget is in rupees from frontend (e.g. 10L = 1000000)
    try:
        budget = int(budget)
    except (ValueError, TypeError):
        budget = 0

    print(f"[SEARCH AGENT] Location='{location}', Budget=₹{budget}")

    if not location:
        state["properties"] = []
        return state

    properties = []
    
    # 1. Search within budget for this location
    if budget > 0:
        result = (
            supabase
            .table("properties")
            .select("*")
            .eq("listing_status", "active")
            .ilike("location", f"%{location}%")
            .lte("price", budget)
            .order("investment_score", desc=True)
            .limit(15)
            .execute()
        )
        properties = result.data or []
        print(f"[SEARCH AGENT] Within budget (exact location): {len(properties)}")

        # 2. District fallback within budget
        if not properties:
            result = (
                supabase
                .table("properties")
                .select("*")
                .eq("listing_status", "active")
                .ilike("district", f"%{location}%")
                .lte("price", budget)
                .order("investment_score", desc=True)
                .limit(10)
                .execute()
            )
            properties = result.data or []
            print(f"[SEARCH AGENT] District fallback (within budget): {len(properties)}")
    else:
        # If no budget specified, just search by location
        result = (
            supabase
            .table("properties")
            .select("*")
            .eq("listing_status", "active")
            .ilike("location", f"%{location}%")
            .order("investment_score", desc=True)
            .limit(15)
            .execute()
        )
        properties = result.data or []

    state["properties"] = properties

    if properties:
        top = properties[0]
        print(f"[SEARCH AGENT] Top: '{top.get('title')}' @ {top.get('location')} | score={top.get('investment_score')} | ₹{top.get('price')}")
    else:
        print(f"[SEARCH AGENT] No properties found for '{location}' under budget.")

    return state
