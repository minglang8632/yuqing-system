"""
配置管理 - 轻松切换不同第三方API
目前默认使用 Mock 模式
"""
from typing import Literal
from pydantic import BaseModel

class APIConfig(BaseModel):
    provider: Literal["mock", "xinbang", "qimai", "chanmama"] = "mock"
    api_key: str = ""
    api_secret: str = ""
    base_url: str = ""
    timeout: int = 30

# 当前激活配置
CURRENT_CONFIG = APIConfig(
    provider="mock",
    api_key="mock_key_12345",
    api_secret="mock_secret",
)

def get_client():
    """根据配置返回对应的API客户端实例"""
    if CURRENT_CONFIG.provider == "mock":
        from services.mock_client import MockYuqingClient
        return MockYuqingClient(api_key=CURRENT_CONFIG.api_key, secret=CURRENT_CONFIG.api_secret)
    
    # 其他真实API接入点（预留接口）
    # elif CURRENT_CONFIG.provider == "xinbang":
    #     from services.xinbang_client import XinbangClient
    #     return XinbangClient(...)
    
    raise ValueError(f"Unknown provider: {CURRENT_CONFIG.provider}")
