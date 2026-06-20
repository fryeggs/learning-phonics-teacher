# -*- coding: utf-8 -*-
"""
游戏记录数据模型
记录用户游戏成绩和统计数据
"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Float, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from .database import Base

class GameRecord(Base):
    """
    游戏记录表模型
    记录用户在各种汉字学习游戏中的表现
    """
    __tablename__ = "game_records"  # 数据库表名
    
    # 主键ID，自动递增
    id = Column(Integer, primary_key=True, index=True, comment="游戏记录ID")
    
    # 用户ID，外键关联users表
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")
    
    # 游戏类型
    # 'puzzle': 汉字拼图
    # 'match': 汉字连连看
    # 'writing': 汉字书写练习
    # 'recognition': 汉字识别
    # 'pronunciation': 发音练习
    game_type = Column(String(20), nullable=False, index=True, comment="游戏类型")
    
    # 游戏难度等级（1-5）
    difficulty_level = Column(Integer, default=1, comment="游戏难度等级")
    
    # 游戏得分
    score = Column(Integer, default=0, comment="游戏得分")
    
    # 最高得分
    high_score = Column(Integer, default=0, comment="最高得分")
    
    # 正确答案数
    correct_answers = Column(Integer, default=0, comment="正确答案数")
    
    # 错误答案数
    wrong_answers = Column(Integer, default=0, comment="错误答案数")
    
    # 总题目数
    total_questions = Column(Integer, default=0, comment="总题目数")
    
    # 正确率（百分比）
    accuracy_rate = Column(Float, default=0.0, comment="正确率")
    
    # 游戏用时（秒）
    play_time = Column(Integer, comment="游戏用时（秒）")
    
    # 平均反应时间（秒）
    avg_response_time = Column(Float, comment="平均反应时间")
    
    # 获得的积分
    points_earned = Column(Integer, default=0, comment="获得积分")
    
    # 是否完成游戏
    is_completed = Column(Boolean, default=False, comment="是否完成游戏")
    
    # 是否创造新纪录
    is_new_record = Column(Boolean, default=False, comment="是否创造新纪录")
    
    # 游戏中涉及的汉字ID列表（JSON格式）
    character_ids = Column(Text, comment="涉及的汉字ID列表")
    
    # 游戏详细数据（JSON格式存储具体的游戏过程）
    game_data = Column(Text, comment="游戏详细数据")
    
    # 游戏开始时间
    started_at = Column(DateTime(timezone=True), server_default=func.now(), comment="游戏开始时间")
    
    # 游戏结束时间
    finished_at = Column(DateTime(timezone=True), comment="游戏结束时间")
    
    # 创建时间
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    # 建立与用户表的关系
    user = relationship("User", back_populates="game_records")
    
    def __repr__(self):
        """
        对象的字符串表示
        """
        return f"<GameRecord(id={self.id}, user_id={self.user_id}, game='{self.game_type}', score={self.score})>"
    
    def to_dict(self):
        """
        将游戏记录对象转换为字典
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "game_type": self.game_type,
            "difficulty_level": self.difficulty_level,
            "score": self.score,
            "high_score": self.high_score,
            "correct_answers": self.correct_answers,
            "wrong_answers": self.wrong_answers,
            "total_questions": self.total_questions,
            "accuracy_rate": self.accuracy_rate,
            "play_time": self.play_time,
            "avg_response_time": self.avg_response_time,
            "points_earned": self.points_earned,
            "is_completed": self.is_completed,
            "is_new_record": self.is_new_record,
            "character_ids": self.character_ids,
            "game_data": self.game_data,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
    
    def calculate_accuracy(self):
        """
        计算正确率
        """
        if self.total_questions > 0:
            self.accuracy_rate = (self.correct_answers / self.total_questions) * 100
        else:
            self.accuracy_rate = 0.0
        return self.accuracy_rate
    
    def get_character_list(self):
        """
        获取游戏中涉及的汉字ID列表
        """
        import json
        if self.character_ids:
            try:
                return json.loads(self.character_ids)
            except:
                return []
        return []
    
    def set_character_list(self, char_ids):
        """
        设置游戏中涉及的汉字ID列表
        """
        import json
        self.character_ids = json.dumps(char_ids)
