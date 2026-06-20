# -*- coding: utf-8 -*-
"""
汉字数据导入工具
从通用规范汉字表导入汉字数据到数据库
"""

import requests
import json
import os
from sqlalchemy.orm import Session
from ..models.database import SessionLocal
from ..models.character import Character

class CharacterDataImporter:
    """
    汉字数据导入器
    负责从GitHub获取通用规范汉字表数据并导入到数据库
    """
    
    def __init__(self):
        self.db = SessionLocal()
        # GitHub上的通用规范汉字表数据源
        self.data_url = "https://raw.githubusercontent.com/jaywcjlove/table-of-general-standard-chinese-characters/main/data/characters.json"
        self.backup_data_file = "characters_backup.json"
    
    def download_character_data(self):
        """
        从GitHub下载汉字数据
        如果网络失败，使用本地备份数据
        """
        try:
            print("📡 正在从GitHub下载汉字数据...")
            response = requests.get(self.data_url, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            print(f"✅ 成功下载 {len(data)} 个汉字数据")
            
            # 保存备份数据
            with open(self.backup_data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return data
            
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            print("🔄 尝试使用本地备份数据...")
            return self.load_backup_data()
    
    def load_backup_data(self):
        """
        加载本地备份数据
        """
        try:
            if os.path.exists(self.backup_data_file):
                with open(self.backup_data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                print(f"✅ 成功加载本地备份数据 {len(data)} 个汉字")
                return data
            else:
                print("❌ 本地备份数据不存在")
                return self.create_sample_data()
        except Exception as e:
            print(f"❌ 加载备份数据失败: {e}")
            return self.create_sample_data()
    
    def create_sample_data(self):
        """
        创建示例数据（用于测试）
        """
        print("🔧 创建示例汉字数据...")
        sample_data = [
            {
                "character": "你",
                "pinyin": "nǐ",
                "frequency_rank": 10,
                "level": 1,
                "stroke_count": 7,
                "radical": "亻",
                "meaning": "人称代词，指对方"
            },
            {
                "character": "好",
                "pinyin": "hǎo",
                "frequency_rank": 15,
                "level": 1,
                "stroke_count": 6,
                "radical": "女",
                "meaning": "优良的，令人满意的"
            },
            {
                "character": "我",
                "pinyin": "wǒ",
                "frequency_rank": 5,
                "level": 1,
                "stroke_count": 7,
                "radical": "戈",
                "meaning": "人称代词，指自己"
            },
            {
                "character": "是",
                "pinyin": "shì",
                "frequency_rank": 3,
                "level": 1,
                "stroke_count": 9,
                "radical": "日",
                "meaning": "表示肯定判断"
            },
            {
                "character": "的",
                "pinyin": "de",
                "frequency_rank": 1,
                "level": 1,
                "stroke_count": 8,
                "radical": "白",
                "meaning": "结构助词"
            }
        ]
        return sample_data
    
    def import_characters(self, data):
        """
        将汉字数据导入数据库
        """
        try:
            print("📥 开始导入汉字数据到数据库...")
            imported_count = 0

            for char_data in data:
                # 处理不同的数据格式
                if isinstance(char_data, str):
                    # 如果是字符串，创建基本的字符数据
                    char_info = {
                        'character': char_data,
                        'pinyin': '',
                        'frequency_rank': 9999,
                        'level': 1
                    }
                else:
                    char_info = char_data

                # 检查汉字是否已存在
                existing = self.db.query(Character).filter(
                    Character.character == char_info.get('character')
                ).first()

                if existing:
                    print(f"⚠️ 汉字 '{char_info.get('character')}' 已存在，跳过")
                    continue
                
                # 创建新的汉字记录
                character = Character(
                    character=char_info.get('character'),
                    pinyin=char_info.get('pinyin', ''),
                    frequency_rank=char_info.get('frequency_rank', 9999),
                    level=char_info.get('level', 1),
                    stroke_count=char_info.get('stroke_count'),
                    radical=char_info.get('radical'),
                    radical_strokes=char_info.get('radical_strokes'),
                    structure=char_info.get('structure'),
                    meaning=char_info.get('meaning', ''),
                    common_words=json.dumps(char_info.get('common_words', []), ensure_ascii=False),
                    is_common=char_info.get('level', 1) <= 2,  # 一级二级字为常用字
                    difficulty=self.calculate_difficulty(char_info),
                    memory_tip=char_info.get('memory_tip', '')
                )
                
                self.db.add(character)
                imported_count += 1
                
                # 每100个字符提交一次
                if imported_count % 100 == 0:
                    self.db.commit()
                    print(f"📝 已导入 {imported_count} 个汉字...")
            
            # 最终提交
            self.db.commit()
            print(f"✅ 汉字数据导入完成！总计导入 {imported_count} 个汉字")
            
        except Exception as e:
            print(f"❌ 导入失败: {e}")
            self.db.rollback()
            raise
    
    def calculate_difficulty(self, char_data):
        """
        根据汉字属性计算学习难度
        """
        difficulty = 5  # 基础难度
        
        # 根据笔画数调整难度
        stroke_count = char_data.get('stroke_count', 10)
        if stroke_count <= 5:
            difficulty -= 1
        elif stroke_count >= 15:
            difficulty += 2
        elif stroke_count >= 10:
            difficulty += 1
        
        # 根据使用频率调整难度
        freq_rank = char_data.get('frequency_rank', 9999)
        if freq_rank <= 100:
            difficulty -= 2
        elif freq_rank <= 500:
            difficulty -= 1
        elif freq_rank >= 3000:
            difficulty += 1
        
        # 根据等级调整难度
        level = char_data.get('level', 1)
        if level == 1:
            difficulty -= 1
        elif level == 3:
            difficulty += 1
        
        # 确保难度在1-10范围内
        return max(1, min(10, difficulty))
    
    def run_import(self):
        """
        执行完整的导入流程
        """
        try:
            # 下载数据
            data = self.download_character_data()
            
            if not data:
                print("❌ 无法获取汉字数据")
                return False
            
            # 导入数据
            self.import_characters(data)
            return True
            
        except Exception as e:
            print(f"❌ 导入流程失败: {e}")
            return False
        finally:
            self.db.close()

def main():
    """
    主函数，用于直接运行导入脚本
    """
    importer = CharacterDataImporter()
    success = importer.run_import()
    
    if success:
        print("🎉 汉字数据导入成功！")
    else:
        print("💥 汉字数据导入失败！")

if __name__ == "__main__":
    main()
