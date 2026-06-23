from supabase import create_client

from app.core.config import (
    SUPABASE_URL,
    SUPABASE_SERVICE_KEY
)

# Use service role key for full access (admin operations, bypasses RLS)
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_KEY
)
