from app.supabase_rest import SupabaseRestClient

# Singleton REST client – created once, shared across requests.
rest_client = SupabaseRestClient()


async def get_rest_client() -> SupabaseRestClient:
    return rest_client
