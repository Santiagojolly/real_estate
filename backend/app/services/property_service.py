from app.core.supabase import supabase


class PropertyService:

    def get_properties(self):

        result = (
            supabase
            .table("properties")
            .select("*")
            .execute()
        )

        return result.data


property_service = (
    PropertyService()
)