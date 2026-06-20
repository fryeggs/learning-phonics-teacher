# -*- coding: utf-8 -*-
"""
汉字相关的Pydantic数据模型
定义汉字API的请求和响应数据结构
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime

class CharacterBase(BaseModel):
    """汉字基础模型"""
    character: str = Field(..., description="汉字字符", max_length=1)
    pinyin: str = Field("", description="拼音")
    frequency_rank: Optional[int] = Field(None, description="使用频率排名")
    level: int = Field(1, description="汉字等级", ge=1, le=3)
    stroke_count: Optional[int] = Field(None, description="笔画数")
    radical: Optional[str] = Field(None, description="部首")
    meaning: Optional[str] = Field(None, description="基本释义")
    difficulty: int = Field(5, description="学习难度", ge=1, le=10)

class CharacterCreate(CharacterBase):
    """创建汉字的请求模型"""
    pass

class CharacterUpdate(BaseModel):
    """更新汉字的请求模型"""
    pinyin: Optional[str] = None
    meaning: Optional[str] = None
    difficulty: Optional[int] = Field(None, ge=1, le=10)
    is_active: Optional[bool] = None

class CharacterResponse(CharacterBase):
    """汉字响应模型"""
    id: int
    radical_strokes: Optional[int] = None
    structure: Optional[str] = None
    common_words: Optional[str] = None
    audio_path: Optional[str] = None
    video_path: Optional[str] = None
    image_path: Optional[str] = None
    is_common: bool = True
    is_active: bool = True
    memory_tip: Optional[str] = None
    
    # 媒体文件URL
    audio_url: Optional[str] = None
    video_url: Optional[str] = None
    image_url: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

class CharacterWithSentences(CharacterResponse):
    """包含句子的汉字响应模型"""
    sentences: List['SentenceResponse'] = []

class CharacterStats(BaseModel):
    """汉字统计信息模型"""
    total_characters: int
    level1_characters: int
    level2_characters: int
    level3_characters: int
    common_characters: int
    levels: dict

class CharacterListResponse(BaseModel):
    """汉字列表响应模型"""
    characters: List[CharacterResponse]
    total: int
    skip: int
    limit: int

# 避免循环导入
from .sentence import SentenceResponse
CharacterWithSentences.model_rebuild()
