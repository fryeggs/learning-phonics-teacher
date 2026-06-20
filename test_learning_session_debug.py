#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学习会话调试测试脚本
专门用于诊断"开始学习失败"的问题
"""

import requests
import json
import sys

# API配置
BASE_URL = "http://127.0.0.1:8000"

def login_user(username, password):
    """用户登录"""
    print(f"🔐 尝试登录用户: {username}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": username, "password": password}
        )
        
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

def get_character_info(token, character_id):
    """获取汉字信息"""
    print(f"\n🔍 获取汉字信息 (ID: {character_id})...")
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/characters/{character_id}",
            headers=headers
        )
        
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

def test_start_session_detailed(token, character_id=None):
    """详细测试学习会话创建"""
    print(f"\n📚 详细测试学习会话创建...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 测试数据
    session_data = {
        "session_type": "adaptive",
        "target_count": 1
    }
    
    if character_id:
        session_data["character_id"] = character_id
        print(f"   指定汉字ID: {character_id}")
    
    print(f"   请求数据: {json.dumps(session_data, ensure_ascii=False)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/study/session/start",
            json=session_data,
            headers=headers
        )
        
        print(f"   响应状态码: {response.status_code}")
        print(f"   响应头: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 学习会话创建成功！")
            print(f"   会话ID: {data['session_id']}")
            print(f"   会话类型: {data['session_type']}")
            print(f"   汉字总数: {data['total_characters']}")
            print(f"   当前汉字: {data['current_character']['character']} - {data['current_character']['pinyin']}")
            print(f"   汉字ID: {data['current_character']['id']}")
            print(f"   完整响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
            return data
        else:
            print(f"❌ 学习会话创建失败: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   错误详情: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
            except:
                print(f"   错误文本: {response.text}")
            return None
    except Exception as e:
        print(f"❌ 学习会话创建异常: {e}")
        return None

def test_frontend_api_call(token, character_id=None):
    """模拟前端API调用"""
    print(f"\n🌐 模拟前端API调用...")
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # 模拟前端的请求数据格式
    session_data = {
        "session_type": "adaptive",
        "target_count": 1
    }
    
    if character_id:
        session_data["character_id"] = character_id
    
    print(f"   前端请求格式: {json.dumps(session_data, ensure_ascii=False)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/study/session/start",
            json=session_data,
            headers=headers
        )
        
        print(f"   HTTP状态码: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ 前端API调用成功！")
            print(f"   返回数据结构正确")
            return {"success": True, "session": data}
        else:
            try:
                error_data = response.json()
                error_message = error_data.get('detail', '未知错误')
            except:
                error_message = response.text
            
            print(f"❌ 前端API调用失败")
            print(f"   错误信息: {error_message}")
            return {"success": False, "error": error_message}
    except Exception as e:
        print(f"❌ 前端API调用异常: {e}")
        return {"success": False, "error": str(e)}

def main():
    """主测试函数"""
    print("=" * 60)
    print("学习会话调试测试")
    print("=" * 60)
    
    # 1. 登录
    token = login_user("王项栋", "123456")
    if not token:
        print("❌ 无法登录，测试终止")
        return
    
    # 2. 测试获取汉字信息
    character_id = 7  # 汉字"七"
    character_info = get_character_info(token, character_id)
    
    # 3. 测试普通学习会话创建
    print("\n" + "=" * 40)
    print("测试1: 普通学习会话创建")
    print("=" * 40)
    normal_session = test_start_session_detailed(token)
    
    # 4. 测试特定汉字学习会话创建
    print("\n" + "=" * 40)
    print("测试2: 特定汉字学习会话创建")
    print("=" * 40)
    specific_session = test_start_session_detailed(token, character_id)
    
    # 5. 模拟前端调用
    print("\n" + "=" * 40)
    print("测试3: 模拟前端API调用")
    print("=" * 40)
    frontend_result = test_frontend_api_call(token, character_id)
    
    # 6. 总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    print(f"普通学习会话: {'✅ 成功' if normal_session else '❌ 失败'}")
    print(f"特定汉字学习会话: {'✅ 成功' if specific_session else '❌ 失败'}")
    print(f"前端API调用: {'✅ 成功' if frontend_result.get('success') else '❌ 失败'}")
    
    if not frontend_result.get('success'):
        print(f"前端错误原因: {frontend_result.get('error')}")

if __name__ == "__main__":
    main()
