#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建示例学习数据脚本
为测试用户创建一些学习记录，以便测试学习进度和统计功能
"""

import sys
import os
from datetime import datetime, timedelta
import random

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import SessionLocal
from app.models.user import User
from app.models.character import Character
from app.models.learning_record import LearningRecord

def create_sample_learning_data():
    """为测试用户创建示例学习数据"""
    db = SessionLocal()
    
    try:
        # 获取测试用户
        user = db.query(User).filter(User.username == "xiaoming").first()
        if not user:
            print("❌ 未找到测试用户 'xiaoming'")
            return
        
        print(f"📚 为用户 '{user.username}' 创建示例学习数据...")
        
        # 获取前50个汉字用于创建学习记录
        characters = db.query(Character).order_by(Character.frequency_rank.asc()).limit(50).all()
        
        if not characters:
            print("❌ 未找到汉字数据")
            return
        
        # 创建学习记录
        created_records = 0
        
        for i, character in enumerate(characters[:30]):  # 前30个汉字
            # 模拟不同的学习时间（过去30天内）
            days_ago = random.randint(0, 29)
            study_time = datetime.now() - timedelta(days=days_ago)
            
            # 检查是否已存在学习记录
            existing = db.query(LearningRecord).filter(
                LearningRecord.user_id == user.id,
                LearningRecord.character_id == character.id
            ).first()
            
            if existing:
                continue
            
            # 模拟学习表现
            if i < 10:  # 前10个汉字表现较好
                correct_count = random.randint(3, 5)
                total_attempts = correct_count + random.randint(0, 2)
                mastery_level = 'mastered' if correct_count >= 4 else 'reviewing'
            elif i < 20:  # 中间10个汉字正在学习
                correct_count = random.randint(1, 3)
                total_attempts = correct_count + random.randint(1, 3)
                mastery_level = 'learning'
            else:  # 后10个汉字刚开始学习
                correct_count = random.randint(0, 2)
                total_attempts = correct_count + random.randint(1, 4)
                mastery_level = 'learning' if correct_count > 0 else 'new'
            
            # 创建学习记录
            record = LearningRecord(
                user_id=user.id,
                character_id=character.id,
                correct_count=correct_count,
                total_attempts=total_attempts,
                error_count=total_attempts - correct_count,
                mastery_level=mastery_level,
                learning_stage=min(correct_count + 1, 6),
                last_studied=study_time,
                last_correct=study_time if correct_count > 0 else None,
                efficiency_score=(correct_count / total_attempts * 100) if total_attempts > 0 else 0,
                avg_response_time=random.uniform(2.0, 8.0),
                needs_practice=mastery_level == 'forgotten' or (total_attempts - correct_count) > 3
            )
            
            # 计算下次复习时间
            record.calculate_next_review()
            
            db.add(record)
            created_records += 1
        
        # 更新用户统计数据
        mastered_count = db.query(LearningRecord).filter(
            LearningRecord.user_id == user.id,
            LearningRecord.mastery_level == 'mastered'
        ).count()
        
        total_studied = db.query(LearningRecord).filter(
            LearningRecord.user_id == user.id
        ).count()
        
        # 计算学习天数（有学习记录的天数）
        study_dates = db.query(LearningRecord.last_studied).filter(
            LearningRecord.user_id == user.id,
            LearningRecord.last_studied.isnot(None)
        ).distinct().all()
        
        unique_study_days = len(set(date[0].date() for date in study_dates if date[0]))
        
        # 更新用户信息
        user.total_learned = mastered_count
        user.study_days = unique_study_days
        user.streak_days = min(unique_study_days, 7)  # 简化计算
        user.total_points = mastered_count * 10 + total_studied * 2
        user.total_study_time = total_studied * 5  # 假设每个汉字学习5分钟
        
        db.commit()
        
        print(f"✅ 成功创建 {created_records} 条学习记录")
        print(f"📊 用户统计更新:")
        print(f"   - 已掌握汉字: {mastered_count}")
        print(f"   - 学习天数: {unique_study_days}")
        print(f"   - 总积分: {user.total_points}")
        print(f"   - 学习时间: {user.total_study_time} 分钟")
        
    except Exception as e:
        print(f"❌ 创建示例数据失败: {e}")
        db.rollback()
    finally:
        db.close()

def main():
    """主函数"""
    print("🚀 开始创建示例学习数据...")
    create_sample_learning_data()
    print("🎉 示例数据创建完成！")
    print("\n💡 现在可以测试以下API:")
    print("   - GET /api/progress/dashboard")
    print("   - GET /api/progress/weekly")
    print("   - GET /api/progress/achievements")
    print("   - GET /api/learning/progress")

if __name__ == "__main__":
    main()
