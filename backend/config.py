"""
配置管理 - 轻松切换不同第三方API
目前默认使用 Mock 模式
"""
from typing import Literal
from pydantic import BaseModel

class APIConfig(BaseModel):
    provider: Literal["mock", "tikhub", "mysql"] = "mock"
    api_key: str = ""
    api_secret: str = ""
    base_url: str = ""
    timeout: int = 30

# 当前激活配置（MySQL 数据库模式）
CURRENT_CONFIG = APIConfig(
    provider="mysql",  # mock | tikhub | mysql
    api_key="",
    api_secret="",
)

def get_client():
    """根据配置返回对应的API客户端实例"""
    if CURRENT_CONFIG.provider == "mock":
        from services.mock_client import MockYuqingClient
        return MockYuqingClient(api_key=CURRENT_CONFIG.api_key, secret=CURRENT_CONFIG.api_secret)

    elif CURRENT_CONFIG.provider == "tikhub":
        from services.tikhub_client import TikhubYuqingClient
        return TikhubYuqingClient(api_key=CURRENT_CONFIG.api_key, secret=CURRENT_CONFIG.api_secret)

    elif CURRENT_CONFIG.provider == "mysql":
        from services.mysql_client import MySQLYuqingClient
        return MySQLYuqingClient()

    raise ValueError(f"Unknown provider: {CURRENT_CONFIG.provider}")
