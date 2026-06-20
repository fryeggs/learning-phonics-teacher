# -*- coding: utf-8 -*-
"""
Pydantic数据模型包初始化文件
定义API请求和响应的数据结构
"""

try:
    from .character import CharacterResponse, CharacterCreate, CharacterUpdate
    from .user import UserResponse, UserCreate, UserLogin, UserUpdate
    from .learning import LearningRecordResponse, LearningRecordCreate, LearningRecordUpdate
    from .sentence import SentenceResponse, SentenceCreate
except ImportError:
    # 处理循环导入问题
    pass

__all__ = [
    "CharacterResponse",
    "CharacterCreate", 
    "CharacterUpdate",
    "UserResponse",
    "UserCreate",
    "UserLogin",
    "UserUpdate",
    "LearningRecordResponse",
    "LearningRecordCreate",
    "LearningRecordUpdate",
    "SentenceResponse",
    "SentenceCreate"
]
