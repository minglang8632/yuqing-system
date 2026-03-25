from fastapi import APIRouter, Query
from typing import Optional, List
from config import get_client
from services.mysql_client import get_negative_items

router = APIRouter(prefix="/api/yuqing", tags=["舆情"])

@router.get("/list")
def list_yuqing(
    keyword: str = Query(""),
    sources: str = Query(""),  # comma-separated
    sentiment: str = Query(""),
    start_time: str = Query(""),
    end_time: str = Query(""),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    source_list = [s.strip() for s in sources.split(",") if s.strip()]
    result = get_client().search(
        keyword=keyword,
        sources=source_list or None,
        sentiment=sentiment,
        start_time=start_time,
        end_time=end_time,
        page=page,
        page_size=page_size,
    )
    return result

@router.get("/detail/{item_id}")
def get_yuqing_detail(item_id: str):
    return get_client().get_detail(item_id)

@router.get("/dashboard")
def dashboard():
    return get_client().get_dashboard_summary()

@router.get("/negative")
def negative_items(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    return get_negative_items(page=page, page_size=page_size)
