"""
Mock API Client - 模拟第三方舆情API返回（建外街道数据）
"""
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

SENTIMENTS = ["positive", "neutral", "negative"]
SOURCES = ["微博", "微信公众号", "抖音", "小红书", "知乎", "B站", "今日头条"]

# 建外街道关键词
LANDMARKS = ["建外SOHO", "中海广场", "建外万达", "中国尊", "国贸商城", "IFC", "银泰中心", "光华路SOHO"]
ENTERPRISES = ["丰田中国", "慕尼黑再保险", "三星中国", "LG北京", "SK大厦", "正大中心"]
GOVERNANCE = ["建外街道办", "朝阳区政务", "建外城管", "建外综治", "建外网格"]
TOPICS = [
    "物业管理", "垃圾分类", "停车难", "占道经营", "违建治理",
    "疫情防控", "安全生产", "消防安全", "环境整治", "便民服务",
    "营商环境", "企业服务", "社区治理", "接诉即办", "城市更新",
    "噪音扰民", "绿化养护", "公共设施", "交通疏导", "治安维护",
    "人口普查", "疫苗接种", "老龄服务", "青少年活动", "文化活动"
]

CONTENTS = [
    "【建外街道】中海广场周边开展垃圾分类联合执法行动，对违规企业进行宣传教育，督促整改到位。",
    "【建外SOHO】物业联合街道综治办开展安全生产大检查，排查消防隐患3处，已全部整改。",
    "【建外万达】广场周边占道经营现象有所反弹，城管执法队开展专项整治，暂扣经营工具5件。",
    "【中国尊周边】CBD核心区交通疏导方案出台，建外街道配合实施早高峰单向管控。",
    "【国贸商城】消费者投诉增多，区市场监管局建外所介入调解，商家承诺完善售后。",
    "【建外街道】接诉即办平台本月受理居民诉求127件，办结率98.4%，满意率95.2%。",
    "【中海广场】广场外围绿化带改造工程启动，预计工期30天，请周边居民注意绕行。",
    "【建外SOHO】企业服务座谈会召开，丰田中国、慕尼黑再保险等20余家企业参会，反响积极。",
    "【建外街道】养老服务升级，新增2个社区养老驿站，覆盖SOHO、万达周边社区老年居民。",
    "【IFC周边】夜间施工噪音扰民投诉上升，建外城管约谈相关施工单位，要求落实降噪措施。",
    "【建外万达】广场地下停车场改造完成，新增200个车位，缓解周边停车难问题。",
    "【建外街道】城市更新项目启动，光华路SOHO区域外立面整治工程公开招标。",
    "【中国尊】党建服务中心揭牌，建外街道联合楼宇党委打造党建新高地。",
    "【建外街道】SK大厦物业费调整协调会召开，区物价局、业主代表共同参与协商。",
    "【中海广场】周边交通拥堵加剧，街道向朝阳区交通委申请增设信号灯。",
    "【建外SOHO】青少年科普活动室正式开放，首期STEM课程吸引30组家庭参与。",
    "【建外街道】违建拆除行动展开，银泰中心南侧违建已拆除，恢复公共空间。",
    "【国贸商城】促销活动期间人流密集，街道启动大客流应急预案，保障公共安全。",
    "【建外街道】便民服务中心延时服务试运行，工作日延长至晚8点，双休日正常办公。",
    "【中海广场】户外广告牌安全检测完成，3块存在隐患的广告牌已拆除或加固。",
    "【建外街道】人口抽样调查工作启动，调查员持证入户，请居民配合支持。",
    "【正大中心】疫苗接种进楼宇服务获好评，500余名员工完成流感疫苗接种。",
    "【建外SOHO】文化惠民演出精彩纷呈，京剧进楼宇活动吸引白领广泛参与。",
    "【建外街道】优化营商环境出实招，企业登记注册「一窗受理」服务正式上线。",
    "【国贸商城】食品安全抽检结果公布，整体合格率98.6%，对2家问题商户整改。",
    "【建外万达】广场节前安全大检查，消防设施、应急通道均符合要求。",
    "【建外街道】网格化管理见实效，网格员日均处置案事件45件，结案率99%。",
    "【光华路SOHO】道路修复工程启动，建外街道协调交通部门保障通行。",
    "【建外街道】居民议事厅活动常态化，SOHO东区电梯更新方案获居民代表表决通过。",
    "【银泰中心】写字楼下绿地认养活动启动，企业与社区共建绿色办公环境。",
    "【建外街道】12345热线响应提速，平均处理时长缩短至12小时，效率提升30%。",
    "【中海广场】楼宇党组织开展主题党日活动，50余名党员参与志愿服务。",
    "【建外街道】老旧小区改造工程加速，国贸家园外墙保温工程完工90%。",
    "【IFC】商务区配套再升级，无人便利店、共享会议室正式投入运营。",
    "【建外街道】志愿者巡逻队成立，60名居民骨干参与，群防群治力量增强。",
    "【建外SOHO】垃圾分类示范楼宇创建成功，分类准确率达92%，获区级表彰。",
    "【建外街道】应急避难场所公示，辖区7处应急避险点位置及路线图发布。",
    "【正大中心】企业年报培训会召开，30余家中小企业参加，助力合规经营。",
    "【建外万达】广场母婴室升级改造完成，设施更加完善温馨。",
    "【建外街道】社区运动会开幕，趣味项目吸引500余名居民参与。",
    "【中海广场】地下停车场ETC改造完成，车辆通行效率显著提升。",
]

