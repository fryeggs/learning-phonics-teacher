#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复用户进度数据
根据学习记录更新用户统计信息
"""

import sys
import os
from datetime import datetime, timedelta

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import SessionLocal
from app.models.user import User
from app.models.learning_record import LearningRecord
from sqlalchemy import func, and_

def update_user_progress():
    """更新所有用户的进度数据"""
    print("🔄 开始更新用户进度数据...")
    
    db = SessionLocal()
    try:
        users = db.query(User).all()
        
        for user in users:
            print(f"\n更新用户: {user.username}")
            
            # 获取用户的学习记录
            learning_records = db.query(LearningRecord).filter(
                LearningRecord.user_id == user.id
            ).all()
            
            if not learning_records:
                print(f"  用户 {user.username} 没有学习记录")
                continue
            
            # 计算已掌握汉字数（mastered状态的汉字）
            mastered_count = db.query(LearningRecord).filter(
                and_(
                    LearningRecord.user_id == user.id,
                    LearningRecord.mastery_level == 'mastered'
                )
            ).count()
            
            # 计算学习天数（有学习记录的不同日期数）
            study_dates = set()
            for record in learning_records:
                if record.last_studied:
                    study_dates.add(record.last_studied.date())
            study_days = len(study_dates)
            
            # 计算连续学习天数
            streak_days = calculate_streak_days(learning_records)
            
            # 计算总积分（简单算法：每个掌握的汉字10分，每次正确答题1分）
            total_points = mastered_count * 10
            for record in learning_records:
                total_points += record.correct_count
            
            # 计算总学习时间（估算：每个学习记录平均2分钟）
            total_study_time = len(learning_records) * 2
            
            # 更新用户数据
            user.total_learned = mastered_count
            user.study_days = study_days
            user.streak_days = streak_days
            user.total_points = total_points
            user.total_study_time = total_study_time
            
            print(f"  已掌握汉字: {mastered_count}")
            print(f"  学习天数: {study_days}")
            print(f"  连续天数: {streak_days}")
            print(f"  总积分: {total_points}")
            print(f"  总学习时间: {total_study_time}分钟")
        
        db.commit()
        print("\n✅ 用户进度数据更新完成！")
        
    except Exception as e:
        print(f"❌ 更新失败: {e}")
        db.rollback()
        import traceback
        traceback.print_exc()
    finally:
        db.close()

def calculate_streak_days(learning_records):
    """计算连续学习天数"""
    if not learning_records:
        return 0
    
    # 获取所有学习日期
    study_dates = set()
    for record in learning_records:
        if record.last_studied:
            study_dates.add(record.last_studied.date())
    
    if not study_dates:
        return 0
    
    # 按日期排序
    sorted_dates = sorted(study_dates, reverse=True)
    
    # 计算从今天开始的连续天数
    today = datetime.now().date()
    streak = 0
    
    for i, date in enumerate(sorted_dates):
        expected_date = today - timedelta(days=i)
        if date == expected_date:
            streak += 1
        else:
            break
    
    return streak

def create_sample_learning_records():
    """为测试用户创建一些示例学习记录"""
    print("\n📝 为测试用户创建示例学习记录...")
    
    db = SessionLocal()
    try:
        # 找到没有学习记录的用户
        users_without_records = []
        users = db.query(User).all()
        
        for user in users:
            record_count = db.query(LearningRecord).filter(
                LearningRecord.user_id == user.id
            ).count()
            if record_count == 0:
                users_without_records.append(user)
        
        if not users_without_records:
            print("  所有用户都有学习记录")
            return
        
        # 获取前20个汉字作为示例
        from app.models.character import Character
        sample_chars = db.query(Character).filter(
            Character.level == 1
        ).limit(20).all()
        
        for user in users_without_records:
            print(f"  为用户 {user.username} 创建示例记录...")
            
            # 创建10个学习记录
            for i, char in enumerate(sample_chars[:10]):
                record = LearningRecord(
                    user_id=user.id,
                    character_id=char.id,
                    correct_count=2 + i % 3,  # 2-4次正确
                    total_attempts=3 + i % 3,  # 3-5次尝试
                    error_count=1 if i % 3 == 0 else 0,
                    mastery_level='mastered' if i < 5 else 'learning',
                    learning_stage=3 if i < 5 else 2,
                    last_studied=datetime.now() - timedelta(days=i % 7),
                    last_correct=datetime.now() - timedelta(days=i % 7),
                    efficiency_score=80 + i % 20,
                    avg_response_time=2.0 + (i % 5) * 0.5
                )
                db.add(record)
            
            db.commit()
            print(f"    创建了10个学习记录")
        
        print("✅ 示例学习记录创建完成")
        
    except Exception as e:
        print(f"❌ 创建示例记录失败: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 开始修复用户进度数据...")
    
    try:
        # 为没有学习记录的用户创建示例记录
        create_sample_learning_records()
        
        # 更新所有用户的进度数据
        update_user_progress()
        
        print("\n✅ 用户进度修复完成！")
        
    except Exception as e:
        print(f"💥 修复过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
