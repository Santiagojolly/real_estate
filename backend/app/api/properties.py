"""
Properties API
Endpoints for listing, ingesting, and querying real property inventory.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks

from app.services.property_service import property_service
from app.services.property_ingestion_service import property_ingestion_service
from app.core.supabase import supabase

router = APIRouter()


@router.get("/")
async def get_properties(location: str = None, limit: int = 50):
    """List all properties. Optionally filter by location."""
    try:
        from app.cache.redis_service import redis_service
        cache_key = f"properties:{location.lower() if location else 'all'}:{limit}"
        
        cached = redis_service.get(cache_key)
        if cached:
            print(f"[PROPERTIES API] Cache hit for {cache_key}")
            return cached

        if location:
            res = (
                supabase.table("properties")
                .select("*")
                .ilike("location", f"%{location}%")
                .limit(limit)
                .order("investment_score", desc=True)
                .execute()
            )
        else:
            res = (
                supabase.table("properties")
                .select("*")
                .limit(limit)
                .order("investment_score", desc=True)
                .execute()
            )
            
        result = {"properties": res.data or [], "count": len(res.data or [])}
        redis_service.set(cache_key, result, ttl_seconds=3600) # Cache for 1 hour
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/count")
async def get_property_count():
    """Return total number of real properties in the database."""
    try:
        res = supabase.table("properties").select("id", count="exact").execute()
        return {"total": res.count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest")
async def ingest_properties(location: str = "Kochi", background_tasks: BackgroundTasks = None):
    """
    Trigger property collection for a location.
    Runs synchronously and returns count of newly ingested properties.
    """
    try:
        count = property_ingestion_service.ingest_properties_for_location(location)
        return {
            "status": "success",
            "location": location,
            "ingested_count": count,
            "message": f"{count} new real properties ingested for '{location}'." if count > 0 else f"No new properties found for '{location}'."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/kerala")
async def ingest_all_kerala():
    """Trigger full Kerala property sweep across all districts."""
    try:
        count = property_ingestion_service.ingest_all_kerala()
        return {
            "status": "success",
            "ingested_count": count,
            "message": f"Full Kerala sweep complete. {count} new properties ingested."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{property_id}")
async def get_property_by_id(property_id: str):
    """
    Get a single property by ID from the database.
    """
    try:
        res = (
            supabase.table("properties")
            .select("*")
            .eq("id", property_id)
            .execute()
        )
        if not res.data:
            raise HTTPException(status_code=404, detail="Property not found")
        return res.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))