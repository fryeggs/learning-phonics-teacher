# -*- coding: utf-8 -*-
"""
句子数据模型
存储用于"熟字带生字"学习策略的句子
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Sentence(Base):
    """
    句子表模型
    存储练习句子，用于"熟字带生字"学习策略
    """
    __tablename__ = "sentences"  # 数据库表名
    
    # 主键ID，自动递增
    id = Column(Integer, primary_key=True, index=True, comment="句子ID")
    
    # 句子内容
    content = Column(Text, nullable=False, comment="句子内容")
    
    # 目标汉字ID（这个句子主要用来学习的汉字）
    target_character_id = Column(Integer, ForeignKey("characters.id"), nullable=False, index=True, comment="目标汉字ID")
    
    # 句子中包含的所有汉字ID（JSON格式存储）
    character_ids = Column(Text, comment="句子中的汉字ID列表")
    
    # 句子难度等级（1-5，数字越大越难）
    difficulty_level = Column(Integer, default=1, comment="句子难度等级")
    
    # 句子类型
    # 'story': 故事句子
    # 'daily': 日常用语
    # 'poem': 诗词句子
    # 'idiom': 成语句子
    sentence_type = Column(String(20), default='daily', comment="句子类型")
    
    # 句子长度（字符数）
    length = Column(Integer, comment="句子长度")
    
    # 拼音标注
    pinyin = Column(Text, comment="句子拼音")
    
    # 句子释义或翻译
    meaning = Column(Text, comment="句子释义")
    
    # 使用频率（被选中练习的次数）
    usage_count = Column(Integer, default=0, comment="使用频率")
    
    # 是否启用
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 是否为系统预设句子
    is_system = Column(Boolean, default=True, comment="是否为系统句子")
    
    # 句子来源
    source = Column(String(100), comment="句子来源")
    
    # 建立与目标汉字的关系
    target_character = relationship("Character", foreign_keys=[target_character_id])
    
    def __repr__(self):
        """
        对象的字符串表示
        """
        return f"<Sentence(id={self.id}, content='{self.content[:20]}...', target_char_id={self.target_character_id})>"
    
    def to_dict(self):
        """
        将句子对象转换为字典
        """
        return {
            "id": self.id,
            "content": self.content,
            "target_character_id": self.target_character_id,
            "character_ids": self.character_ids,
            "difficulty_level": self.difficulty_level,
            "sentence_type": self.sentence_type,
            "length": self.length,
            "pinyin": self.pinyin,
            "meaning": self.meaning,
            "usage_count": self.usage_count,
            "is_active": self.is_active,
            "is_system": self.is_system,
            "source": self.source
        }
    
    def get_character_list(self):
        """
        获取句子中的汉字列表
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
        设置句子中的汉字ID列表
        """
        import json
        self.character_ids = json.dumps(char_ids)
    
    def highlight_target_character(self):
        """
        高亮显示目标汉字
        返回带有标记的句子内容
        """
        if self.target_character and self.target_character.character in self.content:
            target_char = self.target_character.character
            highlighted = self.content.replace(target_char, f"**{target_char}**")
            return highlighted
        return self.content
