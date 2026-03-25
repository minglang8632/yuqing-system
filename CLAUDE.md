# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 舆情管理系统 v2

A public opinion monitoring system with a FastAPI backend and vanilla HTML/JS frontend.

## Running the App

```bash
# Install dependencies
pip install -r requirements.txt

# Start backend (serves both API + frontend static files)
python backend/main.py
```

The app runs at **http://localhost:8765**. The backend serves all `/api/*` endpoints and also static HTML pages from `frontend/`.

## Key Commands

- `python backend/main.py` — start server (uvicorn on port 8765, no hot reload)
- No test suite exists
- No frontend build step — HTML files are served directly

## Architecture

### Backend Structure

- `backend/main.py` — FastAPI app entry point; serves frontend HTML files; wires routers
- `backend/config.py` — API provider factory; change `CURRENT_CONFIG.provider` to switch between mock/real APIs
- `backend/models/schemas.py` — Pydantic models (`YuqingItem`, `AlertRule`, `AlertRecord`)
- `backend/routers/` — Three API routers:
  - `yuqing.py` → `/api/yuqing/list`, `/api/yuqing/detail/{id}`, `/api/yuqing/dashboard`
  - `alert.py` → `/api/alerts/rules`, `/api/alerts/records` (CRUD)
  - `stats.py` → `/api/stats/report`
- `backend/services/mock_client.py` — implements the API client interface; also holds in-memory `_alert_rules` / `_alert_records` globals

### Client Interface (pluggable)

All API clients must implement this interface:
- `search(keyword, sources, sentiment, start_time, end_time, page, page_size)` → paginated list
- `get_detail(item_id)` → item with spread analysis (item IDs prefixed with `douyin:` / `weibo:` / `xiaohongshu:`)
- `get_dashboard_summary()` → aggregate stats, trends, hot keywords
- `get_stats(start_date, end_date)` → daily trend and keyword counts

Add a real provider by implementing this interface in `services/<provider>_client.py` and wiring it in `config.py:get_client()`.

**TikHub Provider**: Set `provider="tikhub"` in `config.py`. Requires API Key from https://api.tikhub.io. Supports Douyin keyword search + hot trends. Weibo/Xiaohongshu/WeChat require paid balance. Each API call costs ~0.003元 from free credit (current balance: 0.046元).

### Frontend

Vanilla HTML/JS — no build system. Each page (`index.html`, `dashboard.html`, `list.html`, `detail.html`, `stats.html`, `alerts.html`) fetches from the FastAPI `/api/*` endpoints directly.

### State Persistence

Alert rules and records are stored **in-memory only** in `services/mock_client.py` globals (`_alert_rules`, `_alert_records`). They reset on server restart.
