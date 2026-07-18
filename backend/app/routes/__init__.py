# -*- coding: utf-8 -*-
"""
API路由包初始化文件
"""

from .users import router as users_router
from .auth import router as auth_router
from .phonics import router as phonics_router
from .admin import router as admin_router

__all__ = [
    "users_router",
    "auth_router",
    "phonics_router",
    "admin_router"
]
