import datetime

def timeline_agent(state: dict) -> dict:
    """
    Analyzes active infrastructure project timelines to determine development phases
    and predict peak appreciation years.
    """
    projects = state.get("infrastructure_projects", [])
    
    if not projects:
        state["timeline"] = {
            "development_phase": "Stable Area",
            "peak_appreciation_year": datetime.datetime.now().year + 2,
            "timeline_events": [],
            "summary": "No active infrastructure timelines identified for this location."
        }
        return state

    events = []
    years = {}
    under_construction_count = 0
    proposed_count = 0
    completed_count = 0
    
    current_year = datetime.datetime.now().year
    
    for p in projects:
        name = p.get("project_name", "Unknown Project")
        status = p.get("status", "Proposed")
        completion_str = p.get("expected_completion") or ""
        impact = p.get("impact_score", 50)
        
        # Parse completion year
        completion_year = current_year + 2 # Fallback
        if completion_str:
            try:
                parts = completion_str.split("-")
                completion_year = int(parts[0])
            except Exception:
                pass
                
        events.append({
            "project_name": name,
            "expected_completion": completion_str or "TBD",
            "status": status,
            "impact_score": impact,
            "completion_year": completion_year
        })
        
        status_lower = status.lower()
        if status_lower in ["under construction", "in progress", "ongoing"]:
            under_construction_count += 1
        elif status_lower in ["approved", "proposed", "planned", "announced"]:
            proposed_count += 1
        elif status_lower in ["completed", "operational", "completed / operational"]:
            completed_count += 1
            
        # Group impact by year
        years[completion_year] = years.get(completion_year, 0) + impact
        
    # Sort events by completion year
    events_sorted = sorted(events, key=lambda x: x["completion_year"])
    
    # Determine peak appreciation year (year with maximum sum of project impacts)
    peak_appreciation_year = max(years, key=years.get) if years else current_year + 2
    
    # Determine development phase
    total_projects = len(projects)
    if completed_count / total_projects >= 0.6:
        development_phase = "Mature Corridor"
    elif under_construction_count / total_projects >= 0.3:
        development_phase = "Active Growth Phase"
    else:
        development_phase = "Emerging/Planning Phase"
        
    summary = f"Location is in a {development_phase} with {total_projects} active infrastructure projects. "
    summary += f"Peak appreciation is expected around {peak_appreciation_year} due to key project completions."
    
    state["timeline"] = {
        "development_phase": development_phase,
        "peak_appreciation_year": peak_appreciation_year,
        "timeline_events": events_sorted[:10], # Top 10 timeline events
        "summary": summary
    }
    
    print(f"[TIMELINE AGENT] Development Phase: {development_phase} | Peak Year: {peak_appreciation_year}")
    
    return state
