# -*- coding: utf-8 -*-
"""
学习服务层
处理学习记录和学习算法相关的业务逻辑
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import random
from ..models.learning_record import LearningRecord
from ..models.character import Character
from ..models.user import User
from ..schemas.learning import LearningRecordCreate, StudySession
from ..utils.learning_algorithm import SpacedRepetitionAlgorithm, LearningDifficultyCalculator

class LearningService:
    """学习服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_learning_record(self, user_id: int, character_id: int) -> Optional[LearningRecord]:
        """获取用户对特定汉字的学习记录"""
        return self.db.query(LearningRecord).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.character_id == character_id
            )
        ).first()
    
    def create_or_update_learning_record(
        self,
        user_id: int,
        character_id: int,
        is_correct: bool,
        response_time: Optional[float] = None,
        confidence: int = 3
    ) -> LearningRecord:
        """创建或更新学习记录 - 新的简化逻辑"""
        record = self.get_learning_record(user_id, character_id)

        # 根据confidence确定用户选择
        if is_correct:
            if confidence >= 5:
                choice = 'recognize'  # 认识
            else:
                choice = 'impression'  # 有印象
        else:
            choice = 'unknown'  # 完全不认识

        if not record:
            # 创建新记录
            record = LearningRecord(
                user_id=user_id,
                character_id=character_id,
                correct_count=1 if is_correct else 0,
                total_attempts=1,
                error_count=0 if is_correct else 1,
                mastery_level=SpacedRepetitionAlgorithm.calculate_mastery_level(choice),
                learning_stage=1,
                last_studied=datetime.now()
            )
            self.db.add(record)
        else:
            # 更新现有记录
            record.total_attempts += 1
            record.last_studied = datetime.now()

            if is_correct:
                record.correct_count += 1
                record.last_correct = datetime.now()
                # 重置连续错误计数
                record.error_count = 0
            else:
                record.error_count += 1
                record.correct_count = 0

            # 新的掌握程度判断逻辑
            if choice == 'unknown':
                # 任意一次"完全不认识" → 需加强列表
                record.mastery_level = 'forgotten'
            elif choice == 'impression':
                # 任意一次"有点熟悉" → 复习列表
                # 但如果已经在复习列表中，且连续2次及以上"有点熟悉" → 需加强列表
                if record.mastery_level == 'reviewing':
                    # 检查是否连续多次"有点熟悉"
                    # 这里我们用correct_count来跟踪连续的"有点熟悉"次数
                    if is_correct and record.correct_count >= 1:  # 已经有1次，这是第2次
                        record.mastery_level = 'forgotten'
                    else:
                        record.mastery_level = 'reviewing'
                else:
                    record.mastery_level = 'reviewing'
            elif choice == 'recognize':
                # "认识"的处理
                if record.mastery_level == 'reviewing' or record.mastery_level == 'forgotten':
                    # 如果之前在复习或需加强列表中，需要连续3次都认识才能到已掌握
                    if record.correct_count >= 2:  # 这是第3次认识
                        record.mastery_level = 'mastered'
                    else:
                        # 保持在复习列表中
                        record.mastery_level = 'reviewing'
                else:
                    # 新汉字第一次认识，直接到已掌握
                    record.mastery_level = 'mastered'
            else:
                # 其他情况，使用默认算法
                record.mastery_level = SpacedRepetitionAlgorithm.calculate_mastery_level(choice)
        
        # 更新反应时间
        if response_time:
            if record.avg_response_time:
                record.avg_response_time = (record.avg_response_time + response_time) / 2
            else:
                record.avg_response_time = response_time
        
        # 使用智能算法计算下次复习时间
        record.next_review = SpacedRepetitionAlgorithm.calculate_next_review(
            record.learning_stage, is_correct,
            self._get_character_difficulty(character_id)
        )

        # 更新学习阶段
        record.learning_stage = SpacedRepetitionAlgorithm.calculate_learning_stage(
            record.correct_count, record.error_count
        )

        # 计算学习效率分数
        if record.total_attempts > 0:
            record.efficiency_score = (record.correct_count / record.total_attempts) * 100
        
        self.db.commit()
        self.db.refresh(record)
        
        return record
    
    def get_next_character_for_study(self, user_id: int) -> Optional[Character]:
        """
        获取下一个需要学习的汉字
        基于间隔重复算法和学习进度
        """
        # 1. 优先获取需要复习的汉字
        review_character = self._get_character_for_review(user_id)
        if review_character:
            return review_character
        
        # 2. 获取新的汉字学习
        new_character = self._get_new_character_for_learning(user_id)
        if new_character:
            return new_character
        
        # 3. 获取需要加强练习的汉字
        practice_character = self._get_character_for_practice(user_id)
        return practice_character
    
    def _get_character_for_review(self, user_id: int) -> Optional[Character]:
        """获取需要复习的汉字"""
        now = datetime.now()

        # 查找到了复习时间的汉字
        record = self.db.query(LearningRecord).join(Character).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.next_review <= now,
                LearningRecord.mastery_level.in_(['learning', 'reviewing', 'forgotten']),
                Character.is_active == True
            )
        ).order_by(LearningRecord.next_review.asc()).first()

        return record.character if record else None
    
    def _get_new_character_for_learning(self, user_id: int) -> Optional[Character]:
        """获取新的汉字进行学习"""
        # 获取用户已学习的汉字ID
        learned_ids = self.db.query(LearningRecord.character_id).filter(
            LearningRecord.user_id == user_id
        ).subquery()
        
        # 获取用户当前等级
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return None
        
        # 查找未学习的汉字，按使用频率排序
        character = self.db.query(Character).filter(
            and_(
                Character.is_active == True,
                Character.level <= user.current_level,
                ~Character.id.in_(learned_ids)
            )
        ).order_by(Character.frequency_rank.asc()).first()
        
        return character
    
    def _get_character_for_practice(self, user_id: int) -> Optional[Character]:
        """获取需要加强练习的汉字"""
        record = self.db.query(LearningRecord).join(Character).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.needs_practice == True,
                Character.is_active == True
            )
        ).order_by(LearningRecord.error_count.desc()).first()
        
        return record.character if record else None

    def get_adaptive_characters_for_session(self, user_id: int, count: int) -> List[Character]:
        """
        获取自适应学习会话的汉字列表
        确保返回不同的汉字
        """
        characters = []
        used_ids = set()

        # 1. 优先获取需要复习的汉字
        review_chars = self._get_characters_for_review(user_id, count)
        for char in review_chars:
            if char.id not in used_ids:
                characters.append(char)
                used_ids.add(char.id)
                if len(characters) >= count:
                    break

        # 2. 如果还需要更多汉字，获取新汉字
        if len(characters) < count:
            remaining = count - len(characters)
            new_chars = self._get_new_characters_for_learning(user_id, remaining, used_ids)
            characters.extend(new_chars)
            for char in new_chars:
                used_ids.add(char.id)

        # 3. 如果还不够，获取需要练习的汉字
        if len(characters) < count:
            remaining = count - len(characters)
            practice_chars = self._get_characters_for_practice_batch(user_id, remaining, used_ids)
            characters.extend(practice_chars)

        return characters

    def _get_characters_for_review(self, user_id: int, limit: int) -> List[Character]:
        """获取需要复习的汉字列表"""
        now = datetime.now()

        records = self.db.query(LearningRecord).join(Character).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.next_review <= now,
                LearningRecord.mastery_level.in_(['learning', 'reviewing', 'forgotten']),
                Character.is_active == True
            )
        ).order_by(LearningRecord.next_review.asc()).limit(limit).all()

        return [record.character for record in records]

    def _get_new_characters_for_learning(self, user_id: int, limit: int, exclude_ids: set = None) -> List[Character]:
        """获取新的汉字进行学习"""
        if exclude_ids is None:
            exclude_ids = set()

        # 获取用户已学习的汉字ID
        learned_ids = self.db.query(LearningRecord.character_id).filter(
            LearningRecord.user_id == user_id
        ).subquery()

        # 获取用户当前等级
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return []

        # 查找未学习的汉字，按使用频率排序
        query = self.db.query(Character).filter(
            and_(
                Character.is_active == True,
                Character.level <= user.current_level,
                ~Character.id.in_(learned_ids)
            )
        )

        if exclude_ids:
            query = query.filter(~Character.id.in_(exclude_ids))

        characters = query.order_by(Character.frequency_rank.asc()).limit(limit).all()

        return characters

    def get_characters_for_study(self, user_id: int, count: int = 10) -> List[Character]:
        """
        获取用于学习的汉字列表 - 新的优先级策略
        优先级：需要加强 > 需要复习 > 新汉字（按使用频率）
        """
        characters = []

        # 1. 优先获取需要加强的汉字 (forgotten)
        forgotten_chars = self._get_characters_by_mastery(user_id, 'forgotten', count)
        characters.extend(forgotten_chars)

        # 2. 获取需要复习的汉字 (reviewing)
        remaining = count - len(characters)
        if remaining > 0:
            review_chars = self._get_characters_by_mastery(user_id, 'reviewing', remaining)
            characters.extend(review_chars)

        # 3. 补充新汉字，按使用频率从简单到难
        remaining = count - len(characters)
        if remaining > 0:
            new_chars = self._get_new_characters_by_frequency(user_id, remaining)
            characters.extend(new_chars)

        return characters[:count]

    def _get_characters_by_mastery(self, user_id: int, mastery_level: str, limit: int) -> List[Character]:
        """根据掌握程度获取汉字"""
        records = self.db.query(LearningRecord).join(Character).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.mastery_level == mastery_level,
                Character.is_active == True
            )
        ).order_by(LearningRecord.last_studied.asc()).limit(limit).all()

        return [record.character for record in records]

    def _get_new_characters_by_frequency(self, user_id: int, limit: int) -> List[Character]:
        """获取新汉字，优先一级汉字，按使用频率排序"""
        # 获取已学习的汉字ID
        learned_ids = self.db.query(LearningRecord.character_id).filter(
            LearningRecord.user_id == user_id
        ).subquery()

        # 优先获取一级汉字（最基础的汉字）
        characters = self.db.query(Character).filter(
            and_(
                Character.is_active == True,
                Character.level == 1,  # 优先一级汉字
                ~Character.id.in_(learned_ids)
            )
        ).order_by(Character.frequency_rank.asc()).limit(limit).all()

        # 如果一级汉字不够，再补充其他等级的汉字
        if len(characters) < limit:
            remaining = limit - len(characters)
            additional_chars = self.db.query(Character).filter(
                and_(
                    Character.is_active == True,
                    Character.level > 1,  # 其他等级
                    ~Character.id.in_(learned_ids)
                )
            ).order_by(Character.level.asc(), Character.frequency_rank.asc()).limit(remaining).all()
            characters.extend(additional_chars)

        return characters

    def _get_characters_for_practice_batch(self, user_id: int, limit: int, exclude_ids: set = None) -> List[Character]:
        """获取需要加强练习的汉字列表"""
        if exclude_ids is None:
            exclude_ids = set()

        query = self.db.query(LearningRecord).join(Character).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.needs_practice == True,
                Character.is_active == True
            )
        )

        if exclude_ids:
            query = query.filter(~Character.id.in_(exclude_ids))

        records = query.order_by(LearningRecord.error_count.desc()).limit(limit).all()

        return [record.character for record in records]

    def get_user_learning_progress(self, user_id: int) -> Dict[str, Any]:
        """获取用户学习进度"""
        # 总学习记录（已学过的汉字数量）
        total_studied = self.db.query(LearningRecord).filter(
            LearningRecord.user_id == user_id
        ).count()

        # 各掌握程度的汉字数量
        mastery_stats = self.db.query(
            LearningRecord.mastery_level,
            func.count(LearningRecord.id)
        ).filter(
            LearningRecord.user_id == user_id
        ).group_by(LearningRecord.mastery_level).all()

        mastery_dict = {level: count for level, count in mastery_stats}
        
        # 需要复习的汉字数量
        now = datetime.now()
        review_count = self.db.query(LearningRecord).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.next_review <= now,
                LearningRecord.mastery_level.in_(['learning', 'reviewing', 'forgotten'])
            )
        ).count()
        
        # 学习效率
        avg_efficiency = self.db.query(
            func.avg(LearningRecord.efficiency_score)
        ).filter(LearningRecord.user_id == user_id).scalar() or 0
        
        return {
            "total_characters_studied": total_studied,
            "mastery_levels": {
                # 按照新的4项统计要求重新排列
                "studied": total_studied,  # 已学过（总学习过的汉字数量）
                "mastered": mastery_dict.get('mastered', 0),  # 已学会
                "reviewing": mastery_dict.get('reviewing', 0),  # 复习中
                "forgotten": mastery_dict.get('forgotten', 0)  # 需加强
                # 删除 "learning" 项，不再显示"学习中"分类
            },
            "characters_for_review": review_count,
            "average_efficiency": round(avg_efficiency, 2)
        }
    
    def get_study_recommendations(self, user_id: int) -> List[str]:
        """获取学习建议"""
        recommendations = []
        
        progress = self.get_user_learning_progress(user_id)
        
        # 基于学习进度给出建议
        if progress["characters_for_review"] > 10:
            recommendations.append("您有较多汉字需要复习，建议优先复习已学汉字")
        
        if progress["mastery_levels"]["forgotten"] > 5:
            recommendations.append("有一些汉字需要重新学习，建议加强练习")
        
        if progress["average_efficiency"] < 60:
            recommendations.append("学习效率偏低，建议放慢学习节奏，加强基础练习")
        elif progress["average_efficiency"] > 85:
            recommendations.append("学习效果很好！可以尝试学习更高难度的汉字")
        
        if not recommendations:
            recommendations.append("继续保持良好的学习习惯！")
        
        return recommendations
    
    def create_study_session(self, user_id: int) -> Dict[str, Any]:
        """创建学习会话"""
        character = self.get_next_character_for_study(user_id)
        
        if not character:
            return {
                "message": "恭喜！您已经完成了当前等级的所有汉字学习",
                "character": None
            }
        
        # 获取相关句子
        from .character_service import CharacterService
        char_service = CharacterService(self.db)
        sentences = char_service.get_character_sentences(character.id, limit=3)
        
        return {
            "character": {
                "id": character.id,
                "character": character.character,
                "pinyin": character.pinyin,
                "meaning": character.meaning,
                "difficulty": character.difficulty,
                "sentences": [s.content for s in sentences]
            },
            "progress": self.get_user_learning_progress(user_id),
            "recommendations": self.get_study_recommendations(user_id)
        }

    def _get_character_difficulty(self, character_id: int) -> int:
        """获取汉字难度"""
        character = self.db.query(Character).filter(Character.id == character_id).first()
        if character:
            return character.difficulty
        return 5  # 默认难度

    def _get_characters_for_review(self, user_id: int, limit: int = 10) -> List[Character]:
        """获取需要复习的汉字列表"""
        now = datetime.now()

        records = self.db.query(LearningRecord).join(Character).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.next_review <= now,
                LearningRecord.mastery_level.in_(['learning', 'reviewing', 'forgotten']),
                Character.is_active == True
            )
        ).order_by(LearningRecord.next_review.asc()).limit(limit).all()

        return [record.character for record in records]

    def get_characters_for_review_with_priority(self, user_id: int, limit: int = 10) -> List[Character]:
        """
        按照优先级策略获取复习汉字

        优先级策略：
        1. 第一优先级：从"复习中"(mastery_level = 'reviewing')列表随机抽取汉字
        2. 第二优先级：如果复习中汉字不够，从"需加强"(mastery_level = 'forgotten')列表补充
        3. 第三优先级：如果前两个列表都不够，从一级汉字中补充（排除已学过的汉字）
        """
        characters = []
        used_ids = set()

        # 第一优先级：复习中的汉字
        reviewing_chars = self.db.query(Character).join(LearningRecord).filter(
            and_(
                LearningRecord.user_id == user_id,
                LearningRecord.mastery_level == 'reviewing',
                Character.is_active == True
            )
        ).order_by(LearningRecord.next_review.asc()).all()

        # 随机抽取复习中的汉字
        import random
        if reviewing_chars:
            random.shuffle(reviewing_chars)
            for char in reviewing_chars[:limit]:
                characters.append(char)
                used_ids.add(char.id)

        # 第二优先级：需加强的汉字
        if len(characters) < limit:
            remaining = limit - len(characters)
            forgotten_chars = self.db.query(Character).join(LearningRecord).filter(
                and_(
                    LearningRecord.user_id == user_id,
                    LearningRecord.mastery_level == 'forgotten',
                    Character.is_active == True,
                    ~Character.id.in_(used_ids) if used_ids else True
                )
            ).order_by(LearningRecord.next_review.asc()).limit(remaining).all()

            characters.extend(forgotten_chars)
            for char in forgotten_chars:
                used_ids.add(char.id)

        # 第三优先级：一级汉字补充（排除已学过的）
        if len(characters) < limit:
            remaining = limit - len(characters)

            # 获取用户已学过的汉字ID
            learned_ids = self.db.query(LearningRecord.character_id).filter(
                LearningRecord.user_id == user_id
            ).subquery()

            # 获取一级汉字，排除已学过的
            level1_chars = self.db.query(Character).filter(
                and_(
                    Character.is_active == True,
                    Character.level == 1,
                    ~Character.id.in_(learned_ids),
                    ~Character.id.in_(used_ids) if used_ids else True
                )
            ).order_by(Character.frequency_rank.asc()).limit(remaining).all()

            characters.extend(level1_chars)

        return characters

    def get_learning_analytics(self, user_id: int) -> Dict[str, Any]:
        """获取学习分析数据"""
        records = self.db.query(LearningRecord).filter(
            LearningRecord.user_id == user_id
        ).all()

        if not records:
            return {"message": "暂无学习数据"}

        # 计算各种统计指标
        total_chars = len(records)
        avg_efficiency = sum(r.efficiency_score for r in records) / total_chars
        avg_response_time = sum(r.avg_response_time or 0 for r in records) / total_chars

        # 难度分布
        difficulty_stats = {}
        for record in records:
            char = record.character
            if char:
                difficulty = char.difficulty
                if difficulty not in difficulty_stats:
                    difficulty_stats[difficulty] = {"total": 0, "mastered": 0}
                difficulty_stats[difficulty]["total"] += 1
                if record.mastery_level == "mastered":
                    difficulty_stats[difficulty]["mastered"] += 1

        return {
            "total_characters": total_chars,
            "average_efficiency": round(avg_efficiency, 2),
            "average_response_time": round(avg_response_time, 2),
            "difficulty_distribution": difficulty_stats,
            "learning_trends": self._calculate_learning_trends(records)
        }

    def _calculate_learning_trends(self, records: List[LearningRecord]) -> Dict[str, Any]:
        """计算学习趋势"""
        # 按创建时间排序
        sorted_records = sorted(records, key=lambda x: x.created_at)

        # 计算每周的学习进展
        weekly_progress = {}
        for record in sorted_records:
            week = record.created_at.strftime("%Y-W%U")
            if week not in weekly_progress:
                weekly_progress[week] = {"new_chars": 0, "mastered": 0}

            weekly_progress[week]["new_chars"] += 1
            if record.mastery_level == "mastered":
                weekly_progress[week]["mastered"] += 1

        return {
            "weekly_progress": weekly_progress,
            "improvement_rate": self._calculate_improvement_rate(sorted_records)
        }

    def _calculate_improvement_rate(self, records: List[LearningRecord]) -> float:
        """计算学习改进率"""
        if len(records) < 10:
            return 0.0

        # 比较前半部分和后半部分的平均效率
        mid_point = len(records) // 2
        early_efficiency = sum(r.efficiency_score for r in records[:mid_point]) / mid_point
        recent_efficiency = sum(r.efficiency_score for r in records[mid_point:]) / (len(records) - mid_point)

        return round(((recent_efficiency - early_efficiency) / early_efficiency) * 100, 2)
