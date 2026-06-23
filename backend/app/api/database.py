from fastapi import APIRouter
from app.core.supabase import supabase
from app.services.dataset_cleaner_service import dataset_cleaner_service

router = APIRouter()

@router.get("/test")
async def test_database():

    try:
        response = (
            supabase
            .table("watchlist")
            .select("*")
            .limit(1)
            .execute()
        )

        return {
            "status": "success",
            "data": response.data
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@router.post("/clean")
async def clean_database():
    """
    Trigger the Dataset Cleaner Agent to identify and remove duplicate
    properties and infrastructure projects from the database.
    """
    results = dataset_cleaner_service.clean_all()
    return results