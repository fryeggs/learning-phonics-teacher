# -*- coding: utf-8 -*-
"""
数据模型包初始化文件
导出所有数据模型供其他模块使用
"""

from .database import Base, engine, SessionLocal, get_db
from .user import User
from .auth import AuthAuditEvent, AuthSession, PasswordResetRequest
from .phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsProgress,
    PhonicsPronunciationAttempt,
    PhonicsRule,
    PhonicsSkillEvidence,
    PhonicsStudySession,
    PhonicsWord,
)

# 导出所有模型
__all__ = [
    "Base",
    "engine",
    "SessionLocal",
    "get_db",
    "User",
    "AuthSession",
    "PasswordResetRequest",
    "AuthAuditEvent",
    "PhonicsRule",
    "PhonicsWord",
    "PhonicsProgress",
    "PhonicsDailyActivity",
    "PhonicsIntroductionProgress",
    "PhonicsSkillEvidence",
    "PhonicsCertificationEvidence",
    "PhonicsStudySession",
    "PhonicsPronunciationAttempt"
]
