# -*- coding: utf-8 -*-
"""
句子生成器
基于"熟字带生字"策略生成学习句子
"""

from typing import List, Dict, Any, Optional, Tuple
import random
import json
from sqlalchemy.orm import Session
from ..models.character import Character
from ..models.sentence import Sentence
from ..models.learning_record import LearningRecord

class SentenceGenerator:
    """
    智能句子生成器
    根据用户掌握的汉字生成合适的学习句子
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.sentence_patterns = self._load_sentence_patterns()
    
    def generate_learning_sentences(
        self,
        user_id: int,
        target_character_id: int,
        count: int = 3
    ) -> List[Dict[str, Any]]:
        """
        为特定汉字生成学习句子
        
        Args:
            user_id: 用户ID
            target_character_id: 目标汉字ID
            count: 生成句子数量
            
        Returns:
            生成的句子列表
        """
        # 获取目标汉字
        target_char = self.db.query(Character).filter(
            Character.id == target_character_id
        ).first()
        
        if not target_char:
            return []
        
        # 获取用户已掌握的汉字
        mastered_chars = self._get_user_mastered_characters(user_id)
        
        # 生成句子
        sentences = []
        for i in range(count):
            sentence = self._generate_single_sentence(
                target_char.character,
                mastered_chars,
                difficulty_level=i + 1
            )
            
            if sentence:
                sentences.append({
                    "content": sentence,
                    "target_character": target_char.character,
                    "difficulty_level": i + 1,
                    "pinyin": self._generate_sentence_pinyin(sentence),
                    "explanation": self._generate_explanation(sentence, target_char.character)
                })
        
        return sentences
    
    def _get_user_mastered_characters(self, user_id: int) -> List[str]:
        """获取用户已学会的汉字"""
        records = self.db.query(LearningRecord, Character).join(
            Character, LearningRecord.character_id == Character.id
        ).filter(
            LearningRecord.user_id == user_id,
            LearningRecord.mastery_level.in_(['mastered', 'reviewing'])
        ).all()
        
        return [char.character for _, char in records]
    
    def _generate_single_sentence(
        self,
        target_char: str,
        mastered_chars: List[str],
        difficulty_level: int = 1
    ) -> Optional[str]:
        """
        生成单个句子
        
        Args:
            target_char: 目标汉字
            mastered_chars: 已掌握汉字列表
            difficulty_level: 难度等级（1-3）
            
        Returns:
            生成的句子
        """
        # 根据难度等级选择不同的生成策略
        if difficulty_level == 1:
            return self._generate_simple_sentence(target_char, mastered_chars)
        elif difficulty_level == 2:
            return self._generate_medium_sentence(target_char, mastered_chars)
        else:
            return self._generate_complex_sentence(target_char, mastered_chars)
    
    def _generate_simple_sentence(self, target_char: str, mastered_chars: List[str]) -> str:
        """生成简单句子（2-4个字）"""
        # 获取汉字信息
        char_info = self.db.query(Character).filter(Character.character == target_char).first()

        # 根据汉字特点生成合适的句子
        if target_char in "一二三四五六七八九十":
            # 数字汉字
            sentences = [
                f"我有{target_char}个。",
                f"数到{target_char}。",
                f"第{target_char}个。"
            ]
        elif target_char in "人大小水火土木金":
            # 基础名词
            sentences = [
                f"这是{target_char}。",
                f"我看{target_char}。",
                f"有{target_char}。"
            ]
        elif target_char in "走跑看听说写读学":
            # 动词
            sentences = [
                f"我要{target_char}。",
                f"你{target_char}吗？",
                f"我们{target_char}。"
            ]
        elif target_char in "好坏大小高低":
            # 形容词
            sentences = [
                f"很{target_char}。",
                f"真{target_char}。",
                f"不{target_char}。"
            ]
        else:
            # 通用模式
            sentences = [
                f"我学{target_char}字。",
                f"这是{target_char}。",
                f"{target_char}很重要。",
                f"我认识{target_char}。"
            ]

        return random.choice(sentences)
    
    def _generate_medium_sentence(self, target_char: str, mastered_chars: List[str]) -> str:
        """生成中等句子（4-6个字）"""
        # 根据汉字特点生成中等复杂度的句子
        if target_char in "一二三四五六七八九十":
            sentences = [
                f"我买了{target_char}本书。",
                f"今天学{target_char}个字。",
                f"有{target_char}只小鸟。"
            ]
        elif target_char in "人大小水火土木金":
            sentences = [
                f"小{target_char}很可爱。",
                f"我喜欢{target_char}。",
                f"{target_char}在这里。"
            ]
        elif target_char in "走跑看听说写读学":
            sentences = [
                f"我每天都{target_char}。",
                f"妈妈教我{target_char}。",
                f"我们一起{target_char}。"
            ]
        else:
            sentences = [
                f"老师教我{target_char}字。",
                f"我会写{target_char}了。",
                f"{target_char}字很有用。",
                f"学会了{target_char}字。"
            ]

        return random.choice(sentences)
    
    def _generate_complex_sentence(self, target_char: str, mastered_chars: List[str]) -> str:
        """生成复杂句子（6-10个字）"""
        # 根据汉字特点生成复杂句子
        if target_char in "一二三四五六七八九十":
            sentences = [
                f"妈妈给我买了{target_char}本故事书。",
                f"今天我们班有{target_char}个同学来上课。",
                f"老师说要数到{target_char}才能下课。"
            ]
        elif target_char in "人大小水火土木金":
            sentences = [
                f"公园里有很多{target_char}在玩耍。",
                f"我和爸爸一起看{target_char}。",
                f"老师说{target_char}对我们很重要。"
            ]
        elif target_char in "走跑看听说写读学":
            sentences = [
                f"每天早上我都要{target_char}去学校。",
                f"老师教我们怎么{target_char}得更好。",
                f"同学们都在认真地{target_char}。"
            ]
        else:
            sentences = [
                f"老师说{target_char}字很重要要好好学。",
                f"我和同学一起学习{target_char}字。",
                f"爸爸妈妈都夸我{target_char}字写得好。",
                f"今天我学会了{target_char}字真开心。"
            ]

        return random.choice(sentences)
    
    def _generate_sentence_pinyin(self, sentence: str) -> str:
        """
        生成句子拼音
        这里简化处理，实际项目中可以集成拼音库
        """
        # 简化的拼音映射
        pinyin_map = {
            '我': 'wǒ', '你': 'nǐ', '他': 'tā', '她': 'tā', '的': 'de',
            '是': 'shì', '在': 'zài', '有': 'yǒu', '不': 'bù', '了': 'le',
            '要': 'yào', '吗': 'ma', '这': 'zhè', '那': 'nà', '一': 'yī',
            '大': 'dà', '小': 'xiǎo', '好': 'hǎo', '很': 'hěn', '都': 'dōu',
            '说': 'shuō', '来': 'lái', '去': 'qù', '看': 'kàn', '听': 'tīng',
            '今': 'jīn', '天': 'tiān', '明': 'míng', '老': 'lǎo', '师': 'shī',
            '同': 'tóng', '学': 'xué', '朋': 'péng', '友': 'yǒu', '家': 'jiā',
            '爸': 'bà', '妈': 'mā', '们': 'men', '什': 'shén', '么': 'me',
            '怎': 'zěn', '样': 'yàng', '吧': 'ba', '呢': 'ne', '啊': 'a'
        }
        
        pinyin_parts = []
        for char in sentence:
            if char in pinyin_map:
                pinyin_parts.append(pinyin_map[char])
            else:
                pinyin_parts.append(char)  # 未知字符保持原样
        
        return ' '.join(pinyin_parts)
    
    def _generate_explanation(self, sentence: str, target_char: str) -> str:
        """生成句子解释"""
        explanations = [
            f"这个句子帮助你学习'{target_char}'字的用法。",
            f"在这个句子中，'{target_char}'字的意思是...",
            f"通过这个句子，你可以更好地理解'{target_char}'字。",
            f"这是一个包含'{target_char}'字的常用句子。"
        ]
        
        return random.choice(explanations)
    
    def _load_sentence_patterns(self) -> Dict[str, List[str]]:
        """加载句子模式"""
        return {
            "simple": [
                "我{target}",
                "你{target}",
                "{target}了",
                "有{target}",
                "是{target}"
            ],
            "medium": [
                "我要{target}了",
                "你有{target}吗",
                "这是{target}的",
                "我们{target}吧"
            ],
            "complex": [
                "我和你一起{target}好吗",
                "老师说我们要{target}了",
                "大家一起来{target}怎么样"
            ]
        }
    
    def save_generated_sentences(
        self,
        sentences: List[Dict[str, Any]],
        target_character_id: int
    ) -> List[Sentence]:
        """
        保存生成的句子到数据库
        
        Args:
            sentences: 生成的句子列表
            target_character_id: 目标汉字ID
            
        Returns:
            保存的句子对象列表
        """
        saved_sentences = []
        
        for sentence_data in sentences:
            # 检查句子是否已存在
            existing = self.db.query(Sentence).filter(
                Sentence.content == sentence_data["content"],
                Sentence.target_character_id == target_character_id
            ).first()
            
            if not existing:
                sentence = Sentence(
                    content=sentence_data["content"],
                    target_character_id=target_character_id,
                    difficulty_level=sentence_data.get("difficulty_level", 1),
                    sentence_type="generated",
                    length=len(sentence_data["content"]),
                    pinyin=sentence_data.get("pinyin"),
                    meaning=sentence_data.get("explanation"),
                    is_system=False,
                    source="ai_generated"
                )
                
                self.db.add(sentence)
                saved_sentences.append(sentence)
        
        self.db.commit()
        return saved_sentences
