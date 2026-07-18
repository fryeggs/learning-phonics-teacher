# -*- coding: utf-8 -*-
"""
用户数据模型
定义用户表结构和相关操作
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    """
    用户表模型
    存储用户基本信息和学习统计数据
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, comment="用户ID")
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    email = Column(String(100), unique=True, index=True, nullable=False, comment="邮箱")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    full_name = Column(String(100), comment="真实姓名")
    age = Column(Integer, comment="年龄")
    total_learned = Column(Integer, default=0, comment="已掌握规则数量")
    study_days = Column(Integer, default=0, comment="学习天数")
    total_study_time = Column(Integer, default=0, comment="总学习时间（分钟）")
    streak_days = Column(Integer, default=0, comment="连续学习天数")
    total_points = Column(Integer, default=0, comment="积分总数")
    is_active = Column(Boolean, default=True, comment="账户是否激活")
    is_admin = Column(Boolean, default=False, comment="是否为管理员")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
    last_login = Column(DateTime(timezone=True), comment="最后登录时间")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}')>"
    
    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "age": self.age,
            "total_learned": self.total_learned,
            "study_days": self.study_days,
            "total_study_time": self.total_study_time,
            "streak_days": self.streak_days,
            "total_points": self.total_points,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }
