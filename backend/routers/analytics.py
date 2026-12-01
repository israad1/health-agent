from fastapi import APIRouter, Depends
from supabase import Client
from backend.db.database import get_supabase
from backend.db.interactions import get_analytics, get_recent_interactions

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary")
def get_summary(db: Client = Depends(get_supabase)):
    return get_analytics(db)


@router.get("/recent-calls")
def recent_calls(limit: int = 20, db: Client = Depends(get_supabase)):
    return {"interactions": get_recent_interactions(db, limit)}
