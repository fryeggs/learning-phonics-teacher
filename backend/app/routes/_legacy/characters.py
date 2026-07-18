# -*- coding: utf-8 -*-
"""
汉字相关API路由
提供汉字查询、学习等功能的API接口
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from ..models.database import get_db
from ..models.character import Character
from ..models.sentence import Sentence
from ..services.character_service import CharacterService
from ..schemas.character import (
    CharacterResponse,
    CharacterWithSentences,
    CharacterStats,
    CharacterListResponse
)

# 创建路由器
router = APIRouter(prefix="/characters", tags=["汉字管理"])

@router.get("/", response_model=CharacterListResponse, summary="获取汉字列表")
async def get_characters(
    skip: int = Query(0, description="跳过的记录数"),
    limit: int = Query(100, description="返回的记录数", le=1000),
    level: Optional[int] = Query(None, description="汉字等级筛选"),
    search: Optional[str] = Query(None, description="搜索汉字"),
    order_by: str = Query("frequency", description="排序方式"),
    db: Session = Depends(get_db)
):
    """
    获取汉字列表

    参数:
    - skip: 跳过的记录数（用于分页）
    - limit: 返回的记录数（最大1000）
    - level: 汉字等级筛选（1=一级字，2=二级字，3=三级字）
    - search: 搜索汉字（模糊匹配）
    """
    char_service = CharacterService(db)
    characters, total = char_service.get_characters(
        skip=skip,
        limit=limit,
        level=level,
        search=search,
        order_by=order_by
    )

    # 转换为响应格式
    character_responses = []
    for char in characters:
        char_dict = char.to_dict()
        char_dict.update(char.get_media_urls())
        character_responses.append(CharacterResponse(**char_dict))

    return CharacterListResponse(
        characters=character_responses,
        total=total,
        skip=skip,
        limit=limit
    )

@router.get("/{character_id}", summary="获取单个汉字详情")
async def get_character(
    character_id: int,
    db: Session = Depends(get_db)
):
    """
    获取单个汉字的详细信息
    
    参数:
    - character_id: 汉字ID
    """
    character = db.query(Character).filter(Character.id == character_id).first()
    
    if not character:
        raise HTTPException(status_code=404, detail="汉字不存在")
    
    # 获取相关句子
    sentences = db.query(Sentence).filter(
        Sentence.target_character_id == character_id
    ).limit(10).all()
    
    result = character.to_dict()
    result.update(character.get_media_urls())
    result["sentences"] = [sentence.to_dict() for sentence in sentences]
    
    return result

@router.get("/search/{character}", summary="按汉字搜索")
async def search_character(
    character: str,
    db: Session = Depends(get_db)
):
    """
    按汉字字符搜索
    
    参数:
    - character: 汉字字符
    """
    char_obj = db.query(Character).filter(Character.character == character).first()
    
    if not char_obj:
        raise HTTPException(status_code=404, detail=f"汉字 '{character}' 不存在")
    
    # 获取相关句子
    sentences = db.query(Sentence).filter(
        Sentence.target_character_id == char_obj.id
    ).limit(10).all()
    
    result = char_obj.to_dict()
    result.update(char_obj.get_media_urls())
    result["sentences"] = [sentence.to_dict() for sentence in sentences]
    
    return result

@router.get("/level/{level}", summary="按等级获取汉字")
async def get_characters_by_level(
    level: int,
    skip: int = Query(0, description="跳过的记录数"),
    limit: int = Query(50, description="返回的记录数", le=500),
    order_by: str = Query("frequency", description="排序方式"),
    db: Session = Depends(get_db)
):
    """
    按等级获取汉字列表
    
    参数:
    - level: 汉字等级（1=一级字，2=二级字，3=三级字）
    - skip: 跳过的记录数
    - limit: 返回的记录数
    """
    if level not in [1, 2, 3]:
        raise HTTPException(status_code=400, detail="汉字等级必须是1、2或3")

    char_service = CharacterService(db)
    characters, total = char_service.get_characters_by_level(
        level=level,
        skip=skip,
        limit=limit,
        order_by=order_by
    )
    
    result = []
    for char in characters:
        char_dict = char.to_dict()
        char_dict.update(char.get_media_urls())
        result.append(char_dict)

    return {
        "characters": result,
        "level": level,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/stats/summary", response_model=CharacterStats, summary="获取汉字统计信息")
async def get_character_stats(db: Session = Depends(get_db)):
    """
    获取汉字数据库统计信息
    """
    char_service = CharacterService(db)
    stats = char_service.get_character_stats()

    return CharacterStats(**stats)
