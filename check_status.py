#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
汉字学习应用状态检查脚本
检查项目的完整性、数据状态和服务运行情况
"""

import os
import sys
import sqlite3
import requests
import json
from pathlib import Path
from datetime import datetime

def print_header(title):
    """打印标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_section(title):
    """打印章节标题"""
    print(f"\n📋 {title}")
    print("-" * 40)

def check_mark(condition):
    """返回检查标记"""
    return "✅" if condition else "❌"

def check_project_structure():
    """检查项目结构"""
    print_section("项目结构检查")
    
    required_files = [
        "README.md",
        "docker-compose.yml",
        "deploy.sh",
        "deploy.bat",
        ".env.example",
        "frontend/package.json",
        "frontend/Dockerfile",
        "backend/requirements.txt",
        "backend/Dockerfile",
        "backend/app/main.py",
    ]
    
    required_dirs = [
        "docs",
        "frontend/src",
        "backend/app",
        "backend/app/database",
    ]
    
    print("📁 必需文件检查:")
    missing_files = []
    for file_path in required_files:
        exists = os.path.exists(file_path)
        print(f"  {check_mark(exists)} {file_path}")
        if not exists:
            missing_files.append(file_path)
    
    print("\n📂 必需目录检查:")
    missing_dirs = []
    for dir_path in required_dirs:
        exists = os.path.exists(dir_path)
        print(f"  {check_mark(exists)} {dir_path}")
        if not exists:
            missing_dirs.append(dir_path)
    
    if missing_files or missing_dirs:
        print(f"\n❌ 项目结构不完整")
        if missing_files:
            print(f"   缺失文件: {', '.join(missing_files)}")
        if missing_dirs:
            print(f"   缺失目录: {', '.join(missing_dirs)}")
        return False
    else:
        print(f"\n✅ 项目结构完整")
        return True

