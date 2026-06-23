"""
Requirement Agent
Classifies risk profile and investment type based on input budget.
"""


def requirement_agent(state: dict) -> dict:

    budget = state.get("budget", 0)

    # Ensure budget is a number
    try:
        budget = int(budget)
    except (ValueError, TypeError):
        budget = 0

    if budget <= 0:
        risk = "Unknown"
    elif budget < 2000000:
        risk = "High"
    elif budget < 10000000:
        risk = "Medium"
    else:
        risk = "Low"

    state["risk_profile"] = risk
    state["investment_type"] = "Land Appreciation"

    return state
