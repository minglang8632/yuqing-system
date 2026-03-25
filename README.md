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

编辑 `backend/config.py`，修改 `CURRENT_CONFIG`:

```python
CURRENT_CONFIG = APIConfig(
    provider="tikhub",  # mock | tikhub | xinbang | qimai | chanmama
    api_key="your_key",
    api_secret="",  # tikhub 只填 api_key
)
```

### TikHub（推荐）

支持**抖音**热榜和推荐流（关键词搜索）。微博/小红书/微信公众号需充值后使用。

1. 注册获取 API Key: https://api.tikhub.io
2. 当前账号有约 0.046 元免费额度，每次 API 调用消耗约 0.003 元
3. 修改 `config.py` 设置 `provider="tikhub"` 并填入 `api_key`
4. 重启服务即可看到真实数据

### 其他平台

在 `services/` 下实现对应的 `<Name>Client` 类，遵循 `MockYuqingClient` 的接口即可。
