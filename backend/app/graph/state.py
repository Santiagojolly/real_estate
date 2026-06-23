# app/graph/state.py

from typing import TypedDict

class SearchState(TypedDict):

    budget: int
    location: str
    purpose: str
    size: str

    risk_profile: str
    investment_type: str

    properties: list

    infrastructure_projects: list

    roi_score: int

    recommendation: str
    ai_analysis: str

    growth_corridor_score: int
    corridor_type: str
    expected_appreciation: str
    hotspots: list
    future_value_prediction: dict
    land_acquisition_ai: dict

    market_intelligence: dict
    recommendation_why: list
    property_rankings: list
    search_memory: dict

    location_score: int
    metro_distance: float
    airport_distance: float
    rag_context: str
    timeline: dict
    opportunity_score: int