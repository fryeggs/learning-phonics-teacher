#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
同步测试数据到学习记录
将user_character_mastery表的数据同步到learning_records表
确保统计数据的一致性
"""

import sys
import os
import sqlite3
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.database import get_db, SessionLocal
from app.models.learning_record import LearningRecord
from app.models.character import Character
from sqlalchemy.orm import Session
from sqlalchemy import and_

def get_sqlite_connection():
    """获取SQLite数据库连接"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
    return sqlite3.connect(db_path)

def sync_test_data_to_learning_records():
    """将测试数据同步到学习记录"""
    print("开始同步测试数据到学习记录...")
    
    # 获取SQLite连接（用于读取测试数据）
    sqlite_conn = get_sqlite_connection()
    sqlite_cursor = sqlite_conn.cursor()
    
    # 获取SQLAlchemy会话（用于操作学习记录）
    db = SessionLocal()
    
    try:
        # 查询所有测试结果
        sqlite_cursor.execute('''
        SELECT user_id, character_id, level, mastery_status, test_time
        FROM user_character_mastery
        ORDER BY user_id, character_id
        ''')
        
        test_results = sqlite_cursor.fetchall()
        print(f"找到 {len(test_results)} 条测试记录")
        
        synced_count = 0
        created_count = 0
        updated_count = 0
        
        for user_id, character_id, level, mastery_status, test_time in test_results:
            # 检查是否已存在学习记录
            existing_record = db.query(LearningRecord).filter(
                and_(
                    LearningRecord.user_id == user_id,
                    LearningRecord.character_id == character_id
                )
            ).first()
            
            # 根据测试结果确定掌握程度
            if mastery_status == 'mastered':
                target_mastery_level = 'mastered'
                is_correct = True
                confidence = 5
            elif mastery_status == 'familiar':
                target_mastery_level = 'reviewing'
                is_correct = True
                confidence = 3
            else:  # not_mastered
                target_mastery_level = 'forgotten'
                is_correct = False
                confidence = 1
            
            if existing_record:
                # 更新现有记录
                if existing_record.mastery_level != target_mastery_level:
                    existing_record.mastery_level = target_mastery_level
                    existing_record.last_studied = datetime.fromisoformat(test_time.replace('Z', '+00:00')) if test_time else datetime.now()
                    
                    # 更新统计数据
                    if is_correct:
                        existing_record.correct_count = max(existing_record.correct_count, 1)
                        existing_record.last_correct = existing_record.last_studied
                    else:
                        existing_record.error_count = max(existing_record.error_count, 1)
                    
                    existing_record.total_attempts = max(existing_record.total_attempts, 1)
                    updated_count += 1
            else:
                # 创建新记录
                new_record = LearningRecord(
                    user_id=user_id,
                    character_id=character_id,
                    correct_count=1 if is_correct else 0,
                    total_attempts=1,
                    error_count=0 if is_correct else 1,
                    mastery_level=target_mastery_level,
                    learning_stage=1,
                    last_studied=datetime.fromisoformat(test_time.replace('Z', '+00:00')) if test_time else datetime.now(),
                    last_correct=datetime.fromisoformat(test_time.replace('Z', '+00:00')) if test_time and is_correct else None,
                    efficiency_score=100.0 if is_correct else 0.0,
                    avg_response_time=3.0,  # 默认反应时间
                    needs_practice=not is_correct
                )
                db.add(new_record)
                created_count += 1
            
            synced_count += 1
            
            # 每100条记录提交一次
            if synced_count % 100 == 0:
                db.commit()
                print(f"已同步 {synced_count} 条记录...")
        
        # 最终提交
        db.commit()
        
        print(f"\n同步完成！")
        print(f"总处理记录: {synced_count}")
        print(f"新创建记录: {created_count}")
        print(f"更新记录: {updated_count}")
        
        # 验证同步结果
        verify_sync_results(db, sqlite_cursor)
        
    except Exception as e:
        print(f"同步过程中出错: {e}")
        db.rollback()
        raise
    finally:
        db.close()
        sqlite_conn.close()

def verify_sync_results(db: Session, sqlite_cursor):
    """验证同步结果"""
    print("\n验证同步结果...")
    
    # 统计测试数据
    sqlite_cursor.execute('''
    SELECT 
        mastery_status,
        COUNT(*) as count
    FROM user_character_mastery
    GROUP BY mastery_status
    ''')
    test_stats = dict(sqlite_cursor.fetchall())
    
    # 统计学习记录数据
    learning_stats = {}
    mastery_mapping = {
        'mastered': 'mastered',
        'familiar': 'reviewing', 
        'not_mastered': 'forgotten'
    }
    
    for test_status, learning_status in mastery_mapping.items():
        count = db.query(LearningRecord).filter(
            LearningRecord.mastery_level == learning_status
        ).count()
        learning_stats[test_status] = count
    
    print("\n数据对比:")
    print("测试数据 -> 学习记录")
    for status in ['mastered', 'familiar', 'not_mastered']:
        test_count = test_stats.get(status, 0)
        learning_count = learning_stats.get(status, 0)
        status_name = {'mastered': '已学会', 'familiar': '熟悉', 'not_mastered': '不认识'}[status]
        print(f"{status_name}: {test_count} -> {learning_count}")

def update_user_statistics():
    """更新用户统计数据"""
    print("\n更新用户统计数据...")
    
    db = SessionLocal()
    try:
        # 这里可以添加更新用户表中统计字段的逻辑
        # 例如更新total_learned字段
        from app.models.user import User
        
        users = db.query(User).all()
        for user in users:
            # 计算已学会的汉字数量
            mastered_count = db.query(LearningRecord).filter(
                and_(
                    LearningRecord.user_id == user.id,
                    LearningRecord.mastery_level == 'mastered'
                )
            ).count()
            
            # 更新用户统计
            user.total_learned = mastered_count
            
        db.commit()
        print(f"已更新 {len(users)} 个用户的统计数据")
        
    except Exception as e:
        print(f"更新用户统计数据时出错: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    print("=== 测试数据同步工具 ===")
    print("此工具将测试结果同步到学习记录，确保数据一致性")
    
    try:
        sync_test_data_to_learning_records()
        update_user_statistics()
        print("\n✅ 数据同步完成！")
    except Exception as e:
        print(f"\n❌ 数据同步失败: {e}")
        sys.exit(1)
