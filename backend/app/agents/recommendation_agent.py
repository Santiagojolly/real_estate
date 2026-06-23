"""
Recommendation Agent (v2)
Uses ScoringService for consistent recommendation mapping.
"""

from app.services.scoring_service import scoring_service


def recommendation_agent(state):

    roi = state.get("roi_score", 0)
    state["recommendation"] = scoring_service.get_recommendation(roi)

    # Dynamic explainability engine reasons
    why = []
    infra_projects = state.get("infrastructure_projects", [])
    project_names = [p.get("project_name", "") for p in infra_projects]
    risk_score = state.get("risk_score", 50)
    growth_corridor_score = state.get("growth_corridor_score", 0)

    # Check for Metro Phase 2 or generic Metro
    if any("Metro Phase 2" in name or "Metro" in name for name in project_names):
        why.append("Metro Phase 2 nearby")

    # Check for IT Corridor/Infopark/Smart City
    if any("IT" in name or "Infopark" in name or "Smart City" in name for name in project_names):
        why.append("IT Corridor Expansion")

    # Check for Low Risk
    if risk_score < 30:
        why.append("Low Risk Score")

    # Check for High Growth Corridor
    if growth_corridor_score >= 75:
        why.append("High Growth Corridor Score")

    # Fallback to avoid empty reasons list
    if not why:
        if roi >= 70:
            why.append("Strong overall ROI indicator")
        else:
            why.append("Stable local pricing trend")

    state["recommendation_why"] = why

    return state
