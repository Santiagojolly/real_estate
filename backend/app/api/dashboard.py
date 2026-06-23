"""
Dashboard Overview API
Returns all system stats needed by the System Overview and Market Pulse
sections in a single request, avoiding 4 separate frontend fetches.
"""

from fastapi import APIRouter
from app.core.supabase import supabase

router = APIRouter()


@router.get("/overview")
async def get_dashboard_overview():
    """
    Single endpoint that computes all System Overview + Market Pulse stats.
    Returns:
      - total_properties   (exact count from DB)
      - total_infra        (count of infra projects)
      - total_watchlist    (count of watchlist items)
      - total_reports      (count of AI reports)
      - avg_growth         (mean growth_score across all properties)
      - top_corridor       (city with highest avg investment_score)
      - demand_index       (High / Very High / Medium based on market data)
      - recent_reports     (last 3 reports)
    """
    try:
        # ── Counts ─────────────────────────────────────────────────────────
        prop_res   = supabase.table("properties").select("id, investment_score, growth_score, location", count="exact").execute()
        infra_res  = supabase.table("infrastructure_projects").select("id", count="exact").execute()
        watch_res  = supabase.table("watchlist").select("id", count="exact").execute()
        report_res = supabase.table("reports").select("id, property_name, location, score, recommendation, created_at").order("created_at", desc=True).limit(3).execute()
        report_count_res = supabase.table("reports").select("id", count="exact").execute()

        total_properties = prop_res.count or len(prop_res.data or [])
        total_infra      = infra_res.count or 0
        total_watchlist  = watch_res.count or 0
        total_reports    = report_count_res.count or 0

        # ── Market Pulse — derived from real property data ──────────────────
        properties = prop_res.data or []

        avg_growth = 0.0
        top_corridor = "Kakkanad"
        demand_index = "Medium"

        if properties:
            # Average growth score across all properties
            growth_vals = [p.get("growth_score") or 0 for p in properties]
            valid_growth = [v for v in growth_vals if v > 0]
            avg_growth = round(sum(valid_growth) / len(valid_growth), 1) if valid_growth else 0.0

            # Top corridor = city with highest avg investment_score
            city_scores: dict[str, list[float]] = {}
            for p in properties:
                loc = (p.get("location") or "").split(",")[0].strip()
                score = p.get("investment_score") or 0
                if loc and score > 0:
                    city_scores.setdefault(loc, []).append(score)

            if city_scores:
                top_city = max(city_scores, key=lambda c: sum(city_scores[c]) / len(city_scores[c]))
                top_corridor = top_city

            # Demand index based on avg investment score
            inv_vals = [p.get("investment_score") or 0 for p in properties]
            valid_inv = [v for v in inv_vals if v > 0]
            avg_inv = sum(valid_inv) / len(valid_inv) if valid_inv else 0
            if avg_inv >= 80:
                demand_index = "Very High"
            elif avg_inv >= 65:
                demand_index = "High"
            elif avg_inv >= 50:
                demand_index = "Medium"
            else:
                demand_index = "Low"

        return {
            # System Overview
            "total_properties": total_properties,
            "total_infra":      total_infra,
            "total_watchlist":  total_watchlist,
            "total_reports":    total_reports,
            # Market Pulse
            "avg_growth":       avg_growth,
            "top_corridor":     top_corridor,
            "demand_index":     demand_index,
            "projects_monitored": total_infra,
            # Recent reports
            "recent_reports": report_res.data or [],
        }

    except Exception as e:
        print(f"[DASHBOARD] overview error: {e}")
        return {
            "total_properties": 0,
            "total_infra":      0,
            "total_watchlist":  0,
            "total_reports":    0,
            "avg_growth":       0.0,
            "top_corridor":     "—",
            "demand_index":     "—",
            "projects_monitored": 0,
            "recent_reports":   [],
        }
