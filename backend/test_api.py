#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试API功能
直接调用后端API进行测试
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000/api"

def test_login():
    """测试登录功能"""
    print("🔐 测试登录...")
    
    login_data = {
        "username": "xiaoming",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 登录成功！")
            print(f"   用户: {data['user']['username']}")
            print(f"   Token: {data['access_token'][:20]}...")
            return data['access_token']
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return None

def test_start_study_session(token):
    """测试开始学习会话"""
    print("\n📚 测试开始学习会话...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    session_data = {
        "session_type": "adaptive",
        "target_count": 10
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/study/session/start", 
            json=session_data, 
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 开始学习成功！")
            print(f"   会话ID: {data['session_id']}")
            print(f"   会话类型: {data['session_type']}")
            print(f"   汉字总数: {data['total_characters']}")
            print(f"   当前汉字: {data['current_character']['character']} - {data['current_character']['pinyin']}")
            return data
        else:
            print(f"❌ 开始学习失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ 开始学习异常: {e}")
        return None

def test_get_characters():
    """测试获取汉字列表"""
    print("\n📝 测试获取汉字列表...")
    
    try:
        # 测试获取一级汉字
        response = requests.get(f"{BASE_URL}/characters?level=1&limit=5")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 获取汉字成功！")
            print(f"   一级汉字总数: {data['total']}")
            print(f"   示例汉字:")
            for char in data['characters'][:3]:
                print(f"     {char['character']} - {char['pinyin']} - {char['meaning']}")
        else:
            print(f"❌ 获取汉字失败: {response.status_code}")
            print(f"   错误: {response.text}")
            
    except Exception as e:
        print(f"❌ 获取汉字异常: {e}")

def test_dashboard(token):
    """测试仪表板数据"""
    print("\n📊 测试仪表板数据...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/progress/dashboard", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 获取仪表板数据成功！")
            user_info = data['user_info']
            print(f"   用户: {user_info['username']}")
            print(f"   已掌握汉字: {user_info['total_learned']}")
            print(f"   学习天数: {user_info['study_days']}")
            print(f"   连续天数: {user_info['streak_days']}")
            print(f"   总积分: {user_info['total_points']}")
            
            if data.get('next_character'):
                next_char = data['next_character']
                print(f"   推荐汉字: {next_char['character']} - {next_char['pinyin']}")
        else:
            print(f"❌ 获取仪表板数据失败: {response.status_code}")
            print(f"   错误: {response.text}")
            
    except Exception as e:
        print(f"❌ 获取仪表板数据异常: {e}")

if __name__ == "__main__":
    print("🚀 开始API测试...")
    
    # 1. 测试登录
    token = test_login()
    
    if token:
        # 2. 测试仪表板数据
        test_dashboard(token)
        
        # 3. 测试开始学习会话
        session_data = test_start_study_session(token)
        
        # 4. 测试获取汉字列表
        test_get_characters()
        
        print("\n✅ API测试完成！")
    else:
        print("\n❌ 无法获取认证token，跳过其他测试")
