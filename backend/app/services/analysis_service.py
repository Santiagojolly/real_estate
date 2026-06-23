"""
Analysis Service V3 — FAST MODE
No synchronous ingestion. No blocking scraping.
Just query existing data + run agents + return.
"""

import json
from app.graph.workflow import run_workflow
from app.services.report_service import report_service
from app.core.supabase import supabase


class AnalysisService:

    def process_search(self, data, background_tasks=None):
        location = data.get("location", "Kochi")

        # Save search to history (non-blocking)
        try:
            supabase.table("search_history").insert({
                "query": json.dumps(data),
                "filters": data
            }).execute()
        except Exception:
            pass

        # Schedule ingestion in BACKGROUND (don't wait for it)
        if background_tasks:
            try:
                from app.services.property_ingestion_service import property_ingestion_service
                from app.services.infrastructure_ingestion_service import infrastructure_ingestion_service
                background_tasks.add_task(property_ingestion_service.ingest_properties_for_location, location)
                background_tasks.add_task(infrastructure_ingestion_service.ingest_projects, location)
            except Exception:
                pass

        # Run the workflow (FAST — queries existing DB data only)
        result = run_workflow(data)

        # Build report
        final_report = self._build_final_report(result)

        # Save report in background
        if background_tasks:
            background_tasks.add_task(self._save_report, result, data, final_report)
        else:
            self._save_report(result, data, final_report)

        return final_report

    def _save_report(self, result, data, final_report):
        try:
            if result.get("properties"):
                report_data = {
                    "property_name": result["properties"][0].get("title", "Unknown"),
                    "location": result["properties"][0].get("location", data.get("location", "Unknown")),
                    "score": final_report.get("roi_score", 0),
                    "recommendation": final_report.get("recommendation", "N/A"),
                    "report_data": final_report,
                }
                # Always attach user_id (column is TEXT now)
                user_id = data.get("_user_id")
                if user_id:
                    report_data["user_id"] = user_id

                report_service.save_report(report_data)
        except Exception as e:
            print(f"[REPORT] Save error: {e}")

    def _build_final_report(self, result: dict) -> dict:
        properties = result.get("properties", [])
        # DO NOT re-sort — search agent already returns location-matched results in order
        top_property = properties[0] if properties else {}
        infra_projects = result.get("infrastructure_projects", [])
        roi_score = result.get("roi_score", 0)
        risk_score = result.get("risk_score", 50)
        recommendation = result.get("recommendation", "N/A")

        title = top_property.get("title", "property")
        location = top_property.get("location", "this area")
        summary = f"Analysis for {title} in {location}. ROI: {roi_score}/100. "
        if infra_projects:
            summary += f"{len(infra_projects)} infra projects nearby. "
        summary += f"Recommendation: {recommendation}."

        orchestrator_meta = result.get("_orchestrator", {})

        return {
            "executive_summary": summary,
            "property": top_property,
            "all_properties": properties,
            "property_count": len(properties),
            "roi_score": roi_score,
            "risk_score": risk_score,
            "growth_score": top_property.get("growth_score", 0),
            "investment_score": top_property.get("investment_score", 0),
            "infrastructure_score": result.get("infrastructure_score", 0),
            "growth_corridor_score": result.get("growth_corridor_score", 0),
            "corridor_type": result.get("corridor_type", "Unknown"),
            "expected_appreciation": result.get("expected_appreciation", "0-5%"),
            "recommendation": recommendation,
            "why": result.get("recommendation_why", []),
            "risk_profile": result.get("risk_profile", "Unknown"),
            "infrastructure_projects": infra_projects,
            "infrastructure_count": len(infra_projects),
            "hotspots": result.get("hotspots", []),
            "future_value_prediction": result.get("future_value_prediction", {}),
            "land_acquisition_ai": result.get("land_acquisition_ai", {}),
            "market_intelligence": result.get("market_intelligence", {}),
            "property_rankings": result.get("property_rankings", []),
            "search_memory": result.get("search_memory", {}),
            "location_score": result.get("location_score", 0),
            "metro_distance": result.get("metro_distance", 0.0),
            "airport_distance": result.get("airport_distance", 0.0),
            "rag_context": result.get("rag_context", ""),
            "timeline": result.get("timeline", {}),
            "opportunity_score": result.get("opportunity_score", 0),
            "ai_analysis": result.get("ai_analysis", {}),
            "_meta": {
                "pipeline": "orchestrated",
                "fallback_used": orchestrator_meta.get("fallback_used", False),
                "total_time_ms": orchestrator_meta.get("total_time_ms", 0),
                "agents_executed": len(orchestrator_meta.get("agents_executed", [])),
                "agents_failed": len(orchestrator_meta.get("agents_failed", [])),
            }
        }


analysis_service = AnalysisService()
