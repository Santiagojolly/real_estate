"""
Scoring Service
Simple, correct weighted calculations.
"""


class ScoringService:

    def calculate_infrastructure_score(self, projects: list) -> int:
        """
        Calculate infrastructure score = average of impact_score across all projects.
        """
        if not projects:
            return 0

        total = sum(
            project.get("impact_score", 0)
            for project in projects
        )

        score = max(0, min(100, round(total / len(projects))))

        print(f"[SCORING] Infra: {len(projects)} projects, total={total}, avg={score}")

        return score

    def calculate_base_property_scores(self, price: int, area: str, prop_type: str, location: str) -> dict:
        """
        Dynamically calculates base scores for a property based on its attributes.
        Replaces the hardcoded 50s with realistic math-driven estimates.
        """
        import hashlib
        
        # 1. Base deterministic variety based on location hash
        loc_hash = int(hashlib.md5(location.lower().encode()).hexdigest()[:6], 16)
        loc_variance = (loc_hash % 20) - 10  # -10 to +10

        # 2. Parse area to get price per unit if possible
        price_per_sqft = 0
        area_sqft = 0
        if area:
            import re
            m = re.search(r"([\d,.]+)", area)
            if m:
                val = float(m.group(1).replace(",", ""))
                unit = area.lower()
                if "cent" in unit:
                    area_sqft = val * 435.6
                elif "acre" in unit:
                    area_sqft = val * 43560
                elif "sq" in unit and "yd" in unit:
                    area_sqft = val * 9
                elif "sq" in unit and "m" in unit:
                    area_sqft = val * 10.764
                else:
                    area_sqft = val # assume sqft
                
                if area_sqft > 0:
                    price_per_sqft = price / area_sqft

        # 3. Base Investment Score
        inv_score = 65 + loc_variance
        
        if prop_type.lower() == "land":
            inv_score += 10  # Land appreciates better
        elif prop_type.lower() == "commercial":
            inv_score += 15  # Commercial has higher yield
        
        if price_per_sqft > 0:
            if price_per_sqft < 2000:
                inv_score += 10  # Undervalued
            elif price_per_sqft > 10000:
                inv_score -= 15  # Overvalued/Premium

        # 4. Growth Score
        growth_score = 60 + loc_variance
        if "kochi" in location.lower() or "trivandrum" in location.lower() or "kakkanad" in location.lower():
            growth_score += 15  # Hubs grow faster
            
        # 5. Risk Score
        risk_score = 45 - loc_variance
        if price > 50000000: # > 5Cr
            risk_score += 20 # High capital = higher risk
        if prop_type.lower() == "agricultural":
            risk_score += 15 # Regulatory risks
            
        # 6. ROI Forecast
        roi_forecast = 8.0 + (inv_score - 50) * 0.1 + (growth_score - 50) * 0.05
        
        return {
            "investment_score": max(20, min(95, int(inv_score))),
            "growth_score": max(20, min(95, int(growth_score))),
            "risk_score": max(10, min(90, int(risk_score))),
            "roi_forecast": round(max(4.0, min(25.0, roi_forecast)), 1)
        }

    def calculate_roi(
        self,
        property_data: dict,
        infra_score: int,
        risk_score: int = None,
        location_score: int = None,
        market_score: int = None
    ) -> int:
        """
        ROI = Investment * 0.25 + Growth * 0.20 + Infra * 0.20 + Location * 0.20 + Market * 0.15
        """
        investment = property_data.get("investment_score", 50)
        growth = property_data.get("growth_score", 50)

        # If location_score or market_score is not passed, resolve from property_data or default
        if location_score is None:
            location_score = property_data.get("location_score", 50)

        if market_score is None:
            # Try to resolve market score using the SQLite cache for the property's location
            market_score = 50
            loc = property_data.get("location", "")
            if loc:
                try:
                    from app.core.local_db import get_connection
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT demand_score FROM market_trends WHERE location = ?", (loc,))
                    row = cursor.fetchone()
                    if row:
                        market_score = row["demand_score"]
                    conn.close()
                except Exception:
                    pass

        roi = round(
            investment * 0.25 +
            growth * 0.20 +
            infra_score * 0.20 +
            location_score * 0.20 +
            market_score * 0.15
        )

        print(f"[SCORING] ROI: investment={investment}*0.25 + growth={growth}*0.20 + infra={infra_score}*0.20 + location={location_score}*0.20 + market={market_score}*0.15 = {roi}")

        return max(0, min(100, roi))

    def calculate_risk_score(
        self,
        property_data: dict,
        infra_count: int = None,
        infra_impact: int = None,
        market_strength: int = None,
        location_strength: int = None
    ) -> int:
        """
        Risk = BaseRisk * (1.5 - InfraImpact/100) * (1.5 - MarketStrength/100) * (1.5 - LocationStrength/100)
        """
        base_risk = property_data.get("risk_score", 50)

        # Resolve infra impact
        if infra_impact is None:
            if infra_count is not None:
                # Approximate infra impact from count
                infra_impact = min(infra_count * 10, 100)
            else:
                infra_impact = 50

        # Resolve market strength
        if market_strength is None:
            market_strength = 50
            loc = property_data.get("location", "")
            if loc:
                try:
                    from app.core.local_db import get_connection
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT demand_score FROM market_trends WHERE location = ?", (loc,))
                    row = cursor.fetchone()
                    if row:
                        market_strength = row["demand_score"]
                    conn.close()
                except Exception:
                    pass

        # Resolve location strength
        if location_strength is None:
            location_strength = property_data.get("location_score", 50)

        # Multipliers
        infra_mult = max(0.5, min(1.5, 1.5 - (infra_impact / 100.0)))
        market_mult = max(0.5, min(1.5, 1.5 - (market_strength / 100.0)))
        location_mult = max(0.5, min(1.5, 1.5 - (location_strength / 100.0)))

        risk = round(base_risk * infra_mult * market_mult * location_mult)
        risk = max(0, min(100, risk))

        print(f"[SCORING] Risk: base={base_risk}, infra_mult={infra_mult:.2f}, market_mult={market_mult:.2f}, location_mult={location_mult:.2f} => risk={risk}")
        return risk

    def calculate_growth_corridor_score(
        self,
        project_count: int,
        avg_impact: float,
        job_growth_factor: float,
        market_demand: float
    ) -> int:
        """
        GrowthCorridor = round(InfraDensity * 30 + AvgImpact * 40 + JobGrowthFactor * 15 + MarketDemand * 15)
        """
        infra_density = min(project_count / 5.0, 1.0)
        avg_impact_norm = avg_impact / 100.0
        market_demand_norm = market_demand / 100.0

        score = round(
            infra_density * 30 +
            avg_impact_norm * 40 +
            job_growth_factor * 15 +
            market_demand_norm * 15
        )
        print(f"[SCORING] Growth Corridor: density={infra_density:.2f}*30 + impact={avg_impact_norm:.2f}*40 + jobs={job_growth_factor:.2f}*15 + market={market_demand_norm:.2f}*15 = {score}")
        return max(0, min(100, score))

    def calculate_opportunity_score(
        self,
        roi_score: int,
        growth_corridor_score: int,
        risk_score: int,
        market_demand: int
    ) -> int:
        """
        OpportunityScore = round(ROI * 0.40 + GrowthCorridor * 0.30 + (100 - Risk) * 0.20 + MarketDemand * 0.10)
        """
        opp = round(
            roi_score * 0.40 +
            growth_corridor_score * 0.30 +
            (100 - risk_score) * 0.20 +
            market_demand * 0.10
        )
        print(f"[SCORING] Opportunity Score: roi={roi_score}*0.4 + growth={growth_corridor_score}*0.3 + safety={(100 - risk_score)}*0.2 + market={market_demand}*0.1 = {opp}")
        return max(0, min(100, opp))

    def get_recommendation(self, roi_score: int) -> str:
        """Map ROI score to recommendation."""
        if roi_score >= 85:
            return "Strong Buy"
        elif roi_score >= 70:
            return "Buy"
        elif roi_score >= 55:
            return "Watch"
        elif roi_score >= 40:
            return "Hold"
        else:
            return "Avoid"


scoring_service = ScoringService()
