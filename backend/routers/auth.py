from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel
import secrets, time

router = APIRouter(prefix="/api/auth", tags=["认证"])

USERS = {"admin": "123456"}
TOKEN_EXPIRY = 8 * 3600
_tokens = {}


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/login")
def login(req: LoginRequest, response: Response):
    pwd = USERS.get(req.username)
    if not pwd or pwd != req.password:
        return {"code": 401, "msg": "用户名或密码错误"}
    token = secrets.token_hex(16)
    _tokens[token] = {"user": req.username, "exp": time.time() + TOKEN_EXPIRY}
    response.set_cookie(
        key="auth_token",
        value=token,
        httponly=True,
        max_age=TOKEN_EXPIRY,
        samesite="lax",
    )
    return {"code": 0, "msg": "登录成功", "token": token, "username": req.username}


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie("auth_token")
    return {"code": 0, "msg": "已退出"}


def verify_token(token: str) -> bool:
    entry = _tokens.get(token)
    if not entry:
        return False
    if time.time() > entry["exp"]:
        del _tokens[token]
        return False
    return True
