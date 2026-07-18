#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单API测试 - 直接测试学习会话创建
"""

import requests
import json

# API配置
BASE_URL = "http://127.0.0.1:8000"

def test_with_user(username, password):
    """测试指定用户的学习会话创建"""
    print(f"=" * 50)
    print(f"测试用户: {username}")
    print(f"=" * 50)
    
    # 1. 登录
    print("1. 登录...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": username, "password": password}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data['access_token']
            print(f"✅ 登录成功: {data['user']['username']}")
        else:
            print(f"❌ 登录失败: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return False
    
    # 2. 测试普通学习会话
    print("\n2. 测试普通学习会话...")
    try:
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
        session_data = {"session_type": "adaptive", "target_count": 1}
        
        response = requests.post(
            f"{BASE_URL}/api/study/session/start",
            json=session_data,
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 普通会话创建成功")
            print(f"   会话ID: {data['session_id']}")
            print(f"   当前汉字: {data['current_character']['character']} ({data['current_character']['pinyin']})")
        else:
            print(f"❌ 普通会话创建失败: {response.status_code}")
            print(f"   错误: {response.text}")
    except Exception as e:
        print(f"❌ 普通会话异常: {e}")
    
    # 3. 测试特定汉字学习会话
    print("\n3. 测试特定汉字学习会话...")
    try:
        session_data = {"session_type": "adaptive", "target_count": 1, "character_id": 7}
        
        response = requests.post(
            f"{BASE_URL}/api/study/session/start",
            json=session_data,
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 特定汉字会话创建成功")
            print(f"   会话ID: {data['session_id']}")
            print(f"   指定汉字: {data['current_character']['character']} ({data['current_character']['pinyin']})")
            print(f"   汉字ID: {data['current_character']['id']}")
            
            # 验证是否是指定的汉字
            if data['current_character']['id'] == 7:
                print(f"✅ 汉字ID匹配正确")
            else:
                print(f"❌ 汉字ID不匹配，期望7，实际{data['current_character']['id']}")
        else:
            print(f"❌ 特定汉字会话创建失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 特定汉字会话异常: {e}")
        return False
    
    return True

def main():
    """主测试函数"""
    print("汉字学习应用 - 简单API测试")
    
    # 测试不同用户
    users = [
        ("admin", "admin123"),
        ("xiaoming", "password123"),
        ("testuser123", "testpass"),
    ]
    
    success_count = 0
    for username, password in users:
        if test_with_user(username, password):
            success_count += 1
        print()
    
    print(f"测试总结: {success_count}/{len(users)} 个用户测试成功")

if __name__ == "__main__":
    main()
