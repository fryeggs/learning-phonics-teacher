# -*- coding: utf-8 -*-
"""
学习记录数据模型
记录用户对每个汉字的学习情况和掌握程度
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class LearningRecord(Base):
    """
    学习记录表模型
    记录用户对特定汉字的学习历史和掌握情况
    """
    __tablename__ = "learning_records"  # 数据库表名
    
    # 主键ID，自动递增
    id = Column(Integer, primary_key=True, index=True, comment="记录ID")
    
    # 用户ID，外键关联users表
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")
    
    # 汉字ID，外键关联characters表
    character_id = Column(Integer, ForeignKey("characters.id"), nullable=False, index=True, comment="汉字ID")
    
    # 连续正确次数
    correct_count = Column(Integer, default=0, comment="连续正确次数")
    
    # 总尝试次数
    total_attempts = Column(Integer, default=0, comment="总尝试次数")
    
    # 错误次数
    error_count = Column(Integer, default=0, comment="错误次数")
    
    # 掌握程度状态
    # 'new': 新字，未开始学习
    # 'learning': 学习中
    # 'reviewing': 复习中
    # 'mastered': 已学会
    # 'forgotten': 已遗忘，需重新学习
    mastery_level = Column(String(20), default='new', comment="掌握程度")
    
    # 学习阶段（间隔重复算法使用）
    # 1: 第一次学习
    # 2: 第一次复习（1天后）
    # 3: 第二次复习（3天后）
    # 4: 第三次复习（7天后）
    # 5: 第四次复习（15天后）
    # 6: 长期记忆（30天后）
    learning_stage = Column(Integer, default=1, comment="学习阶段")
    
    # 下次复习时间
    next_review = Column(DateTime(timezone=True), comment="下次复习时间")
    
    # 最后学习时间
    last_studied = Column(DateTime(timezone=True), comment="最后学习时间")
    
    # 最后正确时间
    last_correct = Column(DateTime(timezone=True), comment="最后正确时间")
    
    # 学习效率分数（0-100）
    efficiency_score = Column(Float, default=0.0, comment="学习效率分数")
    
    # 平均反应时间（秒）
    avg_response_time = Column(Float, comment="平均反应时间")
    
    # 是否需要额外练习
    needs_practice = Column(Boolean, default=False, comment="是否需要额外练习")
    
    # 学习笔记（用户自定义）
    notes = Column(String(500), comment="学习笔记")
    
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    # 更新时间
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 建立与用户表的关系
    user = relationship("User", back_populates="learning_records")
    
    # 建立与汉字表的关系
    character = relationship("Character", back_populates="learning_records")
    
    def __repr__(self):
        """
        对象的字符串表示
        """
        return f"<LearningRecord(user_id={self.user_id}, character_id={self.character_id}, level='{self.mastery_level}')>"
    
    def to_dict(self):
        """
        将学习记录对象转换为字典
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "character_id": self.character_id,
            "correct_count": self.correct_count,
            "total_attempts": self.total_attempts,
            "error_count": self.error_count,
            "mastery_level": self.mastery_level,
            "learning_stage": self.learning_stage,
            "next_review": self.next_review.isoformat() if self.next_review else None,
            "last_studied": self.last_studied.isoformat() if self.last_studied else None,
            "last_correct": self.last_correct.isoformat() if self.last_correct else None,
            "efficiency_score": self.efficiency_score,
            "avg_response_time": self.avg_response_time,
            "needs_practice": self.needs_practice,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    def calculate_next_review(self):
        """
        根据学习阶段计算下次复习时间
        实现间隔重复算法
        """
        from datetime import datetime, timedelta
        
        # 间隔天数映射
        intervals = {
            1: 1,    # 1天后
            2: 3,    # 3天后  
            3: 7,    # 7天后
            4: 15,   # 15天后
            5: 30,   # 30天后
            6: 60    # 60天后
        }
        
        days = intervals.get(self.learning_stage, 60)
        self.next_review = datetime.now() + timedelta(days=days)
        
        return self.next_review
