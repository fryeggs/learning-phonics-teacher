# -*- coding: utf-8 -*-
"""Registration, login, revocable sessions, and password recovery routes."""

from datetime import timedelta
import os
from typing import Optional

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Cookie,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from ..auth_security import (
    client_ip,
    login_limiter,
    protected_hash,
    recovery_limiter,
)
from ..models.database import get_db
from ..schemas.user import (
    PasswordResetComplete,
    PasswordResetRequestCreate,
    Token,
    UserCreate,
    UserLogin,
    UserResponse,
)
from ..services.email_service import (
    deliver_password_reset_email,
    password_reset_email_configured,
)
from ..services.user_service import ACCESS_TOKEN_EXPIRE_MINUTES, UserService


router = APIRouter(prefix="/auth", tags=["用户认证"])
security = HTTPBearer(auto_error=False)
REFRESH_COOKIE = "learning_refresh_token"
REFRESH_COOKIE_MAX_AGE = 7 * 24 * 60 * 60
GENERIC_LOGIN_ERROR = "账号或密码错误"
GENERIC_RECOVERY_MESSAGE = (
    "如果账号存在，我们会发送重置邮件；若未收到邮件，请联系管理员处理。"
)


def _cookie_secure(request: Request) -> bool:
    explicit = os.getenv("AUTH_COOKIE_SECURE")
    if explicit is not None:
        return explicit.strip().lower() in {"1", "true", "yes", "on"}
    return request.headers.get("x-forwarded-proto", request.url.scheme) == "https"


def _set_refresh_cookie(response: Response, request: Request, token: str) -> None:
    response.set_cookie(
        key=REFRESH_COOKIE,
        value=token,
        max_age=REFRESH_COOKIE_MAX_AGE,
        httponly=True,
        secure=_cookie_secure(request),
        samesite="lax",
        path="/api/auth",
    )


def _delete_refresh_cookie(response: Response) -> None:
    response.delete_cookie(key=REFRESH_COOKIE, path="/api/auth", samesite="lax")


def _raise_rate_limit(retry_after: int) -> None:
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail="尝试次数过多，请稍后再试",
        headers={"Retry-After": str(retry_after)},
    )


def _authenticated_user(
    credentials: Optional[HTTPAuthorizationCredentials],
    db: Session,
):
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供登录令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_service = UserService(db)
    token_data = user_service.verify_token(credentials.credentials)
    user = token_data and user_service.validate_token_session(token_data)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="登录状态已失效，请重新登录",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


@router.post("/register", response_model=UserResponse, summary="用户注册")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    try:
        user = UserService(db).create_user(user_data)
        return UserResponse.model_validate(user)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/login", response_model=Token, summary="用户登录")
async def login(
    login_data: UserLogin,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    identifier = login_data.username.strip()
    raw_ip = client_ip(request)
    ip_hash = protected_hash(raw_ip)
    identifier_key = f"login:identifier:{protected_hash(identifier.casefold())}:{ip_hash}"
    ip_key = f"login:ip:{ip_hash}"
    retry = login_limiter.retry_after(identifier_key, limit=5, window_seconds=15 * 60)
    retry = retry or login_limiter.retry_after(ip_key, limit=30, window_seconds=15 * 60)
    if retry:
        _raise_rate_limit(retry)

    user_service = UserService(db)
    user, _ = user_service.authenticate_user(identifier, login_data.password)
    if not user:
        login_limiter.record(identifier_key, window_seconds=15 * 60)
        login_limiter.record(ip_key, window_seconds=15 * 60)
        user_service.record_login_failure(ip_hash)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=GENERIC_LOGIN_ERROR,
            headers={"WWW-Authenticate": "Bearer"},
        )

    login_limiter.clear(identifier_key)
    access_token, refresh_token = user_service.create_session(
        user,
        client_ip_hash=ip_hash,
        user_agent=request.headers.get("user-agent", ""),
    )
    _set_refresh_cookie(response, request, refresh_token)
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/forgot-password", summary="申请找回密码")
async def forgot_password(
    payload: PasswordResetRequestCreate,
    background_tasks: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
):
    identifier = payload.identifier.strip()
    ip_hash = protected_hash(client_ip(request))
    ip_key = f"recovery:ip:{ip_hash}"
    identifier_key = f"recovery:identifier:{protected_hash(identifier.casefold())}:{ip_hash}"
    retry = recovery_limiter.consume(ip_key, limit=10, window_seconds=60 * 60)
    retry = retry or recovery_limiter.consume(
        identifier_key,
        limit=3,
        window_seconds=60 * 60,
    )
    if retry:
        _raise_rate_limit(retry)

    reset_request, user, raw_token = UserService(db).create_password_reset_request(
        identifier,
        client_ip_hash=ip_hash,
    )
    if reset_request and user and raw_token and password_reset_email_configured():
        background_tasks.add_task(
            deliver_password_reset_email,
            reset_request.id,
            user.email,
            user.full_name or user.username,
            raw_token,
        )
    return {"message": GENERIC_RECOVERY_MESSAGE}


@router.post("/reset-password", summary="使用一次性链接重置密码")
async def reset_password(
    payload: PasswordResetComplete,
    request: Request,
    db: Session = Depends(get_db),
):
    ip_hash = protected_hash(client_ip(request))
    retry = recovery_limiter.consume(
        f"reset:ip:{ip_hash}",
        limit=10,
        window_seconds=15 * 60,
    )
    if retry:
        _raise_rate_limit(retry)
    try:
        completed = UserService(db).reset_password_with_token(
            payload.token,
            payload.new_password,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not completed:
        raise HTTPException(status_code=400, detail="重置链接无效或已过期")
    return {"message": "密码已重置，请使用新密码登录"}


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db),
):
    return UserResponse.model_validate(_authenticated_user(credentials, db))


async def get_current_user_dependency(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db),
) -> UserResponse:
    return UserResponse.model_validate(_authenticated_user(credentials, db))


@router.post("/refresh", response_model=Token, summary="刷新访问令牌")
async def refresh_token(
    request: Request,
    response: Response,
    refresh_token: Optional[str] = Cookie(default=None, alias=REFRESH_COOKIE),
    db: Session = Depends(get_db),
):
    user_service = UserService(db)
    token_data = refresh_token and user_service.verify_token(refresh_token, "refresh")
    rotated = token_data and user_service.rotate_refresh_token(refresh_token, token_data)
    if not rotated:
        _delete_refresh_cookie(response)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="刷新登录状态失败，请重新登录",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = user_service.get_user_by_id(token_data["user_id"])
    access_token, new_refresh_token = rotated
    _set_refresh_cookie(response, request, new_refresh_token)
    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/logout", summary="退出并撤销当前会话")
async def logout(
    response: Response,
    refresh_token: Optional[str] = Cookie(default=None, alias=REFRESH_COOKIE),
    db: Session = Depends(get_db),
):
    if refresh_token:
        UserService(db).revoke_session(refresh_token)
    _delete_refresh_cookie(response)
    return {"message": "已安全退出"}
