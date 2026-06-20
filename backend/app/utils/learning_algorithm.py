# -*- coding: utf-8 -*-
"""
学习算法工具
实现间隔重复算法和"熟字带生字"策略
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import random
import math

class SpacedRepetitionAlgorithm:
    """
    间隔重复算法（SRS - Spaced Repetition System）
    基于艾宾浩斯遗忘曲线优化学习效果
    """
    
    # 学习阶段对应的间隔天数
    INTERVALS = {
        1: 1,     # 第一次复习：1天后
        2: 3,     # 第二次复习：3天后
        3: 7,     # 第三次复习：7天后
        4: 15,    # 第四次复习：15天后
        5: 30,    # 第五次复习：30天后
        6: 60     # 长期记忆：60天后
    }
    
    @classmethod
    def calculate_next_review(cls, learning_stage: int, is_correct: bool, difficulty: int = 5) -> datetime:
        """
        计算下次复习时间

        Args:
            learning_stage: 当前学习阶段
            is_correct: 本次是否正确
            difficulty: 汉字难度（1-10）

        Returns:
            下次复习的时间
        """
        # 确保learning_stage不为None，默认为1
        if learning_stage is None:
            learning_stage = 1

        if not is_correct:
            # 答错了，重新开始
            next_stage = 1
        else:
            # 答对了，进入下一阶段
            next_stage = min(learning_stage + 1, 6)
        
        # 根据难度调整间隔
        base_interval = cls.INTERVALS.get(next_stage, 60)
        
        # 难度调整因子：难度越高，间隔越短
        difficulty_factor = 1.0 - (difficulty - 5) * 0.1
        difficulty_factor = max(0.5, min(1.5, difficulty_factor))
        
        adjusted_interval = int(base_interval * difficulty_factor)
        
        return datetime.now() + timedelta(days=adjusted_interval)
    
    @classmethod
    def calculate_learning_stage(cls, correct_count: int, error_count: int) -> int:
        """
        根据学习表现计算学习阶段
        
        Args:
            correct_count: 连续正确次数
            error_count: 错误次数
            
        Returns:
            学习阶段（1-6）
        """
        if error_count > correct_count * 2:
            # 错误太多，回到初级阶段
            return 1
        elif correct_count >= 5:
            # 表现优秀，进入高级阶段
            return min(6, correct_count)
        else:
            # 正常进展
            return min(6, correct_count + 1)
    
    @classmethod
    def calculate_mastery_level(cls, last_choice: str, consecutive_wrong: int = 0) -> str:
        """
        根据用户最后一次选择和连续错误次数计算掌握程度

        Args:
            last_choice: 用户最后一次的选择 ('recognize', 'impression', 'unknown')
            consecutive_wrong: 连续错误次数（仅对复习中的字有效）

        Returns:
            掌握程度：'new', 'learning', 'reviewing', 'mastered', 'forgotten'
        """
        if last_choice == 'recognize':
            return 'mastered'  # 认识 → 已学会
        elif last_choice == 'impression':
            return 'reviewing'  # 有印象 → 需要复习
        elif last_choice == 'unknown':
            return 'forgotten'  # 完全不认识 → 需要加强
        else:
            return 'new'  # 默认为新字

class FamiliarCharacterStrategy:
    """
    "熟字带生字"学习策略
    用已掌握的汉字组成句子，带动学习新汉字
    """
    
    @classmethod
    def generate_learning_sentence(
        cls, 
        target_character: str,
        familiar_characters: List[str],
        sentence_templates: List[str] = None
    ) -> Optional[str]:
        """
        生成学习句子
        
        Args:
            target_character: 目标学习汉字
            familiar_characters: 已掌握的汉字列表
            sentence_templates: 句子模板
            
        Returns:
            包含目标汉字的学习句子
        """
        if not sentence_templates:
            sentence_templates = cls._get_default_templates()
        
        # 筛选包含目标汉字的模板
        suitable_templates = [
            template for template in sentence_templates 
            if target_character in template
        ]
        
        if not suitable_templates:
            # 如果没有合适的模板，生成简单句子
            return cls._generate_simple_sentence(target_character, familiar_characters)
        
        # 随机选择一个模板
        template = random.choice(suitable_templates)
        
        # 检查模板中的其他汉字是否都是熟字
        template_chars = set(template) - {target_character}
        unfamiliar_chars = template_chars - set(familiar_characters)
        
        # 如果有太多生字，选择更简单的模板
        if len(unfamiliar_chars) > 2:
            return cls._generate_simple_sentence(target_character, familiar_characters)
        
        return template
    
    @classmethod
    def _get_default_templates(cls) -> List[str]:
        """获取默认句子模板"""
        return [
            "我爱你",
            "你好吗",
            "这是什么",
            "我不知道",
            "你在哪里",
            "我要回家",
            "今天很好",
            "明天见面",
            "我们一起",
            "他很高兴",
            "她在学习",
            "大家都来",
            "小朋友们",
            "老师说话",
            "爸爸妈妈",
            "哥哥姐姐",
            "弟弟妹妹",
            "爷爷奶奶",
            "叔叔阿姨",
            "同学朋友"
        ]
    
    @classmethod
    def _generate_simple_sentence(cls, target_character: str, familiar_characters: List[str]) -> str:
        """生成简单句子"""
        # 选择一些常用的熟字
        common_chars = ['我', '你', '他', '她', '的', '是', '在', '有', '不', '了']
        available_chars = [char for char in common_chars if char in familiar_characters]
        
        if not available_chars:
            # 如果没有熟字，返回单字练习
            return target_character
        
        # 生成简单的句子结构
        patterns = [
            f"我{target_character}",
            f"你{target_character}",
            f"{target_character}是",
            f"这{target_character}",
            f"有{target_character}",
            f"{target_character}了"
        ]
        
        # 筛选可用的模式
        usable_patterns = []
        for pattern in patterns:
            pattern_chars = set(pattern) - {target_character}
            if pattern_chars.issubset(set(familiar_characters)):
                usable_patterns.append(pattern)
        
        if usable_patterns:
            return random.choice(usable_patterns)
        else:
            return target_character

class LearningDifficultyCalculator:
    """
    学习难度计算器
    根据多个因素计算汉字学习难度
    """
    
    @classmethod
    def calculate_difficulty(
        cls,
        stroke_count: int = 10,
        frequency_rank: int = 1000,
        radical_complexity: int = 5,
        structure_complexity: int = 5,
        user_level: int = 1
    ) -> int:
        """
        计算汉字学习难度
        
        Args:
            stroke_count: 笔画数
            frequency_rank: 使用频率排名
            radical_complexity: 部首复杂度
            structure_complexity: 结构复杂度
            user_level: 用户等级
            
        Returns:
            难度分数（1-10）
        """
        difficulty = 5  # 基础难度
        
        # 笔画数影响
        if stroke_count <= 5:
            difficulty -= 1
        elif stroke_count <= 10:
            difficulty += 0
        elif stroke_count <= 15:
            difficulty += 1
        else:
            difficulty += 2
        
        # 使用频率影响
        if frequency_rank <= 100:
            difficulty -= 2
        elif frequency_rank <= 500:
            difficulty -= 1
        elif frequency_rank <= 1000:
            difficulty += 0
        elif frequency_rank <= 3000:
            difficulty += 1
        else:
            difficulty += 2
        
        # 部首复杂度影响
        difficulty += (radical_complexity - 5) * 0.5
        
        # 结构复杂度影响
        difficulty += (structure_complexity - 5) * 0.3
        
        # 用户等级调整
        if user_level >= 3:
            difficulty -= 1
        elif user_level == 1:
            difficulty += 1
        
        # 确保难度在1-10范围内
        return max(1, min(10, int(round(difficulty))))
    
    @classmethod
    def adjust_difficulty_by_performance(
        cls,
        current_difficulty: int,
        accuracy_rate: float,
        avg_response_time: float
    ) -> int:
        """
        根据学习表现调整难度
        
        Args:
            current_difficulty: 当前难度
            accuracy_rate: 正确率（0-1）
            avg_response_time: 平均反应时间（秒）
            
        Returns:
            调整后的难度
        """
        adjustment = 0
        
        # 根据正确率调整
        if accuracy_rate >= 0.9:
            adjustment -= 1
        elif accuracy_rate >= 0.7:
            adjustment += 0
        elif accuracy_rate >= 0.5:
            adjustment += 1
        else:
            adjustment += 2
        
        # 根据反应时间调整
        if avg_response_time <= 3:
            adjustment -= 0.5
        elif avg_response_time <= 6:
            adjustment += 0
        else:
            adjustment += 0.5
        
        new_difficulty = current_difficulty + adjustment
        return max(1, min(10, int(round(new_difficulty))))
