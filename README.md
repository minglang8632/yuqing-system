# 舆情管理系统 v2 - 快速版（第三方API）

## 快速启动

```bash
cd ~/.openclaw/workspace-code/yuqing-system-v2/backend
pip install -r requirements.txt
python main.py
```

访问 http://localhost:8765

## 目录结构

```
yuqing-system-v2/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # API配置（切换真实API）
│   ├── routers/
│   │   ├── yuqing.py        # 舆情列表/详情/大屏
│   │   ├── alert.py         # 预警规则/记录
│   │   └── stats.py         # 统计报表
│   ├── services/
│   │   ├── mock_client.py    # Mock模拟（可替换）
│   │   └── xinbang_client.py # 真实API（预留）
│   └── models/
│       └── schemas.py        # Pydantic模型
├── frontend/
│   ├── index.html            # 首页
│   ├── dashboard.html        # 监测大屏
│   ├── list.html             # 舆情列表
│   ├── detail.html           # 舆情详情
│   ├── stats.html            # 统计报表
│   └── alerts.html           # 预警配置
```

## 切换真实API

编辑 `backend/config.py`，修改 `provider`:

```python
CURRENT_CONFIG = APIConfig(
    provider="xinbang",  # mock | xinbang | qimai | chanmama
    api_key="your_key",
    api_secret="your_secret",
    base_url="https://api.xinbang.com",
)
```

然后在 `services/` 下实现对应的 `XinbangClient` 类，遵循 `MockYuqingClient` 的接口即可。
