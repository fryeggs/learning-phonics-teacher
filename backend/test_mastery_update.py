#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.database import get_db
from app.models.learning_record import LearningRecord
from app.services.learning_service import LearningService
from sqlalchemy.orm import Session

def test_mastery_update():
    # 获取数据库连接
    db_gen = get_db()
    db = next(db_gen)

    learning_service = LearningService(db)

    # 测试用户ID和汉字ID
    user_id = 3
    test_character_id = 9999  # 使用一个不存在的汉字ID进行测试

    print("=== 测试修改后的掌握程度算法 ===")
    print()

    # 测试1：选择"认识" (confidence=5)
    print("测试1：选择'认识'")
    record = learning_service.create_or_update_learning_record(
        user_id, test_character_id, True, 1.0, 5
    )
    print(f"  选择'认识': 掌握程度={record.mastery_level}")

    print()

    # 测试2：选择"有印象" (confidence=3)
    print("测试2：选择'有印象'")
    record = learning_service.create_or_update_learning_record(
        user_id, test_character_id + 1, True, 1.0, 3
    )
    print(f"  第1次选择'有印象': 掌握程度={record.mastery_level}")

    # 第2次选择"有印象"
    record = learning_service.create_or_update_learning_record(
        user_id, test_character_id + 1, True, 1.0, 3
    )
    print(f"  第2次选择'有印象': 掌握程度={record.mastery_level}, 正确次数={record.correct_count}")

    print()

    # 测试3：选择"完全不认识" (confidence=1)
    print("测试3：选择'完全不认识'")
    record = learning_service.create_or_update_learning_record(
        user_id, test_character_id + 2, False, 1.0, 1
    )
    print(f"  选择'完全不认识': 掌握程度={record.mastery_level}")

    print()

    # 测试4：有印象的字连续2次有印象 → 需要加强
    print("测试4：有印象的字连续2次有印象")
    # 先设为复习中
    record = learning_service.create_or_update_learning_record(
        user_id, test_character_id + 3, True, 1.0, 3
    )
    print(f"  第1次选择'有印象': 掌握程度={record.mastery_level}, 正确次数={record.correct_count}")

    # 第2次有印象
    record = learning_service.create_or_update_learning_record(
        user_id, test_character_id + 3, True, 1.0, 3
    )
    print(f"  第2次选择'有印象': 掌握程度={record.mastery_level}, 正确次数={record.correct_count}")

    print()
    
    # 清理测试数据
    db.query(LearningRecord).filter(
        LearningRecord.user_id == user_id,
        LearningRecord.character_id.in_([test_character_id, test_character_id + 1, test_character_id + 2, test_character_id + 3])
    ).delete()
    db.commit()

    print("测试完成，已清理测试数据")

if __name__ == "__main__":
    test_mastery_update()
