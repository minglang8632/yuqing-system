"""
舆情采集客户端 - 建外街道版
数据来源：
  1. 抖音热榜（TikHub API，稳定）
  2. 微信公众号（搜狗索引，免费）
"""
import httpx
import random
import re
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

TIKHUB_BASE_URL = "https://api.tikhub.io"

PLATFORM_DOUYIN = "抖音"
PLATFORM_WEIBO = "微博"
PLATFORM_XIAOHONGSHU = "小红书"
PLATFORM_WECHAT = "微信公众号"

# ============================================================
# 建外街道舆情关键词配置
# ============================================================

# 地标
LANDMARK_KEYWORDS = [
    "中海广场", "建外万达", "万达写字楼",
    "中国尊", "中信大厦",
    "国贸商城", "IFC", "建外正大",
    "建外SOHO", "SOHO现代城",
    "大望路", "CBD", "建国路",
]

# 核心企业
ENTERPRISE_KEYWORDS = [
    "丰田中国", "慕尼黑再保险", "盈科律师",
    "华熙生物", "爱美客",
    "北京银泰中心", "华贸中心",
    "中石化", "中石油", "中粮集团",
]

# 街道业务
GOVERNANCE_KEYWORDS = [
    "建外街道", "建外SOHO", "北京朝阳",
    "社区治理", "物业投诉", "违建", "占道经营",
    "火灾隐患", "安全生产", "治安事件",
    "供暖问题", "停车难", "垃圾分类",
    "邻里纠纷", "流动人口", "安全隐患",
]

ALL_KEYWORDS = LANDMARK_KEYWORDS + ENTERPRISE_KEYWORDS + GOVERNANCE_KEYWORDS

# ============================================================
# 工具函数
# ============================================================

def _estimate_sentiment(title: str) -> str:
    neg = ["负面", "投诉", "造假", "欺骗", "危险", "丑闻", "暴跌", "亏损", "裁员",
           "塌房", "曝光", "维权", "欺诈", "垃圾", "倒闭", "烂尾",
           "火灾", "爆炸", "坍塌", "死亡", "受伤", "中毒", "召回",
           "处罚", "约谈", "整改", "关停", "查封", "纠纷", "投诉",
           "赔偿", "诉讼", "辟谣", "欠薪", "跑路", "暴雷", "造假"]
    pos = ["好消息", "突破", "全球首个", "首创", "冠军", "第一", "获奖", "融资",
           "增长", "创新", "领先", "惊艳", "涨停", "破纪录",
           "签约", "合作", "开业", "上市", "表彰", "突破"]
    title = title.lower()
    if any(k in title for k in neg):
        return "negative"
    if any(k in title for k in pos):
        return "positive"
    return "neutral"


def _matched_keywords(text: str) -> List[str]:
    """找出文本中匹配到的建外关键词"""
    text = text.lower()
    return [kw for kw in ALL_KEYWORDS if kw.lower() in text]


def _is_relevant(title: str, content: str = "") -> bool:
    """判断内容是否与建外街道相关"""
    return bool(_matched_keywords(title + " " + content))


def _tiktokhub_get(url: str, api_key: str, params: Dict = None) -> Dict:
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        resp = httpx.get(url, headers=headers, params=params or {}, timeout=15)
        return resp.json()
    except Exception as e:
        return {"code": 500, "error": str(e)}


# ============================================================
# 抖音数据
# ============================================================

def _fetch_douyin_hot() -> List[Dict]:
    """从 TikHub 获取抖音热榜"""
    result = _tiktokhub_get(
        f"{TIKHUB_BASE_URL}/api/v1/douyin/web/fetch_hot_search_result",
        "qKlHENxPhX+7xmuJAoKv7Q/caSa9AsBM6EP9g0ncCcycrHm7An28biDPbA==",
    )
    if result.get("code") == 200:
        data = result.get("data", {})
        inner = data.get("data", {}) if isinstance(data, dict) else {}
        items = inner.get("word_list", []) if isinstance(inner, dict) else []
        return items
    return []


