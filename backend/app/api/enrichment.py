"""
Enrichment API
Trigger and monitor the property enrichment pipeline.
"""

from fastapi import APIRouter
from app.services.property_enrichment_service import property_enrichment_service
from app.services.geocoding_service import backfill_missing_coordinates

router = APIRouter()


@router.post("/run")
async def trigger_enrichment():
    """Manually trigger an enrichment cycle."""
    stats = property_enrichment_service.enrich_pending_properties()
    return {"message": "Enrichment cycle completed", "stats": stats}


@router.get("/stats")
async def get_enrichment_stats():
    """Get enrichment pipeline statistics."""
    return property_enrichment_service.get_enrichment_stats()


@router.post("/geocode")
async def trigger_geocode_backfill():
    """Geocode all properties missing lat/lon using Nominatim."""
    stats = backfill_missing_coordinates()
    return {"message": "Geocode backfill completed", "stats": stats}
