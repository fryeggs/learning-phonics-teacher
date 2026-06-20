# -*- coding: utf-8 -*-
"""
用户数据模型
定义用户表结构和相关操作
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    """
    用户表模型
    存储用户基本信息和学习统计数据
    """
    __tablename__ = "users"  # 数据库表名
    
    # 主键ID，自动递增
    id = Column(Integer, primary_key=True, index=True, comment="用户ID")
    
    # 用户名，唯一且不能为空
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    
    # 邮箱，唯一且不能为空
    email = Column(String(100), unique=True, index=True, nullable=False, comment="邮箱")
    
    # 密码哈希值，不能为空
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    
    # 用户真实姓名
    full_name = Column(String(100), comment="真实姓名")
    
    # 用户年龄
    age = Column(Integer, comment="年龄")
    
    # 当前学习等级（1=一级汉字，2=二级汉字，3=三级汉字）
    current_level = Column(Integer, default=1, comment="当前学习等级")
    
    # 已掌握的汉字总数
    total_learned = Column(Integer, default=0, comment="已掌握汉字数量")
    
    # 学习天数统计
    study_days = Column(Integer, default=0, comment="学习天数")
    
    # 总学习时间（分钟）
    total_study_time = Column(Integer, default=0, comment="总学习时间（分钟）")
    
    # 连续学习天数
    streak_days = Column(Integer, default=0, comment="连续学习天数")
    
    # 积分总数
    total_points = Column(Integer, default=0, comment="积分总数")
    
    # 账户是否激活
    is_active = Column(Boolean, default=True, comment="账户是否激活")
    
    # 是否为管理员
    is_admin = Column(Boolean, default=False, comment="是否为管理员")
    
    # 创建时间，自动设置为当前时间
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    # 更新时间，每次更新时自动设置为当前时间
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 最后登录时间
    last_login = Column(DateTime(timezone=True), comment="最后登录时间")

    # 建立与学习记录的关系
    learning_records = relationship("LearningRecord", back_populates="user")

    # 建立与游戏记录的关系
    game_records = relationship("GameRecord", back_populates="user")

    def __repr__(self):
        """
        对象的字符串表示
        用于调试和日志输出
        """
        return f"<User(id={self.id}, username='{self.username}', level={self.current_level})>"
    
    def to_dict(self):
        """
        将用户对象转换为字典
        用于API响应
        """
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "age": self.age,
            "current_level": self.current_level,
            "total_learned": self.total_learned,
            "study_days": self.study_days,
            "total_study_time": self.total_study_time,
            "streak_days": self.streak_days,
            "total_points": self.total_points,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }
