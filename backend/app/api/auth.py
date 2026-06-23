"""
Auth API — Simple password verification via Supabase.
No email confirmation. Instant signup + login.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.supabase import supabase

router = APIRouter()


class SignupRequest(BaseModel):
    email: str
    password: str
    fullName: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


@router.post("/signup")
async def signup(req: SignupRequest):
    """Create account instantly (no email confirmation)."""
    try:
        # Admin create — auto-confirms, no email sent
        result = supabase.auth.admin.create_user({
            "email": req.email,
            "password": req.password,
            "email_confirm": True,
            "user_metadata": {"full_name": req.fullName},
        })

        if not result.user:
            raise HTTPException(status_code=400, detail="Signup failed")

        user_id = result.user.id

        # Create simple token (user_id:email)
        token = f"{user_id}:{req.email}"

        return {
            "token": token,
            "user": {
                "id": user_id,
                "email": req.email,
                "fullName": req.fullName,
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        msg = str(e).lower()
        if "already" in msg or "exists" in msg or "duplicate" in msg:
            raise HTTPException(status_code=400, detail="Email already registered. Please sign in.")
        if "not allowed" in msg:
            # Fallback: try standard signup
            try:
                return await _fallback_signup(req)
            except Exception:
                raise HTTPException(status_code=400, detail="Signup temporarily unavailable. Try again later.")
        raise HTTPException(status_code=400, detail=f"Signup failed: {str(e)[:100]}")


async def _fallback_signup(req: SignupRequest):
    """Fallback signup using standard auth (if admin API is restricted)."""
    result = supabase.auth.sign_up({
        "email": req.email,
        "password": req.password,
        "options": {"data": {"full_name": req.fullName}}
    })
    if not result.user:
        raise Exception("Signup failed")

    user_id = result.user.id
    token = f"{user_id}:{req.email}"

    # Try to auto-confirm
    try:
        supabase.auth.admin.update_user_by_id(user_id, {"email_confirm": True})
    except Exception:
        pass

    return {
        "token": token,
        "user": {"id": user_id, "email": req.email, "fullName": req.fullName}
    }


@router.post("/login")
async def login(req: LoginRequest):
    """Sign in — verifies password via Supabase."""
    try:
        result = supabase.auth.sign_in_with_password({
            "email": req.email,
            "password": req.password,
        })

        if not result.user:
            raise HTTPException(status_code=401, detail="Invalid email or password.")

        user_id = result.user.id
        full_name = (result.user.user_metadata or {}).get("full_name", "")

        # Simple token
        token = f"{user_id}:{req.email}"

        return {
            "token": token,
            "user": {
                "id": user_id,
                "email": req.email,
                "fullName": full_name,
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid email or password.")
