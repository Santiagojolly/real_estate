"""
Analysis API — Main AI pipeline endpoint.
No auth required to generate reports (auth is optional for user_id tracking).
"""

from fastapi import APIRouter, BackgroundTasks, Request
from app.schemas.search import SearchRequest
from app.services.analysis_service import analysis_service

router = APIRouter()


@router.post("/search")
async def search_land(request: SearchRequest, background_tasks: BackgroundTasks, req: Request):
    """Run AI analysis pipeline. Auth is optional (for report ownership)."""
    data = request.model_dump()

    # Try to extract user_id from Authorization header (optional)
    auth_header = req.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        if ":" in token:
            data["_user_id"] = token.split(":")[0]
        else:
            # JWT — extract sub from payload
            try:
                import json, base64
                payload_b64 = token.split(".")[1]
                padding = 4 - len(payload_b64) % 4
                if padding != 4:
                    payload_b64 += "=" * padding
                payload = json.loads(base64.urlsafe_b64decode(payload_b64))
                data["_user_id"] = payload.get("sub", "")
            except Exception:
                pass

    result = analysis_service.process_search(data, background_tasks)
    return result
