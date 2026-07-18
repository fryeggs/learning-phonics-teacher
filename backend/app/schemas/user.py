# -*- coding: utf-8 -*-
"""
用户相关的Pydantic数据模型
定义用户API的请求和响应数据结构
"""

from pydantic import BaseModel, ConfigDict, Field
from pydantic import EmailStr
from typing import List, Optional
from datetime import datetime

class UserBase(BaseModel):
    """用户基础模型"""
    username: str = Field(..., description="用户名", min_length=3, max_length=50)
    email: EmailStr = Field(..., description="邮箱地址")
    full_name: Optional[str] = Field(None, description="真实姓名", max_length=100)
    age: Optional[int] = Field(None, description="年龄", ge=1, le=150)

class UserCreate(UserBase):
    """创建用户的请求模型"""
    password: str = Field(..., description="密码", min_length=12, max_length=100)

class UserLogin(BaseModel):
    """用户登录请求模型"""
    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")

class UserUpdate(BaseModel):
    """更新用户信息的请求模型"""
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = Field(None)
    full_name: Optional[str] = Field(None, max_length=100)
    age: Optional[int] = Field(None, ge=1, le=150)
    current_level: Optional[int] = Field(None, ge=1, le=3)
    is_active: Optional[bool] = Field(None)
    is_admin: Optional[bool] = Field(None)


class LearnerProfileUpdate(BaseModel):
    """Fields a learner is allowed to edit on their own account."""

    model_config = ConfigDict(extra="forbid")

    email: Optional[EmailStr] = Field(None)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=1, le=150)


class PasswordChange(BaseModel):
    """Authenticated password change request."""

    model_config = ConfigDict(extra="forbid")

    current_password: str = Field(..., min_length=1, max_length=100)
    new_password: str = Field(..., min_length=12, max_length=100)


class PasswordResetRequestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    identifier: str = Field(..., min_length=3, max_length=100)


class PasswordResetComplete(BaseModel):
    model_config = ConfigDict(extra="forbid")

    token: str = Field(..., min_length=20, max_length=200)
    new_password: str = Field(..., min_length=12, max_length=100)

class UserResponse(UserBase):
    """用户响应模型"""
    id: int
    current_level: int = 1
    total_learned: int = 0
    study_days: int = 0
    total_study_time: int = 0
    streak_days: int = 0
    total_points: int = 0
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime
    last_login: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class UserStats(BaseModel):
    """用户统计信息模型"""
    total_users: int
    active_users: int
    inactive_users: int


class AdminUserListResponse(BaseModel):
    """Paginated account list returned only to administrators."""

    items: List[UserResponse]
    total: int
    page: int
    page_size: int


class AdminAccountStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: bool


class AdminAccountRoleUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_admin: bool


class AdminPasswordReset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    new_password: str = Field(..., min_length=12, max_length=100)


class AdminPasswordResetRequestResponse(BaseModel):
    id: int
    user_id: int
    username: str
    email: EmailStr
    full_name: Optional[str] = None
    status: str
    requested_at: datetime
    expires_at: datetime

class Token(BaseModel):
    """JWT令牌响应模型"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse

class TokenData(BaseModel):
    """JWT令牌数据模型"""
    username: Optional[str] = None
    user_id: Optional[int] = None