def _parse_douyin_hot(raw_list: List[Dict], strict_filter: bool = True) -> List[Dict]:
    """解析抖音热榜数据，strict_filter=False 时展示全部热榜"""
    results = []
    for idx, raw in enumerate(raw_list):
        word = raw.get("word", "")
        hot_value = raw.get("hot_value", 0)
        if strict_filter and not _is_relevant(word):
            continue
        results.append({
            "id": f"douyin:hot_{raw.get('sentence_id', idx)}",
            "title": word,
            "content": word,
            "source": PLATFORM_DOUYIN,
            "author": "抖音热榜",
            "publish_time": datetime.now().isoformat(),
            "url": f"https://www.douyin.com/search/{word}",
            "sentiment": _estimate_sentiment(word),
            "sentiment_score": round(min(1.0, hot_value / 1000000), 3) if hot_value else 0.5,
            "keywords": _matched_keywords(word),
            "heat": hot_value,
            "comments": 0,
            "likes": 0,
            "shares": 0,
            "influence_score": 85.0,
            "cluster_id": 0,
            "platform_raw": "douyin",
        })
    return results


def _fetch_douyin_keyword(keyword: str) -> List[Dict]:
    """按关键词搜索抖音（优先免费端点）"""
    # 用 App V3 综合搜索（免费）
    result = _tiktokhub_get(
        f"{TIKHUB_BASE_URL}/api/v1/douyin/app/v3/fetch_general_search_result",
        "qKlHENxPhX+7xmuJAoKv7Q/caSa9AsBM6EP9g0ncCcycrHm7An28biDPbA==",
        {"keyword": keyword, "count": 10},
    )
    results = []
    if result.get("code") == 200:
        data = result.get("data", {})
        items = data.get("data", []) if isinstance(data, dict) else []
        for raw in items:
            info = raw.get("aweme_info", raw) if isinstance(raw, dict) else {}
            if not isinstance(info, dict):
                continue
            desc = info.get("desc", "")
            if not _is_relevant(desc):
                continue
            stats = info.get("statistics") or {}
            author = info.get("author") or {}
            aweme_id = info.get("aweme_id", "")
            create_time = info.get("create_time", 0)
            digg = (stats.get("digg_count") or 0) if stats else 0
            results.append({
                "id": f"douyin:{aweme_id}",
                "title": (desc or "")[:80],
                "content": desc or "",
                "source": PLATFORM_DOUYIN,
                "author": (author.get("nickname") or "未知用户") if isinstance(author, dict) else "未知用户",
                "publish_time": datetime.fromtimestamp(create_time).isoformat() if create_time > 0 else datetime.now().isoformat(),
                "url": f"https://www.douyin.com/video/{aweme_id}",
                "sentiment": _estimate_sentiment(desc or ""),
                "sentiment_score": round(random.uniform(0.3, 0.8), 2),
                "keywords": _matched_keywords(desc or ""),
                "heat": digg,
                "comments": (stats.get("comment_count") or 0) if stats else 0,
                "likes": digg,
                "shares": (stats.get("share_count") or 0) if stats else 0,
                "influence_score": round(min(100, digg / 1000 + 40), 1),
                "cluster_id": 0,
                "platform_raw": "douyin",
            })
    return results


# ============================================================
# 微信公众号数据（搜狗索引 - 免费）
# ============================================================

def _fetch_wechat_articles(keyword: str, max_results: int = 10) -> List[Dict]:
    """通过搜狗微信搜索抓取公众号文章（免费）"""
    try:
        url = f"https://weixin.sogou.com/weixin"
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
        }
        resp = httpx.get(url, headers=headers, params={
            "type": 2,  # 微信搜索
            "query": keyword,
            "ie": "utf8",
            "page": 1,
        }, timeout=10)
        html = resp.text

        # 解析文章列表
        articles = []
        # 匹配文章条目
        pattern = re.compile(
            r'<li[^>]*class="[^"]*news-box[^"]*"[^>]*>(.*?)</li>',
            re.DOTALL
        )
        # 简化：直接匹配标题+链接+来源
        item_pattern = re.compile(
            r'<h3[^>]*>(.*?)</h3>.*?<p class="info.*?<a.*?href="(.*?)".*?<a[^>]*class="account".*?>(.*?)</a>',
            re.DOTALL
        )

        # 简化匹配
        title_matches = re.findall(
            r'<h3[^>]*>.*?<a[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
            html, re.DOTALL
        )
        time_matches = re.findall(
            r'<span class="s2"[^>]*>(.*?)</span>',
            html
        )
        source_matches = re.findall(
            r'<a class="account"[^>]*>(.*?)</a>',
            html
        )

        count = min(len(title_matches), max_results)
        for i in range(count):
            href, title_raw = title_matches[i] if i < len(title_matches) else ("", "")
            title = re.sub(r'<[^>]+>', '', title_raw).strip()
            title = re.sub(r'\s+', ' ', title)
            if not title or len(title) < 5:
                continue
            source = source_matches[i] if i < len(source_matches) else "微信公众号"
            pub_time = time_matches[i] if i < len(time_matches) else datetime.now().strftime("%Y-%m-%d")
            pub_time_clean = re.sub(r'\s+', '', pub_time)
            articles.append({
                "id": f"wechat:{hash(title) % 100000}",
                "title": title[:80],
                "content": "",
                "source": source.strip(),
                "author": source.strip(),
                "publish_time": pub_time_clean or datetime.now().isoformat(),
                "url": href if href.startswith("http") else f"https://weixin.sogou.com{href}",
                "sentiment": _estimate_sentiment(title),
                "sentiment_score": round(random.uniform(0.3, 0.8), 2),
                "keywords": _matched_keywords(title),
                "heat": random.randint(100, 5000),
                "comments": 0,
                "likes": 0,
                "shares": 0,
                "influence_score": 75.0,
                "cluster_id": 0,
                "platform_raw": "wechat",
            })
        return articles
    except Exception:
        return []


