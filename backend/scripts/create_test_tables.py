#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试已掌握汉字功能的数据库表
"""

import sqlite3
import os

def create_test_tables():
    """创建测试相关的数据库表"""
    try:
        # 连接数据库
        db_path = os.path.join('app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 创建用户汉字掌握记录表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_character_mastery (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            character_id INTEGER NOT NULL,
            level INTEGER NOT NULL,
            mastery_status TEXT NOT NULL CHECK(mastery_status IN ('mastered', 'not_mastered')),
            test_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (character_id) REFERENCES characters(id),
            UNIQUE(user_id, character_id, level)
        )
        ''')
        
        # 创建测试进度表
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_test_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            level INTEGER NOT NULL,
            current_position INTEGER DEFAULT 0,
            total_characters INTEGER NOT NULL,
            status TEXT DEFAULT 'in_progress' CHECK(status IN ('in_progress', 'completed')),
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, level)
        )
        ''')
        
        # 创建索引以提高查询性能
        cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_user_character_mastery_user_level 
        ON user_character_mastery(user_id, level)
        ''')
        
        cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_user_test_progress_user_level 
        ON user_test_progress(user_id, level)
        ''')
        
        conn.commit()
        print("测试相关数据库表创建成功")
        
        # 验证表结构
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%test%' OR name LIKE '%mastery%'")
        tables = cursor.fetchall()
        print(f"创建的表: {[table[0] for table in tables]}")
        
        # 检查表结构
        for table_name in ['user_character_mastery', 'user_test_progress']:
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            print(f"\n{table_name} 表结构:")
            for col in columns:
                print(f"  {col[1]} {col[2]} {'NOT NULL' if col[3] else ''} {'PRIMARY KEY' if col[5] else ''}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"创建表失败: {e}")
        return False

if __name__ == "__main__":
    create_test_tables()
