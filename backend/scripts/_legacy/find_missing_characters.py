#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
查找缺少拼音和含义数据的一级汉字
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def find_missing_characters():
    """查找缺少拼音和含义数据的一级汉字"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 查找缺少数据的汉字
        cursor.execute('''
        SELECT character, pinyin, meaning 
        FROM characters 
        WHERE level = 1 AND (pinyin IS NULL OR pinyin = '' OR meaning IS NULL OR meaning = '')
        ORDER BY id
        LIMIT 200
        ''')
        
        missing_chars = cursor.fetchall()
        
        print(f"找到 {len(missing_chars)} 个缺少数据的一级汉字:")
        print("=" * 50)
        
        for i, (char, pinyin, meaning) in enumerate(missing_chars, 1):
            print(f"{i:3d}. {char} - 拼音: {pinyin or '缺失'} - 含义: {meaning or '缺失'}")
        
        # 统计信息
        cursor.execute('''
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
            COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning,
            COUNT(CASE WHEN (pinyin IS NULL OR pinyin = '') OR (meaning IS NULL OR meaning = '') THEN 1 END) as missing
        FROM characters 
        WHERE level = 1
        ''')
        
        result = cursor.fetchone()
        print("\n" + "=" * 50)
        print(f"统计信息:")
        print(f"一级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        print(f"缺少数据的: {result[3]}")
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        conn.close()
        
        return missing_chars
        
    except Exception as e:
        print(f"查找失败: {e}")
        return []

if __name__ == "__main__":
    print("开始查找缺少数据的一级汉字...")
    missing_chars = find_missing_characters()
    print(f"\n查找完成！")
