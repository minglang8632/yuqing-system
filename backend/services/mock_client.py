"""
Mock API Client - 模拟第三方舆情API返回
实际使用时替换为真实API调用（如新榜/七麦/蝉妈妈）
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

SENTIMENTS = ["positive", "neutral", "negative"]
SOURCES = ["微博", "微信", "抖音", "小红书", "知乎", "B站", "贴吧", "今日头条"]
KEYWORDS_POOL = ["人工智能", "AI", "产品发布", "融资", "收购", "裁员", "监管", "用户增长", "出海", "直播电商", "新能源", "芯片"]
CONTENTS = [
    "某头部科技公司今日发布最新AI产品，引发行业热议，用户反馈积极，市场前景广阔。",
    "监管政策收紧，行业面临新一轮洗牌，专家表示短期承压但长期利好。",
    "该公司完成新一轮数亿元融资，估值突破百亿，投资方表示看好其技术实力。",
    "产品质量问题持续发酵，售后响应滞后，引发用户大量投诉，股价承压。",
    "海外市场拓展顺利，已进入10个国家及地区，本地化运营策略初见成效。",
    "创始团队内部矛盾曝光，核心高管相继离职，公司回应称属正常人员流动。",
    "直播带货数据创新高，单场销售额破亿，分析师上调目标价。",
    "芯片短缺影响持续，供应链危机倒逼国产替代加速，机构看好本土厂商。",
]

def _rand_item(base_time=None) -> Dict:
    if base_time is None:
        base_time = datetime.now()
    t = base_time - timedelta(minutes=random.randint(1, 300))
    return {
        "id": f"yq_{random.randint(10000, 99999)}",
        "title": f"舆情标题：{random.choice(CONTENTS)[:20]}...",
        "content": random.choice(CONTENTS),
        "source": random.choice(SOURCES),
        "author": f"用户{random.randint(1000, 9999)}",
        "publish_time": t.isoformat(),
        "url": f"https://example.com/article/{random.randint(10000,99999)}",
        "sentiment": random.choice(SENTIMENTS),
        "sentiment_score": round(random.uniform(0.2, 0.95), 2),
        "keywords": random.sample(KEYWORDS_POOL, k=random.randint(1, 3)),
        "heat": random.randint(100, 99999),
        "comments": random.randint(0, 5000),
        "likes": random.randint(10, 50000),
        "shares": random.randint(5, 10000),
        "influence_score": round(random.uniform(40, 100), 1),
        "cluster_id": random.randint(1, 5),
    }

def _gen_items(count: int, base_time=None) -> List[Dict]:
    return [_rand_item(base_time) for _ in range(count)]

class MockYuqingClient:
    def __init__(self, api_key: str = "", secret: str = ""):
        self.api_key = api_key
        self.secret = secret
        self._cache = _gen_items(200)

    def search(self, keyword: str = "", sources: List[str] = None,
               sentiment: str = "", start_time: str = "", end_time: str = "",
               page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        items = self._cache[:]
        if keyword:
            items = [i for i in items if keyword.lower() in (i["title"] + i["content"]).lower()]
        if sentiment:
            items = [i for i in items if i["sentiment"] == sentiment]
        if sources:
            items = [i for i in items if i["source"] in sources]
        total = len(items)
        start = (page - 1) * page_size
        end = start + page_size
        return {
            "code": 0, "msg": "success",
            "data": {"total": total, "page": page, "page_size": page_size, "list": items[start:end]}
        }

    def get_detail(self, item_id: str) -> Dict[str, Any]:
        item = next((i for i in self._cache if i["id"] == item_id), self._cache[0])
        spread = {
            "total_reads": item["heat"] * random.randint(5, 20),
            "total_comments": item["comments"] * random.randint(3, 10),
            "total_likes": item["likes"] * random.randint(2, 5),
            "total_shares": item["shares"] * random.randint(2, 8),
            "传播路径": ["微博", "微信", "抖音", "知乎"],
            "关键传播节点": [
                {"name": f"KOL_{random.randint(1,9)}", "followers": random.randint(10, 500)}
                for _ in range(3)
            ],
            "情感演变": [
                {"time": (datetime.now() - timedelta(hours=i)).isoformat(),
                 "score": round(random.uniform(0.3, 0.8), 2)}
                for i in range(24, 0, -3)
            ]
        }
        return {"code": 0, "msg": "success", "data": {**item, "spread_analysis": spread}}

    def get_dashboard_summary(self) -> Dict[str, Any]:
        now = datetime.now()
        return {
            "code": 0, "msg": "success",
            "data": {
                "total_today": random.randint(500, 2000),
                "total_week": random.randint(5000, 20000),
                "negative_today": random.randint(50, 300),
                "negative_ratio": round(random.uniform(0.08, 0.25), 3),
                "avg_heat": random.randint(500, 3000),
                "trend": [
                    {"hour": (now - timedelta(hours=i)).strftime("%H:00"),
                     "positive": random.randint(20, 80),
                     "neutral": random.randint(40, 120),
                     "negative": random.randint(5, 40)}
                    for i in range(23, -1, -1)
                ],
                "source_distribution": [
                    {"name": s, "value": random.randint(100, 1000)} for s in SOURCES[:6]
                ],
                "hot_keywords": [
                    {"word": w, "heat": random.randint(5000, 50000)}
                    for w in ["人工智能", "AI产品", "融资", "监管", "出海", "芯片", "直播", "新能源"]
                ],
                "latest_items": self._cache[:5]
            }
        }

    def get_stats(self, start_date: str, end_date: str) -> Dict[str, Any]:
        days = 7
        return {
            "code": 0, "msg": "success",
            "data": {
                "summary": {
                    "total": random.randint(5000, 10000),
                    "positive": random.randint(2000, 4000),
                    "neutral": random.randint(2000, 4000),
                    "negative": random.randint(500, 2000),
                },
                "daily_trend": [
                    {"date": (datetime.now() - timedelta(days=i)).strftime("%m-%d"),
                     "total": random.randint(500, 2000),
                     "positive": random.randint(100, 500),
                     "negative": random.randint(20, 150)}
                    for i in range(days, -1, -1)
                ],
                "top_keywords": [
                    {"word": w, "count": random.randint(100, 1000)}
                    for w in ["人工智能", "AI", "产品发布", "融资", "监管"]
                ]
            }
        }

# ---- In-memory alert store ----
_alert_rules = []
_alert_records = []

def get_alert_rules():
    return _alert_rules

def add_alert_rule(rule):
    _alert_rules.append(rule)
    return rule

def delete_alert_rule(rule_id: str) -> bool:
    global _alert_rules
    before = len(_alert_rules)
    _alert_rules = [r for r in _alert_rules if r.id != rule_id]
    return len(_alert_rules) < before

def get_alert_records():
    return sorted(_alert_records, key=lambda x: x.created_at, reverse=True)

def add_alert_record(record):
    _alert_records.append(record)
