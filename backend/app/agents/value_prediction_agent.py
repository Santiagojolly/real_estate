def value_prediction_agent(state: dict) -> dict:
    """
    Predicts the future value of the top property (or search budget) in 1, 3, and 5 years.
    """
    properties = state.get("properties", [])
    budget = state.get("budget", 0)

    # Use first property price if available, otherwise fallback to budget
    if properties:
        current_price = properties[0].get("price", budget)
    else:
        current_price = budget

    if not current_price:
        state["future_value_prediction"] = {
            "current_price": 0,
            "predicted_1_year": 0,
            "predicted_3_year": 0,
            "predicted_5_year": 0
        }
        return state

    growth_corridor_score = state.get("growth_corridor_score", 50)
    roi_score = state.get("roi_score", 50)
    score_avg = (growth_corridor_score + roi_score) / 2

    # Dynamic compound growth rates based on average score
    r_1 = (score_avg / 100) * 0.12 + 0.03
    r_3 = (score_avg / 100) * 0.11 + 0.028
    r_5 = (score_avg / 100) * 0.11 + 0.031

    val_1 = current_price * (1 + r_1)
    val_3 = current_price * ((1 + r_3) ** 3)
    val_5 = current_price * ((1 + r_5) ** 5)

    # Clean rounding based on magnitude of the price
    if current_price >= 2000000:
        predicted_1 = round(val_1, -5)
        predicted_3 = round(val_3, -5)
        predicted_5 = round(val_5, -5)
    elif current_price >= 500000:
        predicted_1 = round(val_1, -4)
        predicted_3 = round(val_3, -4)
        predicted_5 = round(val_5, -4)
    else:
        predicted_1 = round(val_1, -3)
        predicted_3 = round(val_3, -3)
        predicted_5 = round(val_5, -3)

    state["future_value_prediction"] = {
        "current_price": int(current_price),
        "predicted_1_year": int(predicted_1),
        "predicted_3_year": int(predicted_3),
        "predicted_5_year": int(predicted_5)
    }

    return state
