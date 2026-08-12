# -*- coding: utf-8 -*-
"""FastAPI entry point for the phonics English teacher."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session
import os
import uvicorn

from .routes.admin import router as admin_router
from .routes.auth import router as auth_router
from .routes.phonics import router as phonics_router
from .routes.users import router as users_router
from .models.auth import AuthSession
from .models.database import Base, SessionLocal, engine, get_db
from .models.phonics import PhonicsRule
from .services.phonics_service import PhonicsService
from .services.user_service import as_utc, utc_now


SERVE_FRONTEND = os.environ.get("SERVE_FRONTEND", "false").lower() in {
    "1",
    "true",
    "yes",
    "on",
}
FRONTEND_DIST_DIR = Path(
    os.environ.get("FRONTEND_DIST_DIR", "/app/frontend_dist")
).resolve()
NO_CACHE_PATHS = {
    "/",
    "/index.html",
    "/manifest.webmanifest",
    "/service-worker.js",
    "/version.json",
}
IMMUTABLE_PREFIXES = ("/assets/", "/audio/")


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Create additive tables and refresh the reviewed course once per process."""

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        PhonicsService(db).ensure_seed_data(force=True)
    finally:
        db.close()
    yield

# 创建FastAPI应用实例
app = FastAPI(
    title="Phonics English Teacher API",  # API文档标题
    description="自然拼读英语学习系统后端API，帮助学习者按规则读出并拼写英文单词",  # API描述
    version="1.0.0",  # 版本号
    lifespan=lifespan,
)

# 配置CORS中间件，允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175"
    ],  # 允许的前端地址
    allow_credentials=True,  # 允许携带认证信息
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)
app.add_middleware(GZipMiddleware, minimum_size=1000)


@app.middleware("http")
async def add_runtime_headers(request, call_next):
    """Keep the single-container static responses as safe and cacheable as Nginx."""

    response = await call_next(request)
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer-when-downgrade"
    response.headers["Permissions-Policy"] = "microphone=(self)"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self' http: https: data: blob: 'unsafe-inline'"
    )
    path = request.url.path
    if path in NO_CACHE_PATHS:
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    elif path.startswith(IMMUTABLE_PREFIXES):
        response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    return response

# 挂载静态文件服务，用于提供媒体文件（音频、视频、图片）
media_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "media")
if os.path.exists(media_path):
    app.mount("/media", StaticFiles(directory=media_path), name="media")

# 注册API路由
app.include_router(users_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(phonics_router, prefix="/api")


# 根路径接口，用于测试API是否正常运行
@app.get("/")
@app.head("/", include_in_schema=False)
async def root():
    """
    根路径接口
    返回API基本信息
    """
    if SERVE_FRONTEND:
        return frontend_file_response("index.html")
    return {
        "message": "Phonics English Teacher API is running",
        "version": "1.0.0",
        "status": "active"
    }

# 健康检查接口
@app.get("/health")
async def health_check():
    """
    健康检查接口
    用于监控服务状态
    """
    return {"status": "healthy", "message": "Phonics English Teacher service is healthy"}


@app.get("/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """Verify the database, auth clock handling, and reviewed curriculum."""

    try:
        db.execute(text("SELECT 1"))
        expires_at = (
            db.query(AuthSession.expires_at)
            .filter(AuthSession.expires_at.is_not(None))
            .order_by(AuthSession.expires_at.desc())
            .limit(1)
            .scalar()
        )
        if expires_at is not None:
            _ = as_utc(expires_at) <= utc_now()
        if db.query(PhonicsRule.id).first() is None:
            raise RuntimeError("curriculum unavailable")
        if SERVE_FRONTEND and not (FRONTEND_DIST_DIR / "index.html").is_file():
            raise RuntimeError("frontend unavailable")
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="service_not_ready",
        ) from exc

    checks = {
        "database": "ok",
        "authentication": "ok",
        "curriculum": "ok",
    }
    if SERVE_FRONTEND:
        checks["frontend"] = "ok"
    return {
        "status": "ready",
        "checks": checks,
    }


def frontend_asset(path: str) -> Path | None:
    """Resolve a public frontend asset without allowing traversal or dotfiles."""

    if any(part.startswith(".") for part in Path(path).parts):
        return None
    candidate = (FRONTEND_DIST_DIR / path).resolve()
    if not candidate.is_relative_to(FRONTEND_DIST_DIR) or not candidate.is_file():
        return None
    return candidate


def frontend_file_response(path: str) -> FileResponse:
    asset = frontend_asset(path)
    if asset is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    media_type = "application/manifest+json" if path == "manifest.webmanifest" else None
    return FileResponse(asset, media_type=media_type)


@app.api_route("/{full_path:path}", methods=["GET", "HEAD"], include_in_schema=False)
async def serve_frontend(full_path: str):
    """Serve real assets and fall back to Vue for client-side routes."""

    if not SERVE_FRONTEND:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if any(part.startswith(".") for part in Path(full_path).parts):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if full_path == "api" or full_path.startswith(("api/", "media/")):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    asset = frontend_asset(full_path)
    if asset is not None:
        return frontend_file_response(full_path)
    if Path(full_path).suffix:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return frontend_file_response("index.html")

# 如果直接运行此文件，启动开发服务器
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",  # 应用模块和实例
        host="127.0.0.1",  # 监听地址
        port=8000,  # 监听端口
        reload=True  # 开发模式，代码变更时自动重载
    )