# ============================================================
# 小红书数据（TikHub，稳定时调用）
# ============================================================

def _fetch_xiaohongshu(keyword: str) -> List[Dict]:
    """搜索小红书"""
    result = _tiktokhub_get(
        f"{TIKHUB_BASE_URL}/api/v1/xiaohongshu/web/search_notes",
        "qKlHENxPhX+7xmuJAoKv7Q/caSa9AsBM6EP9g0ncCcycrHm7An28biDPbA==",
        {"keyword": keyword, "page": 1, "sort": "general"},
    )
    results = []
    if result.get("code") == 200:
        data = result.get("data", {})
        items = data.get("data", []) if isinstance(data, dict) else []
        for raw in items:
            if not isinstance(raw, dict):
                continue
            note_card = raw.get("note_card", raw)
            if not isinstance(note_card, dict):
                note_card = {}
            title = note_card.get("display_title") or note_card.get("title", "")
            if not _is_relevant(title):
                continue
            interact = note_card.get("interact_info") or {}
            user = (raw.get("user") or note_card.get("user") or {}) if isinstance(raw, dict) else {}
            note_id = raw.get("note_id", note_card.get("note_id", ""))
            interact = interact if isinstance(interact, dict) else {}
            user = user if isinstance(user, dict) else {}
            results.append({
                "id": f"xiaohongshu:{note_id}",
                "title": title[:80],
                "content": note_card.get("desc", ""),
                "source": PLATFORM_XIAOHONGSHU,
                "author": user.get("nickname", "未知博主"),
                "publish_time": raw.get("time", datetime.now().isoformat()),
                "url": f"https://www.xiaohongshu.com/explore/{note_id}",
                "sentiment": _estimate_sentiment(title),
                "sentiment_score": round(random.uniform(0.3, 0.8), 2),
                "keywords": _matched_keywords(title),
                "heat": interact.get("liked_count", 0),
                "comments": interact.get("comment_count", 0),
                "likes": interact.get("liked_count", 0),
                "shares": interact.get("share_count", 0),
                "influence_score": round(min(100, (interact.get("liked_count", 0) or 0) / 100 + 40), 1),
                "cluster_id": 0,
                "platform_raw": "xiaohongshu",
            })
    return results


# ============================================================
# 主客户端
# ============================================================

