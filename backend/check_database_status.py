#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查数据库状态脚本
分析汉字数据分布和用户进度问题
"""

import sys
import os

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import SessionLocal
from app.models.character import Character
from app.models.user import User
from app.models.learning_record import LearningRecord
from sqlalchemy import func

def check_character_distribution():
    """检查汉字等级分布"""
    print("📊 检查汉字数据分布...")
    
    db = SessionLocal()
    try:
        # 总汉字数
        total_chars = db.query(Character).count()
        print(f"总汉字数: {total_chars}")
        
        # 按等级分布
        level_stats = db.query(
            Character.level,
            func.count(Character.id)
        ).group_by(Character.level).all()
        
        print("\n等级分布:")
        for level, count in level_stats:
            print(f"  {level}级汉字: {count}个")
        
        # 激活状态
        active_chars = db.query(Character).filter(Character.is_active == True).count()
        inactive_chars = total_chars - active_chars
        print(f"\n激活状态:")
        print(f"  激活汉字: {active_chars}个")
        print(f"  未激活汉字: {inactive_chars}个")
        
        # 检查具体的二三级汉字
        level2_chars = db.query(Character).filter(Character.level == 2).limit(5).all()
        level3_chars = db.query(Character).filter(Character.level == 3).limit(5).all()
        
        print(f"\n二级汉字示例:")
        for char in level2_chars:
            print(f"  {char.character} - {char.pinyin} - {char.meaning}")
        
        print(f"\n三级汉字示例:")
        for char in level3_chars:
            print(f"  {char.character} - {char.pinyin} - {char.meaning}")
            
    finally:
        db.close()

def check_user_data():
    """检查用户数据"""
    print("\n👤 检查用户数据...")
    
    db = SessionLocal()
    try:
        users = db.query(User).all()
        print(f"用户总数: {len(users)}")
        
        for user in users:
            print(f"\n用户: {user.username}")
            print(f"  当前等级: {user.current_level}")
            print(f"  已学会汉字: {user.total_learned}")
            print(f"  学习天数: {user.study_days}")
            print(f"  连续天数: {user.streak_days}")
            print(f"  总积分: {user.total_points}")
            
            # 检查学习记录
            learning_records = db.query(LearningRecord).filter(
                LearningRecord.user_id == user.id
            ).count()
            print(f"  学习记录数: {learning_records}")
            
            # 检查掌握程度分布
            mastery_stats = db.query(
                LearningRecord.mastery_level,
                func.count(LearningRecord.id)
            ).filter(
                LearningRecord.user_id == user.id
            ).group_by(LearningRecord.mastery_level).all()
            
            print(f"  掌握程度分布:")
            for level, count in mastery_stats:
                print(f"    {level}: {count}个")
                
    finally:
        db.close()

def check_api_data():
    """检查API相关数据"""
    print("\n🔌 检查API数据...")
    
    db = SessionLocal()
    try:
        # 检查可推荐的汉字
        available_chars = db.query(Character).filter(
            Character.is_active == True
        ).count()
        print(f"可用汉字总数: {available_chars}")
        
        # 检查各等级可用汉字
        for level in [1, 2, 3]:
            level_count = db.query(Character).filter(
                Character.level == level,
                Character.is_active == True
            ).count()
            print(f"  {level}级可用汉字: {level_count}个")
            
    finally:
        db.close()

if __name__ == "__main__":
    print("🔍 开始检查数据库状态...")
    
    try:
        check_character_distribution()
        check_user_data()
        check_api_data()
        
        print("\n✅ 数据库状态检查完成！")
        
    except Exception as e:
        print(f"❌ 检查过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
