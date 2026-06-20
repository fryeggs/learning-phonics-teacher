#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查数据库中的用户信息
"""

import sys
import os

# 添加app目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.models.database import SessionLocal
from app.models.user import User

def check_users():
    """检查数据库中的用户"""
    print("👤 检查数据库中的用户...")
    
    db = SessionLocal()
    try:
        users = db.query(User).all()
        
        print(f"用户总数: {len(users)}")
        
        for user in users:
            print(f"\n用户ID: {user.id}")
            print(f"用户名: {user.username}")
            print(f"邮箱: {user.email}")
            print(f"全名: {user.full_name}")
            print(f"是否激活: {user.is_active}")
            print(f"创建时间: {user.created_at}")
            
    finally:
        db.close()

if __name__ == "__main__":
    check_users()
