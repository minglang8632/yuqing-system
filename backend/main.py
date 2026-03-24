"""
舆情管理系统 v2 - FastAPI 后端
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
import os

app = FastAPI(title="舆情管理系统 v2", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers import yuqing, alert, stats
app.include_router(yuqing.router)
app.include_router(alert.router)
app.include_router(stats.router)

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

PAGES = ["index.html", "dashboard.html", "list.html", "detail.html", "stats.html", "alerts.html"]

@app.get("/")
def root():
    return RedirectResponse(url="/index.html")

@app.get("/index.html")
@app.get("/dashboard.html")
@app.get("/list.html")
@app.get("/detail.html")
@app.get("/stats.html")
@app.get("/alerts.html")
def serve_page(request: Request):
    path = request.url.path.lstrip("/")
    file_path = os.path.join(FRONTEND_DIR, path)
    if os.path.exists(file_path):
        return FileResponse(file_path)
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))

@app.get("/api/health")
def health():
    return {"status": "ok", "version": "2.0.0", "provider": "mock"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8765, reload=False)
