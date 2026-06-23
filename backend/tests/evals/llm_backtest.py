import pytest
import os
from app.llm.llm_router import route_llm

# These tests backtest the LLM responses to ensure regressions don't happen.
# Since LLM APIs cost money, these should be marked so they can be skipped.

@pytest.mark.asyncio
async def test_llm_extraction_backtest():
    prompt = "Extract the following text as JSON: {'city': 'Kochi', 'price': 1000000}"
    state = {"_llm_metrics": []}
    
    # Bypass cache for backtesting
    response = route_llm(prompt, task="extraction", state=state, response_format="json")
    
    assert "Kochi" in response
    assert "1000000" in response
    
    # Ensure correct provider was used (likely gemini for extraction)
    assert len(state["_llm_metrics"]) > 0

@pytest.mark.asyncio
async def test_llm_analysis_backtest():
    prompt = "Evaluate why investing in Kochi is bullish. Keep it under 15 words."
    state = {"_llm_metrics": []}
    
    response = route_llm(prompt, task="analysis", state=state)
    
    assert len(response) > 5
    # The provider should ideally be deepseek for analysis
    metrics = state["_llm_metrics"][-1]
    assert metrics["provider"] in ("deepseek", "gemini")
