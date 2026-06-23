"""
Infrastructure Agent (v2)
Fetches projects AND calculates infrastructure_score = average impact_score.
"""

from app.core.supabase import supabase
from app.services.scoring_service import scoring_service
from app.cache.infrastructure_cache import infra_cache


def infrastructure_agent(state):

    location = state.get("location", "")

    print(f"[INFRA AGENT] Searching for location: '{location}'")

    if not location:
        state["infrastructure_projects"] = []
        state["infrastructure_score"] = 0
        return state

    from app.utils.location_aliases import LOCATION_ALIASES

    # Use the preloaded infrastructure cache instead of making Supabase calls
    projects = infra_cache.get_projects_for_location(location)
    
    # Bug 2: If no projects, check aliases
    if not projects:
        aliases = LOCATION_ALIASES.get(location.lower(), [])
        for alias in aliases:
            projects = infra_cache.get_projects_for_location(alias)
            if projects:
                print(f"[INFRA AGENT] Found projects via alias '{alias}' for location '{location}'")
                break
                
    state["infrastructure_projects"] = projects

    # Calculate score: simple average of impact_score
    if projects:
        total = sum(p.get("impact_score", 0) for p in projects)
        infra_score = round(total / len(projects))
    else:
        infra_score = 0

    state["infrastructure_score"] = infra_score
    print(f"[INFRA AGENT] Final: {len(projects)} projects, infrastructure_score={infra_score}")

    return state
