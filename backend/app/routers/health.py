from fastapi import APIRouter, Depends

from app.database import get_rest_client
from app.supabase_rest import SupabaseRestClient

router = APIRouter(tags=["Health"])


@router.get("/api/v1/health")
async def health_check():
    return {"status": "ok", "service": "uk-geodata-api"}


@router.get("/api/v1/health/db")
async def health_check_db(client: SupabaseRestClient = Depends(get_rest_client)):
    try:
        ok = await client.health()
        if ok:
            return {"status": "healthy", "database": "connected"}
        return {"status": "degraded", "database": "unreachable"}
    except Exception as e:
        return {"status": "degraded", "database": "unreachable", "error": str(e)}
