from fastapi import APIRouter, Query
from config import get_client

router = APIRouter(prefix="/api/stats", tags=["统计"])

@router.get("/report")
def report(
    start_date: str = Query(""),
    end_date: str = Query(""),
):
    if not start_date:
        from datetime import datetime, timedelta
        end = datetime.now()
        start = end - timedelta(days=7)
        start_date = start.strftime("%Y-%m-%d")
        end_date = end.strftime("%Y-%m-%d")
    return get_client().get_stats(start_date, end_date)
