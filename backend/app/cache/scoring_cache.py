from app.cache.redis_service import redis_service

def get_cached_score(investment: float, growth: float, infra: float, market: float, location: str) -> dict | None:
    key = f"scoring:{investment}:{growth}:{infra}:{market}:{location}"
    return redis_service.get(key)

def set_cached_score(investment: float, growth: float, infra: float, market: float, location: str, scores: dict):
    key = f"scoring:{investment}:{growth}:{infra}:{market}:{location}"
    # Cache scores for 24 hours
    redis_service.set(key, scores, ttl_seconds=86400)
