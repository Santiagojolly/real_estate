from app.core.supabase import supabase

class ReportService:

    def save_report(self, report):

        return (
            supabase
            .table("reports")
            .insert(report)
            .execute()
        )

report_service = ReportService()