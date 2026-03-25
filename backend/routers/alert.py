from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from services.mysql_client import (
    get_alert_rules, add_alert_rule, delete_alert_rule,
    get_alert_records, add_alert_record,
    get_alert_recipients, add_alert_recipient, delete_alert_recipient,
    get_alert_keywords, add_alert_keyword, delete_alert_keyword,
)

router = APIRouter(prefix="/api/alerts", tags=["预警"])

class CreateAlertRule(BaseModel):
    name: str
    keywords: List[str]
    threshold: int = 10
    sentiment_filter: Optional[str] = None
    channels: List[str] = ["web"]

class CreateAlertRecord(BaseModel):
    rule_id: int
    rule_name: str
    item_id: str = ""
    item_title: str = ""
    keyword: str = ""
    heat: int = 0
    sentiment: str = "中性"

@router.get("/rules")
def list_rules():
    return {"code": 0, "data": get_alert_rules()}

@router.post("/rules")
def create_rule(rule: CreateAlertRule):
    kw = ",".join(rule.keywords) if rule.keywords else ""
    sent = rule.sentiment_filter or "中性"
    ch = rule.channels[0] if rule.channels else "web"
    new_rule = add_alert_rule(
        name=rule.name,
        keyword=kw,
        threshold=rule.threshold,
        sentiment=sent,
        channel=ch,
    )
    return {"code": 0, "data": new_rule}

@router.delete("/rules/{rule_id}")
def remove_rule(rule_id: int):
    ok = delete_alert_rule(rule_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Rule not found")
    return {"code": 0, "msg": "deleted"}

@router.get("/records")
def list_records():
    return {"code": 0, "data": get_alert_records()}

@router.post("/records")
def create_record(record: CreateAlertRecord):
    add_alert_record(
        rule_id=record.rule_id,
        item_id=record.item_id or "",
        item_title=record.item_title,
        keyword=record.keyword,
        heat=record.heat,
        sentiment=record.sentiment or "中性",
    )
    return {"code": 0, "msg": "ok"}

# ─── 预警接收人 ───────────────────────────────
class CreateRecipient(BaseModel):
    name: str
    phone: str = ""
    email: str = ""
    role: str = "接收人"

@router.get("/recipients")
def list_recipients():
    return {"code": 0, "data": get_alert_recipients()}

@router.post("/recipients")
def create_recipient(r: CreateRecipient):
    new = add_alert_recipient(name=r.name, phone=r.phone, email=r.email, role=r.role)
    return {"code": 0, "data": new}

@router.delete("/recipients/{recipient_id}")
def remove_recipient(recipient_id: int):
    ok = delete_alert_recipient(recipient_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Recipient not found")
    return {"code": 0, "msg": "deleted"}

# ─── 预警关键词 ───────────────────────────────
class CreateKeyword(BaseModel):
    keyword: str
    remark: str = ""

@router.get("/keywords")
def list_keywords():
    return {"code": 0, "data": get_alert_keywords()}

@router.post("/keywords")
def create_keyword(k: CreateKeyword):
    new = add_alert_keyword(keyword=k.keyword, remark=k.remark)
    return {"code": 0, "data": new}

@router.delete("/keywords/{keyword_id}")
def remove_keyword(keyword_id: int):
    ok = delete_alert_keyword(keyword_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Keyword not found")
    return {"code": 0, "msg": "deleted"}
