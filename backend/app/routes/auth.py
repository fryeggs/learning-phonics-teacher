# -*- coding: utf-8 -*-
"""
用户认证相关API路由
提供用户注册、登录、JWT认证等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import timedelta
from ..models.database import get_db
from ..services.user_service import UserService
from ..schemas.user import UserCreate, UserLogin, UserResponse, Token

# 创建路由器
router = APIRouter(prefix="/auth", tags=["用户认证"])

# JWT认证
security = HTTPBearer()


def ensure_active_user(user) -> None:
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账号已停用，请联系管理员",
            headers={"WWW-Authenticate": "Bearer"},
        )


def ensure_token_matches_user(user, token_data: dict) -> None:
    if user.username != token_data["username"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌与账号不匹配",
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.post("/register", response_model=UserResponse, summary="用户注册")
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    用户注册
    
    参数:
    - username: 用户名（3-50字符）
    - email: 邮箱地址
    - password: 密码（至少6字符）
    - full_name: 真实姓名（可选）
    - age: 年龄（可选）
    """
    user_service = UserService(db)
    
    try:
        user = user_service.create_user(user_data)
        return UserResponse.model_validate(user)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login", response_model=Token, summary="用户登录")
async def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录
    
    参数:
    - username: 用户名或邮箱
    - password: 密码
    
    返回:
    - access_token: JWT访问令牌
    - token_type: 令牌类型
    - expires_in: 过期时间（秒）
    - user: 用户信息
    """
    user_service = UserService(db)

    user, error_message = user_service.authenticate_user(login_data.username, login_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=error_message,
            headers={"WWW-Authenticate": "Bearer"},
        )
    ensure_active_user(user)
    
    # 创建访问令牌和刷新令牌
    access_token_expires = timedelta(hours=24)  # 24小时
    access_token = user_service.create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )

    refresh_token = user_service.create_refresh_token(
        data={"sub": user.username, "user_id": user.id}
    )

    return Token(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=24 * 60 * 60,  # 24小时
        user=UserResponse.model_validate(user)
    )

@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    获取当前登录用户的信息
    
    需要在请求头中包含JWT令牌：
    Authorization: Bearer <token>
    """
    user_service = UserService(db)
    
    # 验证令牌
    token_data = user_service.verify_token(credentials.credentials)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 获取用户信息
    user = user_service.get_user_by_id(token_data["user_id"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    ensure_token_matches_user(user, token_data)
    ensure_active_user(user)
    
    return UserResponse.model_validate(user)

async def get_current_user_dependency(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> UserResponse:
    """
    获取当前用户的依赖函数
    用于其他需要用户认证的API
    """
    user_service = UserService(db)
    
    # 验证令牌
    token_data = user_service.verify_token(credentials.credentials)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 获取用户信息
    user = user_service.get_user_by_id(token_data["user_id"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    ensure_token_matches_user(user, token_data)
    ensure_active_user(user)
    
    return UserResponse.model_validate(user)

@router.post("/refresh", response_model=Token, summary="刷新访问令牌")
async def refresh_token(refresh_token: str, db: Session = Depends(get_db)):
    """
    使用刷新令牌获取新的访问令牌

    参数:
    - refresh_token: 刷新令牌

    返回:
    - access_token: 新的JWT访问令牌
    - refresh_token: 新的刷新令牌
    - token_type: 令牌类型
    - expires_in: 过期时间（秒）
    - user: 用户信息
    """
    user_service = UserService(db)

    # 验证刷新令牌
    token_data = user_service.verify_token(refresh_token, "refresh")
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的刷新令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 获取用户信息
    user = user_service.get_user_by_id(token_data["user_id"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    ensure_token_matches_user(user, token_data)
    ensure_active_user(user)

    # 创建新的访问令牌和刷新令牌
    access_token_expires = timedelta(hours=24)
    new_access_token = user_service.create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )

    new_refresh_token = user_service.create_refresh_token(
        data={"sub": user.username, "user_id": user.id}
    )

    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token,
        token_type="bearer",
        expires_in=24 * 60 * 60,  # 24小时
        user=UserResponse.model_validate(user)
    )
