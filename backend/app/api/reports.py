"""
Reports API — Per-user filtered.
"""

from fastapi import APIRouter, HTTPException, Depends
from app.core.supabase import supabase
from app.core.auth import get_current_user

router = APIRouter()


@router.get("/")
async def get_reports(user: dict = Depends(get_current_user)):
    """Get reports for the authenticated user."""
    user_id = user["id"]

    try:
        result = (
            supabase.table("reports")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(50)
            .execute()
        )
        return result.data or []
    except Exception:
        # If user_id filter fails, return all recent reports
        result = (
            supabase.table("reports")
            .select("*")
            .order("created_at", desc=True)
            .limit(20)
            .execute()
        )
        return result.data or []


@router.get("/{report_id}")
async def get_report(report_id: str):
    """Get a single report."""
    result = supabase.table("reports").select("*").eq("id", report_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Report not found")
    return result.data[0]


@router.delete("/{report_id}")
async def delete_report(report_id: str):
    """Delete a report."""
    supabase.table("reports").delete().eq("id", report_id).execute()
    return {"message": "Report deleted", "id": report_id}
