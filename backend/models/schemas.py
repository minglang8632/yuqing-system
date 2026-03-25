from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class YuqingItem(BaseModel):
    id: int
    platform_type: str = ""
    source: str = ""
    title: str = ""
    content: str = ""
    url: str = ""
    publish_time: str = ""
    sentiment: str = "中性"
    author: str = ""
    original_author: str = ""
    publish_region: str = ""
    mention_region: str = ""
    followers: int = 0
    emotion_word: str = ""
    ip_location: str = ""
    file_name: str = ""
    heat: int = 0
    keywords: List[str] = []

class YuqingListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    list: List[YuqingItem]

class AlertRule(BaseModel):
    id: int
    name: str
    keywords: List[str] = []
    threshold: int = 10
    sentiment_filter: Optional[str] = None
    enabled: bool = True
    channels: List[str] = ["web"]
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())

class AlertRecord(BaseModel):
    id: int
    rule_id: int
    rule_name: str
    item_id: str = ""
    item_title: str = ""
    keyword: str = ""
    heat: int = 0
    sentiment: str = "中性"
    channel: str = "web"
    triggered_at: str = Field(default_factory=lambda: datetime.now().isoformat())
