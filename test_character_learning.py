#!/usr/bin/env python3
"""
测试汉字学习功能修复
验证特定汉字学习会话是否正常工作
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_login():
    """测试登录获取token"""
    print("🔐 测试登录...")

    login_data = {
        "username": "testuser",
        "password": "testpass123"
    }

    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 登录成功！用户: {data['user']['username']}")
            return data['access_token']
        else:
            print(f"❌ 登录失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 登录异常: {e}")
        return None

def test_get_character_by_name(token, character_name):
    """根据汉字名称获取汉字信息"""
    print(f"\n🔍 获取汉字'{character_name}'信息...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{BASE_URL}/api/characters/search/{character_name}", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 找到汉字: {data['character']} (ID: {data['id']})")
            print(f"   拼音: {data['pinyin']}")
            print(f"   含义: {data['meaning']}")
            return data
        else:
            print(f"❌ 获取汉字失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 获取汉字异常: {e}")
        return None

def test_start_specific_character_session(token, character_id):
    """测试开始特定汉字学习会话"""
    print(f"\n📚 测试开始特定汉字学习会话 (ID: {character_id})...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    session_data = {
        "session_type": "adaptive",
        "target_count": 1,
        "character_id": character_id
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/study/session/start",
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
            print(f"   汉字ID: {data['current_character']['id']}")
            return data
        else:
            print(f"❌ 开始学习失败: {response.status_code}")
            print(f"   错误: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 开始学习异常: {e}")
        return None

def main():
    """主测试函数"""
    print("=" * 50)
    print("汉字学习功能修复测试")
    print("=" * 50)
    
    # 1. 登录获取token
    token = test_login()
    if not token:
        print("❌ 无法获取访问令牌，测试终止")
        return
    
    # 2. 测试获取"七"字信息
    character_data = test_get_character_by_name(token, "七")
    if not character_data:
        print("❌ 无法获取汉字信息，测试终止")
        return
    
    # 3. 测试开始"七"字的学习会话
    session_data = test_start_specific_character_session(token, character_data['id'])
    if session_data:
        # 验证返回的汉字是否正确
        if session_data['current_character']['id'] == character_data['id']:
            print(f"✅ 测试通过！返回的汉字ID匹配")
            print(f"✅ 修复成功：点击'{character_data['character']}'字确实跳转到'{session_data['current_character']['character']}'字的学习")
        else:
            print(f"❌ 测试失败！汉字ID不匹配")
            print(f"   期望ID: {character_data['id']}")
            print(f"   实际ID: {session_data['current_character']['id']}")
    
    print("\n" + "=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    main()