# 舆情事件池（高热度）
HOT_CONTENTS = [
    "【紧急】建外SOHO B座电梯故障困人，物业紧急救援，2人获救无伤亡。",
    "【曝光】中海广场地下停车场违规收费，业主集体投诉，区物价局介入调查。",
    "【突发】国贸商城发生火灾？实为消防演练，建外街道联合多部门开展应急演习。",
    "【关注】建外万达商户与物业纠纷升级，商户称遭强制清退，街道办介入调解。",
    "【投诉】中国尊周边夜间施工严重扰民，12345热线连续接到20余件投诉。",
    "【舆情】网传建外街道城管粗暴执法？街道回应：依法依规，已开展自查。",
    "【突发】大雨致建外SOHO地下空间积水，物业紧急排水，未造成重大损失。",
    "【关注】中海广场外立面瓷砖脱落砸车，物业已启动赔偿程序，安全排查进行中。",
    "【曝光】IFC写字楼空气质量不达标，数十名员工出现不适，卫生部门介入检测。",
    "【投诉】建外街道某社区拆违引发争议，业主质疑程序合法性，街道回应将依法推进。",
]

def _rand_item(base_time=None) -> Dict:
    if base_time is None:
        base_time = datetime.now()
    t = base_time - timedelta(hours=random.randint(1, 72), minutes=random.randint(0, 59))
    is_hot = random.random() < 0.15
    content = random.choice(HOT_CONTENTS) if is_hot else random.choice(CONTENTS)
    title = content[:30] + "..." if len(content) > 30 else content
    keywords = []
    keywords.append(random.choice(LANDMARKS))
    if random.random() > 0.5:
        keywords.append(random.choice(GOVERNANCE))
    if random.random() > 0.6:
        keywords.append(random.choice(TOPICS))
    heat = random.randint(5000, 99999) if is_hot else random.randint(100, 8000)
    sent = "negative" if is_hot and random.random() > 0.3 else random.choice(["positive", "neutral", "negative"])
    return {
        "id": f"yq_{random.randint(10000, 99999)}",
        "title": title,
        "content": content,
        "source": random.choice(SOURCES),
        "author": f"{random.choice(['热心居民', '物业工作人员', '企业HR', '街道办', '网友'])}{random.randint(10, 99)}",
        "publish_time": t.isoformat(),
        "url": f"https://example.com/article/{random.randint(10000,99999)}",
        "sentiment": sent,
        "sentiment_score": round(random.uniform(0.2, 0.95), 2),
        "keywords": keywords[:3],
        "heat": heat,
        "comments": random.randint(0, 2000) if is_hot else random.randint(0, 200),
        "likes": random.randint(10, 10000) if is_hot else random.randint(5, 300),
        "shares": random.randint(5, 3000) if is_hot else random.randint(0, 50),
        "influence_score": round(random.uniform(60, 100), 1) if is_hot else round(random.uniform(30, 70), 1),
        "cluster_id": random.randint(1, 5),
    }

