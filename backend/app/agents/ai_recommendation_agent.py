"""
AI Recommendation Agent — FAST MODE
Rule-based fallback is instant. LLM enhancement has 10s strict timeout.
"""

import json
from concurrent.futures import ThreadPoolExecutor, TimeoutError


def ai_recommendation_agent(state: dict) -> dict:
    properties = state.get("properties", [])
    top_property = properties[0] if properties else {}
    roi_score = state.get("roi_score", 0)
    risk_score = state.get("risk_score", 50)
    infra_score = state.get("infrastructure_score", 0)
    growth_score = state.get("growth_corridor_score", 0)

    # ── Phase 3: Fast Path ──
    if roi_score > 70 and infra_score > 80 and risk_score < 40:
        print("[AI REC] FAST PATH trigger: Skipping LLM.")
        state["ai_analysis"] = {
            "summary": f"Outstanding investment opportunity! Top-tier ROI ({roi_score}), extremely low risk ({risk_score}), and stellar infrastructure ({infra_score}).",
            "risks": ["Minimal risk indicators"],
            "potential": ["Immediate strong appreciation", "Unmatched local growth"],
            "suggestion": "Strong Buy"
        }
        return state

    # Rule-based fallback (instant)
    if roi_score >= 80:
        suggestion = "Strong Buy"
        summary = f"Excellent investment with ROI score {roi_score}/100 and infrastructure score {infra_score}/100."
    elif roi_score >= 65:
        suggestion = "Buy"
        summary = f"Good investment potential. ROI: {roi_score}/100. Growth corridor: {growth_score}/100."
    elif roi_score >= 50:
        suggestion = "Watch"
        summary = f"Moderate potential. ROI: {roi_score}/100. Monitor infrastructure developments."
    else:
        suggestion = "Avoid"
        summary = f"Below investment threshold. ROI: {roi_score}/100. Risk: {risk_score}/100."

    state["ai_analysis"] = {
        "summary": summary,
        "risks": [f"Risk score: {risk_score}/100"] if risk_score > 40 else ["Low risk profile"],
        "potential": [f"Infrastructure score: {infra_score}/100", f"Growth corridor: {growth_score}/100"],
        "suggestion": suggestion,
    }

    # ── Phase 4 & Phase 2: LLM enhancement (15s max timeout, Compressed Prompt) ──
    try:
        def _llm_analysis():
            from app.llm.llm_router import route_llm
            
            # Compress properties to Top 3
            top_3_props = [{"title": p.get("title"), "price": p.get("price")} for p in properties[:3]]
            
            # Compress infra to Top 5
            infra_projects = state.get("infrastructure_projects", [])
            top_5_infra = [p.get("project_name") for p in infra_projects[:5]]
            
            payload = {
                "top_properties": top_3_props,
                "top_infrastructure": top_5_infra,
                "rag_summary": state.get("rag_summary", "")[:200],
                "market_summary": state.get("market_intelligence", {}).get("market_condition", "Unknown"),
                "roi": roi_score, "risk": risk_score,
                "infra": infra_score, "growth": growth_score,
            }
            prompt = f"""Analyze: {json.dumps(payload)}. Return JSON with keys: summary, risks (list), potential (list), suggestion (Strong Buy/Buy/Watch/Avoid). No markdown."""
            result = route_llm(prompt, task="recommendation", state=state, response_format="json")
            raw = result.strip().strip("`").replace("```json", "").replace("```", "").strip()
            return json.loads(raw)

        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_llm_analysis)
            data = future.result(timeout=15)
            if data and "summary" in data:
                state["ai_analysis"] = data
    except (TimeoutError, Exception) as e:
        print(f"[AI REC] LLM skipped/timeout ({str(e)[:40]}), using rule-based")

    return state
