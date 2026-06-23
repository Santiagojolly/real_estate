"""
Simple Auth — just extracts user ID from token header.
No JWT verification on every request (Supabase handles that at login).
"""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

security = HTTPBearer(auto_error=False)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Extract user ID from token. Token format: 'userid:email' or Supabase JWT."""
    if not credentials:
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = credentials.credentials

    # Simple token format from our auth: "userid:email"
    if ":" in token and len(token) < 200:
        parts = token.split(":", 1)
        return {"id": parts[0], "email": parts[1] if len(parts) > 1 else ""}

    # Supabase JWT — decode payload without verification
    import json, base64
    try:
        payload_b64 = token.split(".")[1]
        padding = 4 - len(payload_b64) % 4
        if padding != 4:
            payload_b64 += "=" * padding
        payload = json.loads(base64.urlsafe_b64decode(payload_b64))
        return {"id": payload.get("sub", "anonymous"), "email": payload.get("email", "")}
    except Exception:
        # If all else fails, use token hash as user ID
        import hashlib
        uid = hashlib.md5(token.encode()).hexdigest()[:16]
        return {"id": uid, "email": ""}


def get_optional_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict | None:
    """Returns user or None (never raises)."""
    if not credentials:
        return None
    try:
        return get_current_user(credentials)
    except Exception:
        return None