def _gen_items(count: int, base_time=None) -> List[Dict]:
    return [_rand_item(base_time) for _ in range(count)]

class MockYuqingClient:
    def __init__(self, api_key: str = "", secret: str = ""):
        self.api_key = api_key
        self.secret = secret
        self._cache = _gen_items(200)
        self._hot_kws = [
            {"word": w, "heat": random.randint(5000, 50000)}
            for w in ["建外SOHO", "中海广场", "垃圾分类", "占道经营", "停车难", "接诉即办", "物业纠纷", "安全生产", "城市更新", "营商环境"]
        ]

    def search(self, keyword: str = "", sources: List[str] = None,
               sentiment: str = "", start_time: str = "", end_time: str = "",
               page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        items = self._cache[:]
        if keyword:
            kw_lower = keyword.lower()
            items = [i for i in items if kw_lower in (i["title"] + i["content"]).lower()
                     or any(kw_lower in k.lower() for k in i.get("keywords", []))]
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
                {"time": (datetime.now() - timedelta(hours=i)).strftime("%H:%M"),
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
                "total_today": random.randint(80, 200),
                "total_week": random.randint(500, 1500),
                "negative_today": random.randint(5, 30),
                "positive_today": random.randint(30, 100),
                "negative_ratio": round(random.uniform(0.08, 0.20), 3),
                "avg_heat": random.randint(500, 3000),
                # 7日趋势（每日）
                "weekly_trend": [
                    {"date": (now - timedelta(days=i)).strftime("%m-%d"),
                     "total": random.randint(60, 200),
                     "positive": random.randint(20, 80),
                     "neutral": random.randint(20, 70),
                     "negative": random.randint(5, 30)}
                    for i in range(6, -1, -1)
                ],
                "trend": [
                    {"hour": (now - timedelta(hours=i)).strftime("%H:00"),
                     "positive": random.randint(5, 25),
                     "neutral": random.randint(10, 40),
                     "negative": random.randint(1, 12)}
                    for i in range(23, -1, -1)
                ],
                "source_distribution": [
                    {"name": "微博", "value": random.randint(200, 500)},
                    {"name": "微信公众号", "value": random.randint(150, 400)},
                    {"name": "抖音", "value": random.randint(100, 350)},
                    {"name": "小红书", "value": random.randint(50, 200)},
                    {"name": "知乎", "value": random.randint(30, 150)},
                ],
                # 各平台详细数据（情感分布）
                "platform_counts": [
                    {"name": "微博", "positive": random.randint(80,200), "neutral": random.randint(60,150), "negative": random.randint(10,50)},
                    {"name": "抖音", "positive": random.randint(50,120), "neutral": random.randint(40,100), "negative": random.randint(5,30)},
                    {"name": "微信公众号", "positive": random.randint(40,100), "neutral": random.randint(50,120), "negative": random.randint(5,20)},
                    {"name": "小红书", "positive": random.randint(20,60), "neutral": random.randint(15,50), "negative": random.randint(3,15)},
                    {"name": "其他", "positive": random.randint(10,40), "neutral": random.randint(10,30), "negative": random.randint(2,10)},
                ],
                # 区域分布
                "region_distribution": [
                    {"name": "朝阳区", "count": random.randint(200,500)},
                    {"name": "海淀区", "count": random.randint(100,300)},
                    {"name": "东城区", "count": random.randint(80,200)},
                    {"name": "西城区", "count": random.randint(60,150)},
                    {"name": "丰台区", "count": random.randint(40,120)},
                    {"name": "通州区", "count": random.randint(20,80)},
                    {"name": "其他", "count": random.randint(30,100)},
                ],
                # 事件类型分析
                "event_types": [
                    {"name": "政策类", "count": random.randint(50,150), "positive": random.randint(20,60), "negative": random.randint(5,20)},
                    {"name": "突发类", "count": random.randint(30,100), "positive": random.randint(5,20), "negative": random.randint(15,50)},
                    {"name": "投诉类", "count": random.randint(40,120), "positive": random.randint(5,15), "negative": random.randint(20,70)},
                    {"name": "表扬类", "count": random.randint(20,80), "positive": random.randint(15,60), "negative": random.randint(1,5)},
                    {"name": "其他", "count": random.randint(20,60), "positive": random.randint(5,20), "negative": random.randint(5,20)},
                ],
                # 热点事件
                "hot_events": [
                    {"id": f"evt_{i}", "title": t, "source": random.choice(SOURCES), "heat": random.randint(5000,99999), "sentiment": random.choice(["positive","neutral","negative"]), "time": (now - timedelta(hours=random.randint(1,48))).strftime("%m-%d %H:%M")}
                    for i, t in enumerate([
                        "建外SOHO电梯故障困人事故应急处置",
                        "中海广场地下停车场违规收费投诉",
                        "国贸商城消防安全联合检查",
                        "建外街道城管执法争议事件",
                        "CBD核心区交通疏导方案实施",
                        "接诉即办平台居民诉求办结率通报",
                        "中海广场外立面瓷砖脱落安全排查",
                        "IFC写字楼空气质量检测结果",
                    ])
                ],
                # 关键词标签云
                "keyword_tags": [
                    {"word": "建外SOHO", "heat": 9850}, {"word": "中海广场", "heat": 8620},
                    {"word": "垃圾分类", "heat": 7800}, {"word": "占道经营", "heat": 6540},
                    {"word": "停车难", "heat": 6120}, {"word": "物业纠纷", "heat": 5890},
                    {"word": "接诉即办", "heat": 5430}, {"word": "安全生产", "heat": 4980},
                    {"word": "城市更新", "heat": 4650}, {"word": "营商环境", "heat": 4320},
                    {"word": "国贸商城", "heat": 4100}, {"word": "中国尊", "heat": 3870},
                    {"word": "违建治理", "heat": 3650}, {"word": "疫情防控", "heat": 3420},
                    {"word": "交通疏导", "heat": 3200}, {"word": "便民服务", "heat": 2980},
                    {"word": "社区治理", "heat": 2760}, {"word": "企业服务", "heat": 2540},
                    {"word": "养老服务", "heat": 2320}, {"word": "城市治理", "heat": 2100},
                ],
                # 热点话题排行
                "hot_topics": [
                    {"rank": i+1, "title": t, "heat": h, "trend": random.choice(["up","down","flat"]), "sentiment": random.choice(["positive","neutral","negative"])}
                    for i, (t, h) in enumerate([
                        ("建外SOHO物业服务质量", 9860), ("中海广场停车收费问题", 8750),
                        ("CBD商圈交通拥堵", 7640), ("接诉即办响应效率", 6530),
                        ("垃圾分类进楼宇", 5420), ("老旧小区改造进展", 4310),
                        ("企业营商政策利好", 3200), ("社区养老设施建设", 2100),
                    ])
                ],
                "hot_keywords": self._hot_kws,
                "latest_items": self._cache[:8]
            }
        }

    def get_stats(self, start_date: str, end_date: str) -> Dict[str, Any]:
        days = 7
        return {
            "code": 0, "msg": "success",
            "data": {
                "summary": {
                    "total": random.randint(500, 1500),
                    "positive": random.randint(200, 600),
                    "neutral": random.randint(200, 600),
                    "negative": random.randint(50, 250),
                },
                "daily_trend": [
                    {"date": (datetime.now() - timedelta(days=i)).strftime("%m-%d"),
                     "total": random.randint(60, 200),
                     "positive": random.randint(20, 80),
                     "neutral": random.randint(25, 85),
                     "negative": random.randint(5, 35)}
                    for i in range(days, -1, -1)
                ],
                "top_keywords": [
                    {"word": w, "count": random.randint(50, 500)}
                    for w in ["建外SOHO", "中海广场", "垃圾分类", "物业", "停车", "城市更新", "安全生产", "接诉即办"]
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
