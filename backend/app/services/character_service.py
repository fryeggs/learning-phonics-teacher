# -*- coding: utf-8 -*-
"""
汉字服务层
处理汉字相关的业务逻辑
"""

from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import List, Optional, Tuple
from ..models.character import Character
from ..models.sentence import Sentence
from ..models.learning_record import LearningRecord
from ..schemas.character import CharacterCreate, CharacterUpdate

class CharacterService:
    """汉字服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_character_by_id(self, character_id: int) -> Optional[Character]:
        """根据ID获取汉字"""
        return self.db.query(Character).filter(Character.id == character_id).first()
    
    def get_character_by_char(self, character: str) -> Optional[Character]:
        """根据汉字字符获取汉字信息"""
        return self.db.query(Character).filter(Character.character == character).first()
    
    def get_characters(
        self, 
        skip: int = 0, 
        limit: int = 100,
        level: Optional[int] = None,
        search: Optional[str] = None,
        order_by: str = "frequency_rank"
    ) -> Tuple[List[Character], int]:
        """
        获取汉字列表
        
        Args:
            skip: 跳过的记录数
            limit: 返回的记录数
            level: 汉字等级筛选
            search: 搜索关键词
            order_by: 排序字段
            
        Returns:
            (汉字列表, 总数)
        """
        query = self.db.query(Character)
        
        # 筛选条件
        if level:
            query = query.filter(Character.level == level)
        
        if search:
            query = query.filter(
                or_(
                    Character.character.contains(search),
                    Character.pinyin.contains(search),
                    Character.meaning.contains(search)
                )
            )
        
        # 只显示激活的汉字
        query = query.filter(Character.is_active == True)
        
        # 获取总数
        total = query.count()
        
        # 排序
        if order_by == "frequency_rank":
            query = query.order_by(Character.frequency_rank.asc())
        elif order_by == "stroke_count":
            query = query.order_by(Character.stroke_count.asc())
        elif order_by == "difficulty":
            query = query.order_by(Character.difficulty.asc())
        else:
            query = query.order_by(Character.id.asc())
        
        # 分页
        characters = query.offset(skip).limit(limit).all()
        
        return characters, total
    
    def get_characters_by_level(
        self,
        level: int,
        skip: int = 0,
        limit: int = 50,
        order_by: str = "frequency"
    ) -> Tuple[List[Character], int]:
        """根据等级获取汉字"""
        query = self.db.query(Character).filter(
            and_(Character.level == level, Character.is_active == True)
        )

        total = query.count()

        # 排序
        if order_by == "frequency":
            query = query.order_by(Character.frequency_rank.asc())
        elif order_by == "strokes":
            query = query.order_by(Character.stroke_count.asc())
        elif order_by == "pinyin":
            query = query.order_by(Character.pinyin.asc())
        elif order_by == "difficulty":
            query = query.order_by(Character.difficulty.asc())
        else:
            query = query.order_by(Character.frequency_rank.asc())

        characters = query.offset(skip).limit(limit).all()

        return characters, total
    
    def get_character_sentences(self, character_id: int, limit: int = 10) -> List[Sentence]:
        """获取汉字相关的句子"""
        return self.db.query(Sentence).filter(
            and_(
                Sentence.target_character_id == character_id,
                Sentence.is_active == True
            )
        ).limit(limit).all()
    
    def get_character_stats(self) -> dict:
        """获取汉字统计信息"""
        total_chars = self.db.query(Character).count()
        level1_chars = self.db.query(Character).filter(Character.level == 1).count()
        level2_chars = self.db.query(Character).filter(Character.level == 2).count()
        level3_chars = self.db.query(Character).filter(Character.level == 3).count()
        common_chars = self.db.query(Character).filter(Character.is_common == True).count()
        
        return {
            "total_characters": total_chars,
            "level1_characters": level1_chars,
            "level2_characters": level2_chars,
            "level3_characters": level3_chars,
            "common_characters": common_chars,
            "levels": {
                "1": {"count": level1_chars, "name": "一级汉字"},
                "2": {"count": level2_chars, "name": "二级汉字"},
                "3": {"count": level3_chars, "name": "三级汉字"}
            }
        }
    
    def create_character(self, character_data: CharacterCreate) -> Character:
        """创建新汉字"""
        # 检查汉字是否已存在
        existing = self.get_character_by_char(character_data.character)
        if existing:
            raise ValueError(f"汉字 '{character_data.character}' 已存在")
        
        character = Character(**character_data.dict())
        self.db.add(character)
        self.db.commit()
        self.db.refresh(character)
        
        return character
    
    def update_character(self, character_id: int, character_data: CharacterUpdate) -> Optional[Character]:
        """更新汉字信息"""
        character = self.get_character_by_id(character_id)
        if not character:
            return None
        
        # 更新字段
        for field, value in character_data.dict(exclude_unset=True).items():
            setattr(character, field, value)
        
        self.db.commit()
        self.db.refresh(character)
        
        return character
    
    def get_recommended_characters(self, user_id: int, limit: int = 10) -> List[Character]:
        """
        获取推荐学习的汉字
        基于用户当前等级和学习进度
        """
        # 获取用户还未学习的汉字
        subquery = self.db.query(LearningRecord.character_id).filter(
            LearningRecord.user_id == user_id
        ).subquery()
        
        query = self.db.query(Character).filter(
            and_(
                Character.is_active == True,
                ~Character.id.in_(subquery)
            )
        ).order_by(Character.frequency_rank.asc())
        
        return query.limit(limit).all()
    
    def search_characters(self, query: str, limit: int = 20) -> List[Character]:
        """搜索汉字"""
        return self.db.query(Character).filter(
            and_(
                Character.is_active == True,
                or_(
                    Character.character.contains(query),
                    Character.pinyin.contains(query),
                    Character.meaning.contains(query)
                )
            )
        ).order_by(Character.frequency_rank.asc()).limit(limit).all()
