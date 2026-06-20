#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.database import get_db
from app.models.learning_record import LearningRecord
from sqlalchemy.orm import Session

def check_mastery_data():
    # 获取数据库连接
    db_gen = get_db()
    db = next(db_gen)

    # 查询学习记录
    records = db.query(LearningRecord).filter(LearningRecord.user_id == 3).all()

    print(f'用户3的学习记录总数: {len(records)}')
    print()

    # 按掌握程度分组统计
    mastery_stats = {}
    for record in records:
        level = record.mastery_level
        if level not in mastery_stats:
            mastery_stats[level] = 0
        mastery_stats[level] += 1

    print('掌握程度分布:')
    for level, count in mastery_stats.items():
        print(f'  {level}: {count}')

    print()
    print('最近的10条记录:')
    recent_records = db.query(LearningRecord).filter(LearningRecord.user_id == 3).order_by(LearningRecord.last_studied.desc()).limit(10).all()

    for record in recent_records:
        print(f'  汉字ID: {record.character_id}, 掌握程度: {record.mastery_level}, 正确次数: {record.correct_count}, 总尝试: {record.total_attempts}, 学习阶段: {record.learning_stage}')

if __name__ == "__main__":
    check_mastery_data()
