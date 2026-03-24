from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from models.schemas import AlertRule, AlertRecord, YuqingItem
from services.mock_client import get_alert_rules, add_alert_rule, delete_alert_rule, get_alert_records, add_alert_record
import uuid

router = APIRouter(prefix="/api/alerts", tags=["预警"])

class CreateAlertRule(BaseModel):
    name: str
    keywords: List[str]
    threshold: int = 10
    sentiment_filter: Optional[str] = None
    channels: List[str] = ["web"]

class CreateAlertRecord(BaseModel):
    rule_id: str
    rule_name: str
    item: YuqingItem
    message: str
    channel: str = "web"

@router.get("/rules")
def list_rules():
    return {"code": 0, "data": get_alert_rules()}

@router.post("/rules")
def create_rule(rule: CreateAlertRule):
    new_rule = AlertRule(
        id=str(uuid.uuid4())[:8],
        name=rule.name,
        keywords=rule.keywords,
        threshold=rule.threshold,
        sentiment_filter=rule.sentiment_filter,
        channels=rule.channels,
    )
    add_alert_rule(new_rule)
    return {"code": 0, "data": new_rule}

@router.delete("/rules/{rule_id}")
def remove_rule(rule_id: str):
    ok = delete_alert_rule(rule_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"code": 0, "msg": "deleted"}

@router.get("/records")
def list_records():
    return {"code": 0, "data": get_alert_records()}

@router.post("/records")
def create_record(record: CreateAlertRecord):
    new_record = AlertRecord(
        id=str(uuid.uuid4())[:8],
        rule_id=record.rule_id,
        rule_name=record.rule_name,
        item=record.item,
        message=record.message,
        channel=record.channel,
    )
    add_alert_record(new_record)
    return {"code": 0, "data": new_record}
