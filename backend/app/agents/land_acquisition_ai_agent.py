"""
Land Acquisition AI Agent — FAST MODE
Uses rule-based logic (instant). LLM only if available within 8 seconds.
"""

import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError


def land_acquisition_ai_agent(state: dict) -> dict:
    properties = state.get("properties", [])
    roi_score = state.get("roi_score", 0)
    growth_corridor_score = state.get("growth_corridor_score", 0)
    infra_projects = state.get("infrastructure_projects", [])

    if not properties:
        state["land_acquisition_ai"] = {
            "best_buy_now": False,
            "reason": "No matching properties found."
        }
        return state

    # Rule-based (instant)
    best_buy = roi_score >= 75 and growth_corridor_score >= 60
    drivers = []
    types = set(p.get("project_type", "") for p in infra_projects)
    if "Metro" in types: drivers.append("Metro")
    if "IT Park" in types or "Smart City" in types: drivers.append("IT Corridor")
    if "Highway" in types: drivers.append("Highway")
    if "Airport" in types: drivers.append("Airport")

    if best_buy:
        reason = " + ".join(drivers) if drivers else "Strong ROI and growth metrics"
    else:
        reason = "Moderate metrics — requires further vetting" if roi_score >= 55 else "Below threshold for immediate acquisition"

    state["land_acquisition_ai"] = {
        "best_buy_now": best_buy,
        "reason": reason
    }

    infra_score = state.get("infrastructure_score", 0)
    risk_score = state.get("risk_score", 50)
    
    if roi_score > 70 and infra_score > 80 and risk_score < 30:
        print("[ACQUISITION AGENT] FAST PATH trigger: Skipping LLM.")
        state["land_acquisition_ai"] = {
            "best_buy_now": True,
            "reason": "Strong ROI, High Infrastructure, Low Risk"
        }
        return state

    # ── Phase 2 & 4: Try LLM enhancement in background (non-blocking, 15s max) ──
    try:
        def _llm_enhance():
            from app.llm.llm_router import route_llm
            top_prop = properties[0]
            
            # Compressed payload
            payload = {
                "property": top_prop.get('title'),
                "location": top_prop.get('location'),
                "roi": roi_score,
                "growth": growth_corridor_score,
                "infra_count": len(infra_projects)
            }
            prompt = f"Payload: {json.dumps(payload)}. Is this a buy now? One sentence reason. Return JSON: {{\"best_buy_now\": bool, \"reason\": \"...\"}}"
            result = route_llm(prompt, task="acquisition", state=state, response_format="json")
            raw = result.strip().strip("`").replace("```json", "").replace("```", "").strip()
            return json.loads(raw)

        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_llm_enhance)
            data = future.result(timeout=15)
            state["land_acquisition_ai"] = {
                "best_buy_now": bool(data.get("best_buy_now", best_buy)),
                "reason": str(data.get("reason", reason))
            }
    except (TimeoutError, Exception):
        pass  # Keep rule-based result

    return state
