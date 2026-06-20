#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建管理员用户
"""

import sqlite3
import os
import sys

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.user_service import UserService

def create_admin_user():
    """创建管理员用户"""
    try:
        # 连接数据库
        db_path = os.path.join('app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查是否已存在admin用户
        cursor.execute("SELECT id FROM users WHERE username = ?", ('admin',))
        existing_user = cursor.fetchone()
        
        if existing_user:
            print("Admin用户已存在，删除旧用户...")
            cursor.execute("DELETE FROM users WHERE username = ?", ('admin',))
        
        # 生成密码哈希
        password_hash = UserService.hash_password('123456')
        print(f"生成密码哈希: {password_hash[:50]}...")
        
        # 插入admin用户
        cursor.execute('''
        INSERT INTO users (username, email, password_hash, full_name, is_admin, is_active,
                          current_level, total_learned, study_days, total_study_time, streak_days, total_points)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', ('admin', 'admin@example.com', password_hash, 'Administrator', 1, 1, 1, 0, 0, 0, 0, 0))
        
        conn.commit()
        print("Admin用户创建成功")
        
        # 验证用户
        cursor.execute("SELECT id, username, email, is_admin FROM users WHERE username = ?", ('admin',))
        user = cursor.fetchone()
        print(f"创建的用户: ID={user[0]}, 用户名={user[1]}, 邮箱={user[2]}, 管理员={user[3]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"创建用户失败: {e}")
        return False

if __name__ == "__main__":
    create_admin_user()