def check_database():
    """检查数据库状态"""
    print_section("数据库状态检查")
    
    db_path = "backend/app/database/hanzi_learning.db"
    
    if not os.path.exists(db_path):
        print(f"❌ 数据库文件不存在: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 检查表是否存在
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        
        required_tables = ['characters', 'sentences', 'users', 'study_sessions', 'user_progress']
        
        print("📊 数据表检查:")
        for table in required_tables:
            exists = table in tables
            print(f"  {check_mark(exists)} {table}")
        
        # 检查汉字数据
        if 'characters' in tables:
            cursor.execute("SELECT level, COUNT(*) FROM characters GROUP BY level ORDER BY level")
            char_stats = cursor.fetchall()
            
            print("\n📚 汉字数据统计:")
            total_chars = 0
            for level, count in char_stats:
                print(f"  {level}级汉字: {count:,} 个")
                total_chars += count
            print(f"  总计: {total_chars:,} 个汉字")
            
            # 检查数据完整性
            cursor.execute("""
                SELECT COUNT(*) FROM characters 
                WHERE pinyin IS NOT NULL AND pinyin != '' 
                AND meaning IS NOT NULL AND meaning != ''
            """)
            complete_chars = cursor.fetchone()[0]
            completion_rate = (complete_chars / total_chars) * 100 if total_chars > 0 else 0
            
            print(f"\n📈 数据完整性:")
            print(f"  完整数据汉字: {complete_chars:,} 个")
            print(f"  完整率: {completion_rate:.1f}%")
        
        # 检查例句数据
        if 'sentences' in tables:
            cursor.execute("SELECT COUNT(*) FROM sentences")
            total_sentences = cursor.fetchone()[0]
            
            cursor.execute("""
                SELECT c.level, COUNT(s.id) 
                FROM characters c 
                LEFT JOIN sentences s ON c.id = s.target_character_id 
                GROUP BY c.level 
                ORDER BY c.level
            """)
            sentence_stats = cursor.fetchall()
            
            print(f"\n📝 例句数据统计:")
            print(f"  例句总数: {total_sentences:,} 个")
            for level, count in sentence_stats:
                print(f"  {level}级汉字例句: {count:,} 个")
        
        conn.close()
        print(f"\n✅ 数据库状态正常")
        return True
        
    except Exception as e:
        print(f"❌ 数据库检查失败: {e}")
        return False

def check_services():
    """检查服务运行状态"""
    print_section("服务运行状态检查")
    
    services = [
        {"name": "后端API", "url": "http://localhost:8000/api/health", "timeout": 5},
        {"name": "前端应用", "url": "http://localhost", "timeout": 5},
        {"name": "API文档", "url": "http://localhost:8000/docs", "timeout": 5},
    ]
    
    all_running = True
    
    for service in services:
        try:
            response = requests.get(service["url"], timeout=service["timeout"])
            if response.status_code == 200:
                print(f"  ✅ {service['name']}: 运行正常 ({service['url']})")
            else:
                print(f"  ❌ {service['name']}: HTTP {response.status_code} ({service['url']})")
                all_running = False
        except requests.exceptions.RequestException as e:
            print(f"  ❌ {service['name']}: 无法连接 ({service['url']})")
            all_running = False
    
    if all_running:
        print(f"\n✅ 所有服务运行正常")
    else:
        print(f"\n❌ 部分服务未运行")
        print("   提示: 使用 './deploy.sh' 或 'deploy.bat' 启动服务")
    
    return all_running

def check_documentation():
    """检查文档完整性"""
    print_section("文档完整性检查")
    
    doc_files = [
        "docs/README.md",
        "docs/PROJECT_OVERVIEW.md",
        "docs/DEVELOPER.md",
        "docs/API.md",
        "docs/DEPLOYMENT.md",
        "docs/PROJECT_MEMORY.md",
        "docs/NON_PROGRAMMER_GUIDE.md",
        "docs/MOBILE_DEPLOYMENT.md",
        "docs/QUICK_REFERENCE.md",
        "COMPLETION_REPORT.md",
        "LICENSE",
    ]
    
    print("📖 文档文件检查:")
    missing_docs = []
    for doc_file in doc_files:
        exists = os.path.exists(doc_file)
        print(f"  {check_mark(exists)} {doc_file}")
        if not exists:
            missing_docs.append(doc_file)
    
    if missing_docs:
        print(f"\n❌ 文档不完整，缺失: {', '.join(missing_docs)}")
        return False
    else:
        print(f"\n✅ 文档完整")
        return True

def check_docker_setup():
    """检查Docker配置"""
    print_section("Docker配置检查")
    
    docker_files = [
        "docker-compose.yml",
        "frontend/Dockerfile",
        "backend/Dockerfile",
        "frontend/nginx.conf",
    ]
    
    print("🐳 Docker文件检查:")
    missing_docker = []
    for docker_file in docker_files:
        exists = os.path.exists(docker_file)
        print(f"  {check_mark(exists)} {docker_file}")
        if not exists:
            missing_docker.append(docker_file)
    
    # 检查环境变量文件
    env_exists = os.path.exists(".env")
    env_example_exists = os.path.exists(".env.example")
    
    print(f"\n🔧 环境配置检查:")
    print(f"  {check_mark(env_example_exists)} .env.example (模板文件)")
    print(f"  {check_mark(env_exists)} .env (实际配置)")
    
    if not env_exists and env_example_exists:
        print("  💡 提示: 复制 .env.example 为 .env 并修改配置")
    
    if missing_docker:
        print(f"\n❌ Docker配置不完整，缺失: {', '.join(missing_docker)}")
        return False
    else:
        print(f"\n✅ Docker配置完整")
        return True

def generate_report():
    """生成状态报告"""
    print_header("汉字学习应用状态报告")
    
    print(f"📅 检查时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"📂 项目路径: {os.path.abspath('.')}")
    
    # 执行所有检查
    checks = [
        ("项目结构", check_project_structure),
        ("数据库状态", check_database),
        ("服务运行", check_services),
        ("文档完整性", check_documentation),
        ("Docker配置", check_docker_setup),
    ]
    
    results = {}
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print(f"\n❌ {name}检查失败: {e}")
            results[name] = False
    
    # 总结
    print_section("检查总结")
    
    passed = sum(results.values())
    total = len(results)
    
    for name, result in results.items():
        print(f"  {check_mark(result)} {name}")
    
    print(f"\n📊 总体状态: {passed}/{total} 项检查通过")
    
    if passed == total:
        print("🎉 项目状态完美！所有检查都通过了。")
        return True
    else:
        print("⚠️  项目存在一些问题，请根据上述检查结果进行修复。")
        return False

def main():
    """主函数"""
    try:
        success = generate_report()
        
        print_section("建议操作")
        
        if success:
            print("✅ 项目状态良好，可以正常使用")
            print("💡 如需部署，运行: ./deploy.sh (Linux/Mac) 或 deploy.bat (Windows)")
        else:
            print("🔧 请根据检查结果修复问题")
            print("📚 查看文档获取帮助: docs/README.md")
        
        print("\n📞 需要帮助？")
        print("  - 查看项目记忆: docs/PROJECT_MEMORY.md")
        print("  - 非程序员指南: docs/NON_PROGRAMMER_GUIDE.md")
        print("  - 开发者指南: docs/DEVELOPER.md")
        
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print("\n\n⏹️  检查被用户中断")
        return 1
    except Exception as e:
        print(f"\n❌ 检查过程中发生错误: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
