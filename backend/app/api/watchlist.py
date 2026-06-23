"""
Watchlist API — Per-user filtered
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional

from app.core.supabase import supabase
from app.core.auth import get_current_user

router = APIRouter()


class WatchlistCreate(BaseModel):
    property_id: Optional[int] = None
    property_name: str
    location: str
    price: Optional[float] = None
    score: Optional[int] = None


@router.get("/")
async def get_watchlist(user: dict = Depends(get_current_user)):
    """Get watchlist for the authenticated user."""
    user_id = user["id"]
    result = supabase.table("watchlist").select("*").eq("user_id", user_id).order("created_at", desc=True).execute()
    return result.data


@router.post("/")
async def add_to_watchlist(item: WatchlistCreate, user: dict = Depends(get_current_user)):
    """Add a property to watchlist."""
    data = item.model_dump(exclude_none=True)
    data["user_id"] = user["id"]
    result = supabase.table("watchlist").insert(data).execute()
    return {"message": "Added to watchlist", "data": result.data[0] if result.data else None}


@router.delete("/{item_id}")
async def remove_from_watchlist(item_id: str, user: dict = Depends(get_current_user)):
    """Remove from watchlist."""
    supabase.table("watchlist").delete().eq("id", item_id).execute()
    return {"message": "Removed from watchlist", "id": item_id}
