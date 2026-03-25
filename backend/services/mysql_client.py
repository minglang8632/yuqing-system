"""
MySQL API Client - 从 MySQL 数据库读取舆情数据
"""
import pymysql, json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

DB_CONFIG = {
    "host": "180.76.147.145",
    "port": 3306,
    "user": "root",
    "password": "QE1r0w4RqJswdPxSo5bJiWwo",
    "database": "yuqing",
    "charset": "utf8mb4",
}


def _conn():
    conn = pymysql.connect(host="180.76.147.145", port=3306, user="root",
        password="QE1r0w4RqJswdPxSo5bJiWwo", database="yuqing",
        charset="utf8mb4")
    return conn


def _ensure_tables():
    """Create alert auxiliary tables if they don't exist."""
    conn = _conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alert_recipients (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(64) NOT NULL,
            phone VARCHAR(32) DEFAULT '',
            email VARCHAR(128) DEFAULT '',
            role VARCHAR(32) DEFAULT '接收人',
            is_active TINYINT DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alert_keywords (
            id INT AUTO_INCREMENT PRIMARY KEY,
            keyword VARCHAR(128) NOT NULL,
            remark VARCHAR(256) DEFAULT '',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """)
    # Seed default data if empty
    cur.execute("SELECT COUNT(*) FROM alert_recipients")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO alert_recipients (name, phone, role) VALUES ('张三', '138****0001', '接收人'), ('李四', '139****0002', '接收人')")
    cur.execute("SELECT COUNT(*) FROM alert_keywords")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO alert_keywords (keyword, remark) VALUES ('直播打榜', '粉丝应援'), ('粉丝应援', '非理性行为')")
    conn.commit()
    conn.close()


class MySQLYuqingClient:
    def search(self, keyword: str = "", sources: List[str] = None,
               sentiment: str = "", start_time: str = "", end_time: str = "",
               page: int = 1, page_size: int = 20) -> Dict[str, Any]:
        conn = _conn()
        cur = conn.cursor(pymysql.cursors.DictCursor)
        where = []
        params = []
        if keyword:
            where.append("(title LIKE %s OR content LIKE %s)")
            kw = f"%{keyword}%"
            params.extend([kw, kw])
        if sentiment:
            where.append("sentiment = %s")
            params.append(sentiment)
        if sources:
            if isinstance(sources, str):
                sources = [sources] if sources else []
            if sources:
                placeholders = ",".join(["%s"] * len(sources))
                where.append(f"source IN ({placeholders})")
                params.extend(sources)
        if start_time:
            where.append("publish_time >= %s")
            params.append(start_time)
        if end_time:
            where.append("publish_time <= %s")
            params.append(end_time + " 23:59:59")

        where_sql = " AND ".join(where) if where else "1=1"

        cur.execute(f"SELECT COUNT(*) as total FROM yuqing_items WHERE {where_sql}", params)
        total = cur.fetchone()["total"]

        offset = (page - 1) * page_size
        cur.execute(
            f"""SELECT id, platform_type, source, title, content, url,
                       publish_time, sentiment, author, original_author,
                       publish_region, mention_region, followers,
                       emotion_word, ip_location, file_name
                FROM yuqing_items WHERE {where_sql}
                ORDER BY publish_time DESC LIMIT %s OFFSET %s""",
            [*params, page_size, offset]
        )
        rows = cur.fetchall()
        conn.close()

        for r in rows:
            if r.get("publish_time"):
                r["publish_time"] = r["publish_time"].isoformat()
        return {"code": 0, "msg": "success",
                "data": {"total": total, "page": page, "page_size": page_size, "list": rows}}

    def get_detail(self, item_id: str) -> Dict[str, Any]:
        conn = _conn()
        cur = conn.cursor(pymysql.cursors.DictCursor)
        cur.execute(
            """SELECT id, platform_type, source, title, content, url,
                      publish_time, sentiment, author, original_author,
                      publish_region, mention_region, followers,
                      emotion_word, ip_location, file_name
               FROM yuqing_items WHERE id=%s""", (item_id,)
        )
        row = cur.fetchone()
        conn.close()
        if not row:
            return {"code": 404, "msg": "not found", "data": None}
        if row.get("publish_time"):
            row["publish_time"] = row["publish_time"].isoformat()
        return {"code": 0, "msg": "success", "data": row}

    def get_dashboard_summary(self) -> Dict[str, Any]:
        conn = _conn()
        cur = conn.cursor(pymysql.cursors.DictCursor)
        today = datetime.now().strftime("%Y-%m-%d")
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

        # 总数统计
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items")
        total_all = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE DATE(publish_time)=%s", (today,))
        total_today = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE publish_time >= %s", (week_ago,))
        total_week = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='负面' AND DATE(publish_time)=%s", (today,))
        negative_today = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='正面' AND DATE(publish_time)=%s", (today,))
        positive_today = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='负面'")
        negative_all = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='正面'")
        positive_all = cur.fetchone()["cnt"]
        cur.execute(f"SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='中性'")
        neutral_all = cur.fetchone()["cnt"]
        cur.execute("SELECT MAX(publish_time) as latest FROM yuqing_items")
        latest_time = cur.fetchone()["latest"]
        latest_time_str = latest_time.strftime("%m-%d %H:%M") if latest_time else "--"

        # 7日趋势
        weekly_trend = []
        for i in range(6, -1, -1):
            day = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            cur.execute(
                """SELECT sentiment, COUNT(*) as cnt FROM yuqing_items
                   WHERE DATE(publish_time)=%s GROUP BY sentiment""", (day,)
            )
            counts = {"正面": 0, "中性": 0, "负面": 0}
            for row in cur.fetchall():
                counts[row["sentiment"]] = row["cnt"]
            weekly_trend.append({
                "date": day[5:],
                "total": sum(counts.values()),
                "positive": counts["正面"],
                "neutral": counts["中性"],
                "negative": counts["负面"],
            })

        # 来源分布
        cur.execute("""SELECT source as name, COUNT(*) as value
                        FROM yuqing_items GROUP BY source ORDER BY value DESC LIMIT 5""")
        source_distribution = cur.fetchall()

        # 平台分布（带情感细分）
        cur.execute("""SELECT platform_type as name, sentiment, COUNT(*) as cnt
                        FROM yuqing_items GROUP BY platform_type, sentiment""")
        raw_plat = cur.fetchall()
        plat_names = list(set(r["name"] for r in raw_plat))
        platform_counts = []
        for pname in plat_names:
            rows = [r for r in raw_plat if r["name"] == pname]
            d = {"name": pname, "positive": 0, "neutral": 0, "negative": 0, "total": 0}
            for r in rows:
                d[r["sentiment"]] = r["cnt"]
                d["total"] += r["cnt"]
            platform_counts.append(d)
        platform_counts.sort(key=lambda x: -x["total"])

        # 情感分布汇总
        sentiment_summary = {"正面": positive_all, "中性": neutral_all, "负面": negative_all}

        # 情绪词分布
        cur.execute("""SELECT emotion_word as name, COUNT(*) as value
                        FROM yuqing_items
                        WHERE emotion_word IS NOT NULL AND emotion_word != '' AND emotion_word != '暂无'
                        GROUP BY emotion_word ORDER BY value DESC LIMIT 8""")
        emotion_distribution = cur.fetchall()

        # 发布地区分布
        cur.execute("""SELECT publish_region as name, COUNT(*) as value
                        FROM yuqing_items
                        WHERE publish_region IS NOT NULL AND publish_region != '' AND publish_region != '未知'
                        GROUP BY publish_region ORDER BY value DESC LIMIT 8""")
        publish_region = cur.fetchall()

        # 提及地区分布
        cur.execute("""SELECT mention_region as name, COUNT(*) as value
                        FROM yuqing_items
                        WHERE mention_region IS NOT NULL AND mention_region != '' AND mention_region != '暂无'
                        GROUP BY mention_region ORDER BY value DESC LIMIT 8""")
        mention_region = cur.fetchall()

        # TOP作者排行
        cur.execute("""SELECT author as name, COUNT(*) as value
                        FROM yuqing_items
                        WHERE author IS NOT NULL AND author != ''
                        GROUP BY author ORDER BY value DESC LIMIT 8""")
        top_authors = cur.fetchall()

        # 热点关键词 (情绪词)
        cur.execute("""SELECT emotion_word as word, COUNT(*) as heat
                        FROM yuqing_items
                        WHERE emotion_word IS NOT NULL AND emotion_word != '' AND emotion_word != '暂无'
                        GROUP BY emotion_word ORDER BY heat DESC LIMIT 12""")
        hot_keywords = [dict(r) for r in cur.fetchall()]
        keyword_tags = hot_keywords[:10]

        # 最新舆情
        cur.execute("""SELECT id, title, source, author, publish_time, sentiment, emotion_word,
                              platform_type, publish_region, 0 as heat
                        FROM yuqing_items ORDER BY publish_time DESC LIMIT 8""")
        latest_items = cur.fetchall()
        for item in latest_items:
            if item.get("publish_time"):
                item["publish_time"] = item["publish_time"].isoformat()

        conn.close()
        return {
            "code": 0, "msg": "success",
            "data": {
                "total_all": total_all,
                "total_today": total_today,
                "total_week": total_week,
                "negative_today": negative_today,
                "positive_today": positive_today,
                "negative_all": negative_all,
                "positive_all": positive_all,
                "neutral_all": neutral_all,
                "negative_ratio": round(negative_all / max(total_all, 1), 3),
                "latest_time": latest_time_str,
                "avg_heat": 0,
                "weekly_trend": weekly_trend,
                "trend": weekly_trend,
                "source_distribution": source_distribution,
                "platform_counts": platform_counts,
                "sentiment_summary": sentiment_summary,
                "emotion_distribution": emotion_distribution,
                "region_distribution": mention_region,
                "publish_region": publish_region,
                "event_types": [],
                "hot_events": [],
                "keyword_tags": keyword_tags,
                "hot_topics": [],
                "hot_keywords": hot_keywords,
                "top_authors": top_authors,
                "latest_items": latest_items,
            }
        }

    def get_stats(self, start_date: str, end_date: str) -> Dict[str, Any]:
        conn = _conn()
        cur = conn.cursor(pymysql.cursors.DictCursor)
        days = 7
        daily_trend = []
        for i in range(days, -1, -1):
            day = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            cur.execute(
                """SELECT sentiment, COUNT(*) as cnt FROM yuqing_items
                   WHERE DATE(publish_time)=%s GROUP BY sentiment""", (day,)
            )
            counts = {"正面": 0, "中性": 0, "负面": 0}
            for row in cur.fetchall():
                counts[row["sentiment"]] = row["cnt"]
            daily_trend.append({
                "date": day[5:],
                "total": sum(counts.values()),
                "positive": counts["正面"],
                "neutral": counts["中性"],
                "negative": counts["负面"],
            })

        cur.execute("SELECT COUNT(*) as total FROM yuqing_items")
        total = cur.fetchone()["total"]
        cur.execute("SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='正面'")
        positive = cur.fetchone()["cnt"]
        cur.execute("SELECT COUNT(*) as cnt FROM yuqing_items WHERE sentiment='负面'")
        negative = cur.fetchone()["cnt"]
        neutral = total - positive - negative

        # 来源分布
        cur.execute("""SELECT source as name, COUNT(*) as value
                        FROM yuqing_items GROUP BY source ORDER BY value DESC""")
        source_dist = cur.fetchall()

        # 平台分布
        cur.execute("""SELECT platform_type as name, COUNT(*) as value
                        FROM yuqing_items GROUP BY platform_type ORDER BY value DESC""")
        platform_dist = cur.fetchall()

        # IP属地分布
        cur.execute("""SELECT ip_location as name, COUNT(*) as value
                        FROM yuqing_items WHERE ip_location IS NOT NULL AND ip_location != ''
                        GROUP BY ip_location ORDER BY value DESC LIMIT 10""")
        region_dist = cur.fetchall()

        # 热点关键词
        cur.execute("""SELECT emotion_word FROM yuqing_items
                        WHERE emotion_word IS NOT NULL AND emotion_word != '' AND emotion_word != '暂无' LIMIT 500""")
        kw_count: Dict[str, int] = {}
        for row in cur.fetchall():
            kw = row["emotion_word"]
            if kw and kw != "暂无":
                kw_count[kw] = kw_count.get(kw, 0) + 1
        top_keywords = [{"word": k, "count": v} for k, v in sorted(kw_count.items(), key=lambda x: -x[1])[:10]]

        conn.close()
        return {
            "code": 0, "msg": "success",
            "data": {
                "summary": {"total": total, "positive": positive, "neutral": neutral, "negative": negative},
                "daily_trend": daily_trend,
                "top_keywords": top_keywords,
                "source_distribution": source_dist,
                "platform_distribution": platform_dist,
                "region_distribution": region_dist,
            }
        }


# ---- Alert CRUD ----
def get_alert_rules():
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM alert_rules ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    for r in rows:
        if r.get("created_at"):
            r["created_at"] = r["created_at"].isoformat()
    return rows

def add_alert_rule(name, keyword, threshold, sentiment, channel):
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute(
        "INSERT INTO alert_rules (name,keyword,threshold,sentiment,channel) VALUES (%s,%s,%s,%s,%s)",
        (name, keyword, threshold, sentiment, channel)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "name": name, "keyword": keyword, "threshold": threshold,
            "sentiment": sentiment, "channel": channel}

def delete_alert_rule(rule_id: int) -> bool:
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("DELETE FROM alert_rules WHERE id=%s", (rule_id,))
    conn.commit()
    affected = cur.rowcount
    conn.close()
    return affected > 0

def get_alert_records():
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM alert_records ORDER BY triggered_at DESC LIMIT 50")
    rows = cur.fetchall()
    conn.close()
    for r in rows:
        if r.get("triggered_at"):
            r["triggered_at"] = r["triggered_at"].isoformat()
        if r.get("created_at"):
            r["created_at"] = r["created_at"].isoformat()
    return rows

def add_alert_record(rule_id, item_id, item_title, keyword, heat, sentiment):
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute(
        "INSERT INTO alert_records (rule_id,item_id,item_title,keyword,heat,sentiment) VALUES (%s,%s,%s,%s,%s,%s)",
        (rule_id, item_id, item_title, keyword, heat, sentiment)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id}


# ---- Negative Items ----
def get_negative_items(page: int = 1, page_size: int = 20) -> Dict[str, Any]:
    """Get all negative sentiment items for the alert center table."""
    _ensure_tables()
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)

    cur.execute("SELECT COUNT(*) as total FROM yuqing_items WHERE sentiment='负面'")
    total = cur.fetchone()["total"]

    offset = (page - 1) * page_size
    cur.execute(
        """SELECT id, platform_type, source, title, author, publish_region,
                  ip_location, sentiment, publish_time, emotion_word
           FROM yuqing_items WHERE sentiment='负面'
           ORDER BY publish_time DESC LIMIT %s OFFSET %s""",
        (page_size, offset)
    )
    rows = cur.fetchall()
    conn.close()

    for r in rows:
        if r.get("publish_time"):
            r["publish_time"] = r["publish_time"].isoformat()

    return {
        "code": 0, "msg": "success",
        "data": {"total": total, "page": page, "page_size": page_size, "list": rows}
    }


# ---- Alert Recipients CRUD ----
def get_alert_recipients() -> List[Dict]:
    _ensure_tables()
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM alert_recipients ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    for r in rows:
        if r.get("created_at"):
            r["created_at"] = r["created_at"].isoformat()
    return rows


def add_alert_recipient(name: str, phone: str = "", email: str = "", role: str = "接收人") -> Dict:
    _ensure_tables()
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute(
        "INSERT INTO alert_recipients (name,phone,email,role) VALUES (%s,%s,%s,%s)",
        (name, phone, email, role)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "name": name, "phone": phone, "email": email, "role": role}


def delete_alert_recipient(recipient_id: int) -> bool:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM alert_recipients WHERE id=%s", (recipient_id,))
    conn.commit()
    affected = cur.rowcount
    conn.close()
    return affected > 0


# ---- Alert Keywords CRUD ----
def get_alert_keywords() -> List[Dict]:
    _ensure_tables()
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute("SELECT * FROM alert_keywords ORDER BY created_at DESC")
    rows = cur.fetchall()
    conn.close()
    for r in rows:
        if r.get("created_at"):
            r["created_at"] = r["created_at"].isoformat()
    return rows


def add_alert_keyword(keyword: str, remark: str = "") -> Dict:
    _ensure_tables()
    conn = _conn()
    cur = conn.cursor(pymysql.cursors.DictCursor)
    cur.execute(
        "INSERT INTO alert_keywords (keyword,remark) VALUES (%s,%s)",
        (keyword, remark)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return {"id": new_id, "keyword": keyword, "remark": remark}


def delete_alert_keyword(keyword_id: int) -> bool:
    conn = _conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM alert_keywords WHERE id=%s", (keyword_id,))
    conn.commit()
    affected = cur.rowcount
    conn.close()
    return affected > 0
