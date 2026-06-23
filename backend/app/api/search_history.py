"""
Search History API — Per-user filtered
"""

from fastapi import APIRouter, Depends

from app.core.supabase import supabase
from app.core.auth import get_current_user

router = APIRouter()


@router.get("/")
async def get_search_history(user: dict = Depends(get_current_user)):
    """Get recent search history."""
    user_id = user["id"]
    result = supabase.table("search_history").select("*").eq("user_id", user_id).order("created_at", desc=True).limit(20).execute()
    return result.data


@router.delete("/{item_id}")
async def delete_search(item_id: str):
    """Delete a search history entry."""
    supabase.table("search_history").delete().eq("id", item_id).execute()
    return {"message": "Deleted", "id": item_id}
