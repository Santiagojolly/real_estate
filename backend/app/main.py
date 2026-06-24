from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.health import router as health_router
from app.api.auth import router as auth_router
from app.api.analysis import router as analysis_router
from app.api.database import router as database_router
from app.api.properties import router as properties_router
from app.api.reports import router as reports_router
from app.api.watchlist import router as watchlist_router
from app.api.search_history import router as search_history_router
from app.api.infrastructure import router as infrastructure_router
from app.api.enrichment import router as enrichment_router
from app.api.dashboard import router as dashboard_router
from app.scheduler.infrastructure_refresh import start_refresh_scheduler
from app.scheduler.property_refresh_scheduler import start_property_scheduler
from app.scheduler.property_enrichment_job import start_enrichment_scheduler
from app.scheduler.dataset_cleaner_scheduler import start_cleaner_scheduler
from app.services.geocoding_service import backfill_missing_coordinates


from app.cache.infrastructure_cache import infra_cache

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: preload cache, geocode, start schedulers."""
    print("[STARTUP] Preloading infrastructure cache...")
    # Run preload in background thread to not block startup
    import threading
    threading.Thread(target=infra_cache.load_all, daemon=True).start()
    print("[STARTUP] Geocoding properties with missing coordinates...")
    try:
        stats = backfill_missing_coordinates()
        print(f"[STARTUP] Geocode complete: {stats}")
    except Exception as e:
        print(f"[STARTUP] Geocode backfill error (non-fatal): {e}")

    print("[STARTUP] Starting background schedulers...")
    start_refresh_scheduler()
    start_property_scheduler()
    start_enrichment_scheduler()
    start_cleaner_scheduler()
    print("[STARTUP] All schedulers running.")
    yield


app = FastAPI(
    title="LAIS Backend",
    description="Land Acquisition Intelligence System API",
    version="2.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://landais.netlify.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
import time
from app.cache.redis_service import redis_service

class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        
        # Log to Redis
        try:
            path = request.url.path
            if path.startswith("/api/"):
                # Track hit count
                metric_key = f"metrics:endpoint:{path}"
                count_cached = redis_service.get(metric_key) or 0
                redis_service.set(metric_key, count_cached + 1, ttl_seconds=86400 * 7) # 7 days
                
                # We could also log average time, but count is sufficient for basic metrics
                print(f"[METRICS] {request.method} {path} - {process_time:.3f}s")
        except Exception:
            pass
            
        return response

app.add_middleware(MetricsMiddleware)

# Routes
app.include_router(health_router, prefix="/api/health", tags=["Health"])
app.include_router(auth_router, prefix="/api/auth", tags=["Auth"])
app.include_router(analysis_router, prefix="/api/analysis", tags=["Analysis"])
app.include_router(properties_router, prefix="/api/properties", tags=["Properties"])
app.include_router(reports_router, prefix="/api/reports", tags=["Reports"])
app.include_router(watchlist_router, prefix="/api/watchlist", tags=["Watchlist"])
app.include_router(search_history_router, prefix="/api/search-history", tags=["Search History"])
app.include_router(infrastructure_router, prefix="/api/infrastructure", tags=["Infrastructure"])
app.include_router(enrichment_router, prefix="/api/enrichment", tags=["Enrichment"])
app.include_router(database_router, prefix="/api/database", tags=["Database"])
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["Dashboard"])


@app.get("/")
def root():
    return {
        "name": "LAIS Backend",
        "version": "2.1.0",
        "status": "running",
        "endpoints": {
            "analysis": "/api/analysis/search",
            "properties": "/api/properties",
            "reports": "/api/reports",
            "watchlist": "/api/watchlist",
            "search_history": "/api/search-history",
            "infrastructure": "/api/infrastructure",
            "enrichment": "/api/enrichment",
            "health": "/api/health",
        }
    }
