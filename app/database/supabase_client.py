from functools import lru_cache
from supabase import create_client, Client

from app.config import settings


@lru_cache
def get_supabase_client() -> Client:
    """
    Returns a cached Supabase client instance.
    @lru_cache ensures we only create ONE client for the lifetime of the app
    instead of opening a new connection on every request.
    """
    return create_client(settings.supabase_url, settings.supabase_key)