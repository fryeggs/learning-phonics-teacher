# -*- coding: utf-8 -*-
"""
汉字数据模型
定义汉字表结构，存储汉字基础信息
"""

from sqlalchemy import Column, Integer, String, Text, Boolean
from sqlalchemy.orm import relationship
from .database import Base

class Character(Base):
    """
    汉字表模型
    存储汉字的基础信息，包括字形、读音、释义等
    """
    __tablename__ = "characters"  # 数据库表名
    
    # 主键ID，自动递增
    id = Column(Integer, primary_key=True, index=True, comment="汉字ID")
    
    # 汉字字符，唯一且不能为空
    character = Column(String(1), unique=True, index=True, nullable=False, comment="汉字")
    
    # 拼音，支持多音字用逗号分隔
    pinyin = Column(String(100), nullable=False, comment="拼音")
    
    # 使用频率排名（数字越小越常用）
    frequency_rank = Column(Integer, index=True, comment="使用频率排名")
    
    # 汉字等级（1=一级字，2=二级字，3=三级字）
    level = Column(Integer, index=True, comment="汉字等级")
    
    # 笔画数
    stroke_count = Column(Integer, comment="笔画数")
    
    # 部首
    radical = Column(String(10), comment="部首")
    
    # 部首笔画数
    radical_strokes = Column(Integer, comment="部首笔画数")
    
    # 汉字结构（左右、上下、包围等）
    structure = Column(String(20), comment="汉字结构")
    
    # 基本释义
    meaning = Column(Text, comment="基本释义")
    
    # 常用词组（JSON格式存储）
    common_words = Column(Text, comment="常用词组")
    
    # 音频文件路径
    audio_path = Column(String(255), comment="音频文件路径")
    
    # 书写视频文件路径
    video_path = Column(String(255), comment="书写视频路径")
    
    # 汉字图片路径
    image_path = Column(String(255), comment="汉字图片路径")
    
    # 是否为常用字
    is_common = Column(Boolean, default=True, comment="是否为常用字")
    
    # 是否启用（用于管理员控制）
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 学习难度系数（1-10，数字越大越难）
    difficulty = Column(Integer, default=5, comment="学习难度系数")
    
    # 记忆技巧或口诀
    memory_tip = Column(Text, comment="记忆技巧")

    # 建立与学习记录的关系
    learning_records = relationship("LearningRecord", back_populates="character")

    def __repr__(self):
        """
        对象的字符串表示
        """
        return f"<Character(id={self.id}, char='{self.character}', pinyin='{self.pinyin}', level={self.level})>"
    
    def to_dict(self):
        """
        将汉字对象转换为字典
        用于API响应
        """
        return {
            "id": self.id,
            "character": self.character,
            "pinyin": self.pinyin,
            "frequency_rank": self.frequency_rank,
            "level": self.level,
            "stroke_count": self.stroke_count,
            "radical": self.radical,
            "radical_strokes": self.radical_strokes,
            "structure": self.structure,
            "meaning": self.meaning,
            "common_words": self.common_words,
            "audio_path": self.audio_path,
            "video_path": self.video_path,
            "image_path": self.image_path,
            "is_common": self.is_common,
            "is_active": self.is_active,
            "difficulty": self.difficulty,
            "memory_tip": self.memory_tip
        }
    
    def get_media_urls(self, base_url="http://127.0.0.1:8000"):
        """
        获取媒体文件的完整URL
        """
        return {
            "audio_url": f"{base_url}/media/audio/{self.character}.mp3" if self.audio_path else None,
            "video_url": f"{base_url}/media/video/{self.character}_writing.mp4" if self.video_path else None,
            "image_url": f"{base_url}/media/images/{self.character}.png" if self.image_path else None
        }
