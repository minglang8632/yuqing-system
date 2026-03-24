from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class SentimentType(str):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"

class YuqingItem(BaseModel):
    id: str
    title: str
    content: str
    source: str
    author: str
    publish_time: str
    url: str
    sentiment: str  # positive/neutral/negative
    sentiment_score: float
    keywords: List[str]
    heat: int
    comments: int = 0
    likes: int = 0
    shares: int = 0
    influence_score: float = 0.0
    cluster_id: int = 0

class YuqingListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    list: List[YuqingItem]

class AlertRule(BaseModel):
    id: str
    name: str
    keywords: List[str]
    threshold: int = 10
    sentiment_filter: Optional[str] = None
    enabled: bool = True
    channels: List[str] = ["web"]
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())

class AlertRecord(BaseModel):
    id: str
    rule_id: str
    rule_name: str
    item: YuqingItem
    message: str
    channel: str
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat())
