# -*- coding: utf-8 -*-
"""
学习记录相关的Pydantic数据模型
定义学习记录API的请求和响应数据结构
"""

from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, List
from datetime import datetime

class LearningRecordBase(BaseModel):
    """学习记录基础模型"""
    user_id: int = Field(..., description="用户ID")
    character_id: int = Field(..., description="汉字ID")

class LearningRecordCreate(LearningRecordBase):
    """创建学习记录的请求模型"""
    is_correct: bool = Field(..., description="是否正确")
    response_time: Optional[float] = Field(None, description="反应时间（秒）")

class LearningRecordUpdate(BaseModel):
    """更新学习记录的请求模型"""
    is_correct: bool = Field(..., description="是否正确")
    response_time: Optional[float] = Field(None, description="反应时间（秒）")

class LearningRecordResponse(LearningRecordBase):
    """学习记录响应模型"""
    id: int
    correct_count: int = 0
    total_attempts: int = 0
    error_count: int = 0
    mastery_level: str = "new"
    learning_stage: int = 1
    next_review: Optional[datetime] = None
    last_studied: Optional[datetime] = None
    last_correct: Optional[datetime] = None
    efficiency_score: float = 0.0
    avg_response_time: Optional[float] = None
    needs_practice: bool = False
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class StudySession(BaseModel):
    """学习会话模型"""
    character_id: int
    is_correct: bool
    response_time: Optional[float] = None
    difficulty_rating: Optional[int] = Field(None, ge=1, le=5)

class StudySessionResponse(BaseModel):
    """学习会话响应模型"""
    session_id: str
    character: dict
    next_character: Optional[dict] = None
    progress: dict
    recommendations: List[str] = []
