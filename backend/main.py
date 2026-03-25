"""
舆情管理系统 v2 - FastAPI 后端
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import os

app = FastAPI(title="舆情管理系统 v2", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import yuqing, alert, stats, auth
app.include_router(yuqing.router)
app.include_router(alert.router)
app.include_router(stats.router)
app.include_router(auth.router)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend")

PAGES = ["index.html", "dashboard.html", "list.html", "detail.html", "stats.html", "alerts.html", "alert-center.html", "login.html"]
STATIC_EXTENSIONS = [".css", ".js", ".png", ".jpg", ".svg", ".ico"]
PROTECTED_PAGES = {"dashboard.html", "list.html", "detail.html", "stats.html", "alerts.html", "alert-center.html"}


class AuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path.lstrip("/")

        # Public paths
        if (path in ("", "login.html", "index.html") or
            path.startswith("api/auth/login") or
            path.startswith("api/health") or
            any(path.endswith(ext) for ext in STATIC_EXTENSIONS)):
            return await call_next(request)

        # API calls need auth token
        if path.startswith("api/"):
            token = request.cookies.get("auth_token") or ""
            if not auth.verify_token(token):
                return JSONResponse({"code": 401, "msg": "请先登录"}, status_code=401)

        # Protected page access
        if path in PROTECTED_PAGES:
            token = request.cookies.get("auth_token") or ""
            if not auth.verify_token(token):
                if request.headers.get("Accept", "").startswith("application/json"):
                    return JSONResponse({"code": 401, "msg": "请先登录"}, status_code=401)
                return RedirectResponse(url="/login.html")

        return await call_next(request)


app.add_middleware(AuthMiddleware)

@app.get("/")
def root():
    return RedirectResponse(url="/index.html")

@app.get("/index.html")
def index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

@app.get("/api/health")
def health():
    from config import CURRENT_CONFIG
    return {"status": "ok", "version": "2.0.0", "provider": CURRENT_CONFIG.provider}

# Catch-all MUST be last
@app.get("/{path:path}")
def serve_static(request: Request):
    path = request.url.path.lstrip("/")
    file_path = os.path.join(FRONTEND_DIR, path)
    if path in PAGES and os.path.exists(file_path):
        return FileResponse(file_path)
    if any(path.endswith(ext) for ext in STATIC_EXTENSIONS) and os.path.exists(file_path):
        return FileResponse(file_path)
    return RedirectResponse(url="/login.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8765, reload=False)
