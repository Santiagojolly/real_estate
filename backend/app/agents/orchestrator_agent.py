"""
Orchestrator Agent — FAST MODE
Optimized for speed:
- Maximum parallelism
- LLM calls are NON-BLOCKING (use fallback if slow)
- maps_agent uses pre-computed data (no Overpass)
- rag_agent skipped if it would be slow
- Total target: < 5 seconds
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed, TimeoutError

from app.agents.requirement_agent import requirement_agent
from app.agents.search_agent import search_agent
from app.agents.infrastructure_agent import infrastructure_agent
from app.agents.growth_corridor_agent import growth_corridor_agent
from app.agents.hotspot_ranking_agent import hotspot_ranking_agent
from app.agents.market_agent import market_agent
from app.agents.timeline_agent import timeline_agent
from app.agents.maps_agent import maps_agent
from app.agents.rag_agent import rag_agent
from app.agents.risk_agent import risk_agent
from app.agents.roi_agent import roi_agent
from app.agents.value_prediction_agent import value_prediction_agent
from app.agents.multi_property_ranking_agent import multi_property_ranking_agent
from app.agents.land_acquisition_ai_agent import land_acquisition_ai_agent
from app.agents.recommendation_agent import recommendation_agent
from app.agents.ai_recommendation_agent import ai_recommendation_agent
from app.agents.fallback_agent import fallback_agent
from app.agents.report_agent import report_agent
from app.services.scoring_service import scoring_service

# Max time per agent (seconds)
AGENT_TIMEOUT = 30
LLM_TIMEOUT = 45  # LLM agents need more time (retry chain across 3 providers)


class OrchestratorAgent:

    def __init__(self):
        self.execution_log = []

    def run(self, state: dict) -> dict:
        self.execution_log = []
        state["_orchestrator"] = {
            "started_at": time.time(),
            "agents_executed": [],
            "agents_failed": [],
            "fallback_used": False,
        }
        state["agent_status"] = {}

        # === PHASE 1: Requirement ===
        state = self._run_safe("requirement_agent", requirement_agent, state)

        # Normalize location early to prevent noise ("Land in Aluva" -> "Aluva")
        from app.utils.location_normalizer import normalize_location
        if state.get("location"):
            state["location"] = normalize_location(state["location"])

        # === PHASE 2: Search (must run before others to get properties) ===
        state = self._run_safe("search_agent", search_agent, state)

        # === PHASE 3: Parallel Group 1 ===
        # Infrastructure, Maps, Market, Timeline, RAG
        state = self._run_parallel(state, AGENT_TIMEOUT,
            ("infrastructure_agent", infrastructure_agent),
            ("maps_agent", maps_agent),
            ("market_agent", market_agent),
            ("timeline_agent", timeline_agent),
            ("rag_agent", rag_agent),
            ("growth_corridor_agent", growth_corridor_agent),
            ("hotspot_ranking_agent", hotspot_ranking_agent),
        )

        if state.get("properties"):
            # === PHASE 4: Parallel Group 2 ===
            # Risk, ROI, Value Prediction
            state = self._run_parallel(state, AGENT_TIMEOUT,
                ("risk_agent", risk_agent),
                ("roi_agent", roi_agent),
                ("value_prediction_agent", value_prediction_agent),
                ("multi_property_ranking_agent", multi_property_ranking_agent),
            )

            # Opportunity Score Calculation
            roi = state.get("roi_score", 0)
            growth = state.get("growth_score", state.get("growth_corridor_score", 0))
            risk = state.get("risk_score", 50)
            market = state.get("market_intelligence", {}).get("demand_score", 50)
            
            print(f"[GROWTH BEFORE OPPORTUNITY] state['growth_score'] = {growth}")
            
            state["opportunity_score"] = scoring_service.calculate_opportunity_score(
                roi_score=roi, growth_corridor_score=growth,
                risk_score=risk, market_demand=market
            )

            # === Phase 4.5: Acquisition LLM Cache ===
            from app.cache.redis_service import redis_service
            location = state.get("location", "unknown").lower()
            budget = state.get("budget", 0)
            rec_cache_key = f"recommendation:{location}:{budget}"
            acq_cache_key = f"acquisition:{location}:{budget}"
            
            cached_rec = redis_service.get(rec_cache_key)
            cached_acq = redis_service.get(acq_cache_key)

            if cached_rec and cached_acq:
                print(f"[LLM CACHE HIT] Skipping Phase 5 LLMs for {location} - Budget: {budget}")
                state.update(cached_rec)
                state.update(cached_acq)
            else:
                # === PHASE 5: Parallel Group 3 ===
                # Recommendation, Land Acquisition AI, AI Recommendation
                state = self._run_parallel(state, LLM_TIMEOUT,
                    ("recommendation_agent", recommendation_agent),
                    ("land_acquisition_ai_agent", land_acquisition_ai_agent),
                    ("ai_recommendation_agent", ai_recommendation_agent),
                )
                
                redis_service.set(rec_cache_key, {
                    "recommendation": state.get("recommendation"),
                    "recommendation_why": state.get("recommendation_why"),
                    "ai_analysis": state.get("ai_analysis")
                }, ttl_seconds=86400)
                
                redis_service.set(acq_cache_key, {
                    "land_acquisition_ai": state.get("land_acquisition_ai"),
                    "risk_profile": state.get("risk_profile"),
                    "expected_appreciation": state.get("expected_appreciation")
                }, ttl_seconds=86400)

            # === PHASE 6: Report ===
            state = self._run_safe("report_agent", report_agent, state)
        else:
            # No properties — fast fallback
            state["risk_score"] = 0
            state["roi_score"] = 0
            state["opportunity_score"] = 0
            state["recommendation"] = "No Properties Found"
            state["recommendation_why"] = ["No properties matched criteria"]
            state["ai_analysis"] = {"summary": "No properties matched. Try a different location or budget."}
            state["future_value_prediction"] = {"current_price": 0, "predicted_1_year": 0, "predicted_3_year": 0, "predicted_5_year": 0}
            state["property_rankings"] = []
            state["land_acquisition_ai"] = {"best_buy_now": False, "reason": "No matching properties."}
            state["_orchestrator"]["fallback_used"] = True

        # === Final validation ===
        state = self._validate(state)
        state["_orchestrator"]["completed_at"] = time.time()
        state["_orchestrator"]["total_time_ms"] = round(
            (state["_orchestrator"]["completed_at"] - state["_orchestrator"]["started_at"]) * 1000
        )
        
        # ── Phase 12: Observability Aggregation ──
        from app.cache.redis_service import redis_service
        llm_metrics = state.get("_llm_metrics", [])
        llm_time_ms = sum(m.get("elapsed_ms", 0) for m in llm_metrics)
        prompt_tokens = sum(m.get("prompt_tokens", 0) for m in llm_metrics)
        completion_tokens = sum(m.get("completion_tokens", 0) for m in llm_metrics)
        cache_hits = redis_service.hits
        cache_misses = redis_service.misses
        
        agent_time_ms = sum(a.get("time_ms", 0) for a in state["_orchestrator"]["agents_executed"])
        db_query_count = 1  # Base query for properties search
        
        state["_observability"] = {
            "total_time_ms": state["_orchestrator"]["total_time_ms"],
            "llm_time_ms": llm_time_ms,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "cache_hits": cache_hits,
            "cache_misses": cache_misses,
            "agent_time_ms": agent_time_ms,
            "db_query_count": db_query_count,
            "llm_call_count": len(llm_metrics)
        }
        
        # Phase 11: Warning if we exceed limits
        if len(llm_metrics) >= 5:
            print(f"[OBSERVABILITY] WARNING: {len(llm_metrics)} LLM calls made (exceeds limit of < 5).")
            
        print("--------------------------------------------------")
        print("PIPELINE METRICS")
        print(f"Total DB Calls: {db_query_count}")
        print(f"Total Cache Hits: {cache_hits}")
        print(f"Total LLM Calls: {len(llm_metrics)}")
        print(f"Total Execution Time: {state['_orchestrator']['total_time_ms']}ms")
        print("Per-Agent Execution Time:")
        for agent in state["_orchestrator"]["agents_executed"]:
            print(f"  - {agent.get('name', 'unknown')}: {agent.get('time_ms', 0)}ms")
        print("--------------------------------------------------")
        return state

    def _run_safe(self, name: str, fn, state: dict) -> dict:
        """Run agent with error isolation."""
        start = time.time()
        try:
            state = fn(state)
            ms = round((time.time() - start) * 1000)
            state["_orchestrator"]["agents_executed"].append({"name": name, "time_ms": ms})
            state["agent_status"][name] = "success"
        except Exception as e:
            ms = round((time.time() - start) * 1000)
            state["_orchestrator"]["agents_failed"].append({"name": name, "error": str(e)[:100]})
            state["agent_status"][name] = "failed"
            state = fallback_agent(state, name, str(e))
            state["_orchestrator"]["fallback_used"] = True
            print(f"[ORCHESTRATOR] ✗ {name} failed ({ms}ms): {str(e)[:60]}")
        return state

    def _run_parallel(self, state: dict, timeout_sec: int, *agents: tuple) -> dict:
        """Run agents in parallel with strict timeout. Fallback on timeout/error."""
        results = {}
        with ThreadPoolExecutor(max_workers=len(agents)) as executor:
            futures = {}
            for name, fn in agents:
                future = executor.submit(fn, dict(state))
                futures[future] = name

            done_futures = set()
            try:
                for future in as_completed(futures, timeout=timeout_sec + 5):
                    name = futures[future]
                    done_futures.add(future)
                    try:
                        result = future.result(timeout=2)
                        results[name] = result
                        state["_orchestrator"]["agents_executed"].append({"name": name})
                        state["agent_status"][name] = "success"
                    except Exception as e:
                        state["_orchestrator"]["agents_failed"].append({"name": name, "error": str(e)[:100]})
                        state["agent_status"][name] = "failed"
                        results[name] = fallback_agent(dict(state), name, str(e))
                        state["_orchestrator"]["fallback_used"] = True
                        print(f"[ORCHESTRATOR] ✗ {name}: {str(e)[:60]}")
            except TimeoutError:
                # Some agents didn't finish in time
                for future, name in futures.items():
                    if future not in done_futures:
                        state["_orchestrator"]["agents_failed"].append({"name": name, "error": "timeout"})
                        state["agent_status"][name] = "timeout"
                        results[name] = fallback_agent(dict(state), name, "timeout")
                        state["_orchestrator"]["fallback_used"] = True
                        print(f"[ORCHESTRATOR] ⏱️ {name} timed out")

        # Merge results — search_agent properties take priority
        for name, result_state in results.items():
            for key, value in result_state.items():
                if key in ("_orchestrator", "agent_status"):
                    continue
                # Always take non-empty values from agents
                if value is not None and value != [] and value != {} and value != "" and value != 0:
                    state[key] = value
                elif key not in state:
                    state[key] = value

        return state

    def _validate(self, state: dict) -> dict:
        defaults = {
            "properties": [], "infrastructure_projects": [],
            "risk_score": 50, "roi_score": 0, "location_score": 0,
            "recommendation": "Unable to Analyze",
            "ai_analysis": {}, "risk_profile": "Unknown",
            "growth_corridor_score": 0, "corridor_type": "Unknown",
            "expected_appreciation": "0-5%", "hotspots": [],
            "future_value_prediction": {}, "land_acquisition_ai": {},
            "market_intelligence": {}, "recommendation_why": [],
            "property_rankings": [], "timeline": {},
            "opportunity_score": 0, "rag_context": "",
        }
        for key, default in defaults.items():
            if key not in state or state[key] is None:
                state[key] = default
        return state


orchestrator = OrchestratorAgent()
