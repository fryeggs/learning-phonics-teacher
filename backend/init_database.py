#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库初始化脚本
创建数据库表并导入初始数据
"""

import sys
import os

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import create_tables, drop_tables
from app.utils.data_importer import CharacterDataImporter

def init_database(reset=False):
    """
    初始化数据库
    
    Args:
        reset (bool): 是否重置数据库（删除现有数据）
    """
    print("🚀 开始初始化汉字学习数据库...")
    
    try:
        if reset:
            print("⚠️ 重置模式：将删除现有数据库表")
            response = input("确认要删除所有数据吗？(y/N): ")
            if response.lower() == 'y':
                drop_tables()
            else:
                print("❌ 操作已取消")
                return False
        
        # 创建数据库表
        print("📋 创建数据库表...")
        create_tables()
        
        # 导入汉字数据
        print("📚 导入汉字数据...")
        importer = CharacterDataImporter()
        success = importer.run_import()
        
        if success:
            print("✅ 数据库初始化完成！")
            print("📊 数据库统计:")
            
            # 显示数据库统计信息
            from app.models.database import SessionLocal
            from app.models.character import Character
            
            db = SessionLocal()
            try:
                total_chars = db.query(Character).count()
                level1_chars = db.query(Character).filter(Character.level == 1).count()
                level2_chars = db.query(Character).filter(Character.level == 2).count()
                level3_chars = db.query(Character).filter(Character.level == 3).count()
                
                print(f"   📝 总汉字数: {total_chars}")
                print(f"   🥇 一级汉字: {level1_chars}")
                print(f"   🥈 二级汉字: {level2_chars}")
                print(f"   🥉 三级汉字: {level3_chars}")
                
            finally:
                db.close()
            
            return True
        else:
            print("❌ 数据库初始化失败！")
            return False
            
    except Exception as e:
        print(f"💥 初始化过程中发生错误: {e}")
        return False

def create_sample_sentences():
    """
    创建示例句子数据
    """
    print("📝 创建示例句子...")
    
    from app.models.database import SessionLocal
    from app.models.character import Character
    from app.models.sentence import Sentence
    
    db = SessionLocal()
    try:
        # 获取一些常用汉字
        common_chars = db.query(Character).filter(
            Character.level == 1
        ).limit(10).all()
        
        if not common_chars:
            print("⚠️ 没有找到汉字数据，请先导入汉字")
            return
        
        # 创建示例句子
        sample_sentences = [
            {"content": "你好，我是小明。", "target_char": "你", "type": "daily"},
            {"content": "我很好，谢谢你。", "target_char": "好", "type": "daily"},
            {"content": "这是我的书。", "target_char": "是", "type": "daily"},
            {"content": "我的名字叫小红。", "target_char": "的", "type": "daily"},
            {"content": "今天天气很好。", "target_char": "天", "type": "daily"},
        ]
        
        for sentence_data in sample_sentences:
            # 查找目标汉字
            target_char = db.query(Character).filter(
                Character.character == sentence_data["target_char"]
            ).first()
            
            if target_char:
                # 检查句子是否已存在
                existing = db.query(Sentence).filter(
                    Sentence.content == sentence_data["content"]
                ).first()
                
                if not existing:
                    sentence = Sentence(
                        content=sentence_data["content"],
                        target_character_id=target_char.id,
                        sentence_type=sentence_data["type"],
                        length=len(sentence_data["content"]),
                        difficulty_level=1,
                        is_system=True
                    )
                    db.add(sentence)
        
        db.commit()
        sentence_count = db.query(Sentence).count()
        print(f"✅ 创建了示例句子，总计: {sentence_count} 个")
        
    except Exception as e:
        print(f"❌ 创建示例句子失败: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """
    主函数
    """
    import argparse
    
    parser = argparse.ArgumentParser(description='汉字学习数据库初始化工具')
    parser.add_argument('--reset', action='store_true', help='重置数据库（删除现有数据）')
    parser.add_argument('--sentences', action='store_true', help='创建示例句子')
    
    args = parser.parse_args()
    
    # 初始化数据库
    success = init_database(reset=args.reset)
    
    if success and args.sentences:
        create_sample_sentences()
    
    if success:
        print("\n🎉 数据库初始化完成！")
        print("💡 提示:")
        print("   - 可以启动API服务器: python app/main.py")
        print("   - 访问API文档: http://127.0.0.1:8000/docs")
    else:
        print("\n💥 数据库初始化失败！")
        sys.exit(1)

if __name__ == "__main__":
    main()
