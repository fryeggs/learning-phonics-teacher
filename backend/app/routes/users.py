# -*- coding: utf-8 -*-
"""
用户相关API路由
提供用户注册、登录等功能的API接口
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..models.database import get_db
from ..services.user_service import UserService
from ..schemas.user import LearnerProfileUpdate, PasswordChange, UserResponse, UserStats
from .auth import get_current_user_dependency

# 创建路由器
router = APIRouter(prefix="/users", tags=["用户管理"])

@router.get("/stats", response_model=UserStats, summary="获取用户统计信息")
async def get_user_stats(db: Session = Depends(get_db)):
    """
    获取用户统计信息
    """
    user_service = UserService(db)
    stats = user_service.get_user_stats()

    return UserStats(**stats)

@router.put("/profile", response_model=UserResponse, summary="更新用户资料")
async def update_user_profile(
    user_data: LearnerProfileUpdate,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    更新当前用户的个人资料

    仅允许修改显示名称、邮箱和年龄。
    """
    user_service = UserService(db)

    try:
        updated_user = user_service.update_learner_profile(current_user.id, user_data)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    if not updated_user:
        raise HTTPException(status_code=404, detail="用户不存在")

    return UserResponse.model_validate(updated_user)


@router.post("/password", summary="修改当前用户密码")
async def change_user_password(
    password_data: PasswordChange,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    user_service = UserService(db)
    try:
        user_service.change_password(
            current_user.id,
            password_data.current_password,
            password_data.new_password,
        )
    except ValueError as exc:
        status_code = 404 if str(exc) == "用户不存在" else 400
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc
    return {"message": "密码修改成功"}

@router.get("/profile", response_model=UserResponse, summary="获取用户资料")
async def get_user_profile(
    current_user: UserResponse = Depends(get_current_user_dependency)
):
    """
    获取当前用户的详细资料
    """
    return current_user
