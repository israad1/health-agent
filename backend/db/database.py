from supabase import create_client, Client
from backend.config import get_settings
from functools import lru_cache

_client: Client | None = None


@lru_cache()
def get_supabase() -> Client:
    settings = get_settings()
    return create_client(settings.supabase_url, settings.supabase_service_role_key)
