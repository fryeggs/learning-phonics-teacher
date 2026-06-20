# -*- coding: utf-8 -*-
"""
句子相关的Pydantic数据模型
定义句子API的请求和响应数据结构
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List

class SentenceBase(BaseModel):
    """句子基础模型"""
    content: str = Field(..., description="句子内容", min_length=1, max_length=500)
    target_character_id: int = Field(..., description="目标汉字ID")
    difficulty_level: int = Field(1, description="句子难度等级", ge=1, le=5)
    sentence_type: str = Field("daily", description="句子类型")

class SentenceCreate(SentenceBase):
    """创建句子的请求模型"""
    pinyin: Optional[str] = Field(None, description="句子拼音")
    meaning: Optional[str] = Field(None, description="句子释义")

class SentenceResponse(SentenceBase):
    """句子响应模型"""
    id: int
    character_ids: Optional[str] = None
    length: Optional[int] = None
    pinyin: Optional[str] = None
    meaning: Optional[str] = None
    usage_count: int = 0
    is_active: bool = True
    is_system: bool = True
    source: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)
