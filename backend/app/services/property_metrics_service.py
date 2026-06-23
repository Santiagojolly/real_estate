"""
Property Metrics Service
Records collector run metrics into the collector_metrics table.
"""

from app.core.supabase import supabase


class PropertyMetricsService:

    def record_metrics(
        self,
        rss_seen: int = 0,
        extracted: int = 0,
        duplicates: int = 0,
        success: int = 0,
        failed: int = 0,
        collector_name: str = "property_ingestion"
    ):
        """Store metrics for this collector run."""
        try:
            supabase.table("collector_metrics").insert({
                "collector_name": collector_name,
                "properties_seen": rss_seen,
                "properties_extracted": extracted,
                "properties_inserted": success,
                "duplicates_skipped": duplicates,
                "insert_failures": failed,
            }).execute()
            print(f"[METRICS] Recorded: seen={rss_seen}, extracted={extracted}, inserted={success}, dupes={duplicates}, failed={failed}")
        except Exception as e:
            print(f"[METRICS] Failed to record metrics: {e}")


property_metrics_service = PropertyMetricsService()