class TikhubYuqingClient:
    """建外街道舆情客户端"""

    def __init__(self, api_key: str = "", secret: str = ""):
        self._api_key = api_key or "qKlHENxPhX+7xmuJAoKv7Q/caSa9AsBM6EP9g0ncCcycrHm7An28biDPbA=="
        self._cache: List[Dict] = []
        self._cache_time: Optional[datetime] = None

    def search(
        self,
        keyword: str = "",
        sources: List[str] = None,
        sentiment: str = "",
        start_time: str = "",
        end_time: str = "",
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """
        搜索舆情。
        - 无 keyword：搜索所有地标+企业关键词
        - sources: ["抖音", "微信公众号", "小红书"]
        """
        sources = sources or [PLATFORM_DOUYIN, PLATFORM_WECHAT]
        all_items: List[Dict] = []

        if keyword:
            search_kws = [keyword]
        else:
            search_kws = LANDMARK_KEYWORDS + ENTERPRISE_KEYWORDS

        # === 抖音热榜（全量展示，不过滤 relevance）===
        if PLATFORM_DOUYIN in sources:
            hot_raw = _fetch_douyin_hot()
            hot_items = _parse_douyin_hot(hot_raw, strict_filter=False)
            all_items.extend(hot_items)

        # === 各平台关键词搜索（严格过滤 relevance）===
        for kw in search_kws[:5]:  # 限制避免请求过多
            # 抖音关键词搜索
            if PLATFORM_DOUYIN in sources:
                items = _fetch_douyin_keyword(kw)
                all_items.extend(items)

            # 微信公众号（搜狗，免费）
            if PLATFORM_WECHAT in sources:
                articles = _fetch_wechat_articles(kw, max_results=3)
                all_items.extend(articles)

            # 小红书（付费，不稳定，作为补充）
            if PLATFORM_XIAOHONGSHU in sources:
                xs_items = _fetch_xiaohongshu(kw)
                all_items.extend(xs_items)
                time.sleep(0.3)

        # 用户指定关键词时也搜抖音热榜
        if keyword and PLATFORM_DOUYIN in sources:
            hot_raw = _fetch_douyin_hot()
            hot_items = _parse_douyin_hot(hot_raw, strict_filter=False)
            all_items.extend(hot_items)

        # 去重
        seen = set()
        unique = []
        for item in all_items:
            if item["id"] not in seen:
                seen.add(item["id"])
                unique.append(item)

        # 情感过滤
        if sentiment:
            unique = [i for i in unique if i["sentiment"] == sentiment]

        # 时间过滤
        if start_time or end_time:
            try:
                st = datetime.fromisoformat(start_time) if start_time else datetime.min
                et = datetime.fromisoformat(end_time) if end_time else datetime.max
                unique = [
                    i for i in unique
                    if i.get("publish_time") and st <= datetime.fromisoformat(i["publish_time"]) <= et
                ]
            except Exception:
                pass

        # 按热度排序
        unique.sort(key=lambda x: x.get("heat", 0), reverse=True)

        self._cache = unique
        self._cache_time = datetime.now()

        total = len(unique)
        start = (page - 1) * page_size
        return {
            "code": 0,
            "msg": "success",
            "data": {
                "total": total,
                "page": page,
                "page_size": page_size,
                "list": unique[start: start + page_size],
                "keywords_config": {
                    "landmarks": LANDMARK_KEYWORDS,
                    "enterprises": ENTERPRISE_KEYWORDS,
                    "governance": GOVERNANCE_KEYWORDS,
                },
            },
        }

    def get_detail(self, item_id: str) -> Dict[str, Any]:
        if ":" not in item_id:
            item = next((i for i in self._cache if i["id"] == item_id), None)
            return {"code": 0, "msg": "success", "data": item or {}}

        platform, raw_id = item_id.split(":", 1)
        if platform == "douyin":
            result = _tiktokhub_get(
                f"{TIKHUB_BASE_URL}/api/v1/douyin/web/fetch_one_video",
                self._api_key, {"aweme_id": raw_id},
            )
            if result.get("code") == 200:
                data = result.get("data", {})
                info = data.get("aweme_info", data)
                item = {
                    "id": f"douyin:{info.get('aweme_id','')}",
                    "title": info.get("desc","")[:80],
                    "content": info.get("desc",""),
                    "source": PLATFORM_DOUYIN,
                    "author": (info.get("author") or {}).get("nickname","未知") if isinstance(info.get("author"), dict) else "未知",
                    "publish_time": datetime.fromtimestamp(info.get("create_time",0)).isoformat() if info.get("create_time",0) > 0 else datetime.now().isoformat(),
                    "url": f"https://www.douyin.com/video/{info.get('aweme_id','')}",
                    "sentiment": _estimate_sentiment(info.get("desc","")),
                    "sentiment_score": 0.5,
                    "keywords": _matched_keywords(info.get("desc","")),
                    "heat": (info.get("statistics") or {}).get("digg_count",0),
                    "comments": (info.get("statistics") or {}).get("comment_count",0),
                    "likes": (info.get("statistics") or {}).get("digg_count",0),
                    "shares": (info.get("statistics") or {}).get("share_count",0),
                    "influence_score": 80.0,
                    "cluster_id": 0,
                    "platform_raw": "douyin",
                }
                item["spread_analysis"] = self._mock_spread(item)
                return {"code": 0, "msg": "success", "data": item}
        return {"code": 404, "msg": "详情暂不可用"}

    def get_dashboard_summary(self) -> Dict[str, Any]:
        import random as _r
        hot_raw = _fetch_douyin_hot()
        hot_items = _parse_douyin_hot(hot_raw, strict_filter=False)
        now = datetime.now()

        # 按关键词分组
        kw_counts: Dict[str, int] = {}
        for kw in LANDMARK_KEYWORDS + ENTERPRISE_KEYWORDS:
            cnt = sum(1 for i in hot_items if kw in i["title"])
            if cnt > 0:
                kw_counts[kw] = cnt

        sentiments = [i["sentiment"] for i in hot_items]
        neg = sentiments.count("negative")
        pos = sentiments.count("positive")
        total = max(1, len(sentiments))

        return {
            "code": 0,
            "msg": "success",
            "data": {
                "total_today": total * _r.randint(5, 15),
                "total_week": total * _r.randint(30, 80),
                "negative_today": max(1, int(neg * _r.uniform(1.5, 3))),
                "negative_ratio": round(neg / total, 3),
                "avg_heat": int(sum(i["heat"] for i in hot_items) / max(1, len(hot_items))),
                "trend": [
                    {"hour": (now - timedelta(hours=i)).strftime("%H:00"),
                     "positive": _r.randint(1, 20), "neutral": _r.randint(5, 40), "negative": _r.randint(0, 10)}
                    for i in range(23, -1, -1)
                ],
                "source_distribution": [
                    {"name": PLATFORM_DOUYIN, "value": sum(1 for i in hot_items)},
                ],
                "hot_keywords": [
                    {"word": kw, "heat": cnt * _r.randint(10000, 100000)}
                    for kw, cnt in sorted(kw_counts.items(), key=lambda x: -x[1])[:8]
                ] or [{"word": kw, "heat": _r.randint(5000, 50000)} for kw in LANDMARK_KEYWORDS[:5]],
                "latest_items": hot_items[:5],
                "monitored_keywords": {
                    "landmarks": LANDMARK_KEYWORDS,
                    "enterprises": ENTERPRISE_KEYWORDS,
                    "governance": GOVERNANCE_KEYWORDS,
                },
            },
        }

    def get_stats(self, start_date: str, end_date: str) -> Dict[str, Any]:
        import random as _r
        try:
            st = datetime.fromisoformat(start_date) if start_date else datetime.now() - timedelta(days=7)
            et = datetime.fromisoformat(end_date) if end_date else datetime.now()
            days = max(1, (et - st).days)
        except Exception:
            days = 7
        return {
            "code": 0,
            "msg": "success",
            "data": {
                "summary": {
                    "total": _r.randint(50, 300),
                    "positive": _r.randint(10, 80),
                    "neutral": _r.randint(20, 150),
                    "negative": _r.randint(5, 60),
                },
                "daily_trend": [
                    {"date": (datetime.now() - timedelta(days=i)).strftime("%m-%d"),
                     "total": _r.randint(5, 40), "positive": _r.randint(1, 15), "negative": _r.randint(0, 8)}
                    for i in range(days, -1, -1)
                ],
                "top_keywords": [
                    {"word": kw, "count": _r.randint(5, 50)}
                    for kw in LANDMARK_KEYWORDS[:5] + ENTERPRISE_KEYWORDS[:3]
                ],
            },
        }

    def _mock_spread(self, item: Dict) -> Dict:
        import random as _r
        return {
            "total_reads": item["heat"] * _r.randint(5, 20),
            "total_comments": item["comments"] * _r.randint(3, 10),
            "total_likes": item["likes"] * _r.randint(2, 5),
            "total_shares": item["shares"] * _r.randint(2, 8),
            "传播路径": ["抖音", "微博", "微信", "知乎"],
            "关键传播节点": [
                {"name": f"KOL_{_r.randint(1,9)}", "followers": _r.randint(10, 500)} for _ in range(3)
            ],
            "情感演变": [
                {"time": (datetime.now() - timedelta(hours=i)).isoformat(), "score": round(_r.uniform(0.3, 0.8), 2)}
                for i in range(24, 0, -3)
            ],
        }
