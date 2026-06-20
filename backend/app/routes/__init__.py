# -*- coding: utf-8 -*-
"""
API路由包初始化文件
"""

from .characters import router as characters_router
from .users import router as users_router
from .auth import router as auth_router
from .learning import router as learning_router

__all__ = [
    "characters_router",
    "users_router",
    "auth_router",
    "learning_router"
]
