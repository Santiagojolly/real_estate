import time
from app.core.local_db import get_connection
from app.collectors.market_collector import collect_market_metrics

class MarketAnalysisService:
    def refresh_market_trends(self, location: str) -> dict:
        """Collects latest market metrics and saves/updates them in the local database."""
        metrics = collect_market_metrics(location)
        
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        INSERT OR REPLACE INTO market_trends (location, growth_rate, avg_price, demand_score, market_sentiment, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (metrics["location"], metrics["growth_rate"], metrics["avg_price"], 
              metrics["demand_score"], metrics["market_sentiment"], time.strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit()
        conn.close()
        
        print(f"[MARKET SERVICE] Refreshed trends for {location}: sentiment={metrics['market_sentiment']}, demand={metrics['demand_score']}")
        return metrics

    def get_trends_for_location(self, location: str) -> dict:
        """Retrieves cached market trends from local SQLite, refreshing them if not found."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM market_trends WHERE location = ?", (location,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "location": row["location"],
                "growth_rate": row["growth_rate"],
                "avg_price": row["avg_price"],
                "demand_score": row["demand_score"],
                "market_sentiment": row["market_sentiment"]
            }
        
        # Fallback to live refresh
        return self.refresh_market_trends(location)

market_analysis_service = MarketAnalysisService()
