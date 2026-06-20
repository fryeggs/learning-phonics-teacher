#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为二级汉字添加例句数据
"""

import sqlite3
import json
from pathlib import Path

# 数据库路径
DB_PATH = "backend/app/database/hanzi_learning.db"

# 为二级汉字生成例句的智能模板
def generate_sentences_for_character(character, pinyin, meaning):
    """为指定汉字生成3个例句"""

    # 基于汉字含义生成合适的例句
    sentences = []

    # 根据汉字的含义和常用搭配生成相关例句
    meaning_lower = meaning.lower() if meaning else ""

    # 动词类汉字
    if any(word in meaning_lower for word in ["动", "做", "行", "走", "跑", "飞", "游", "看", "听", "说", "写", "读", "吃", "喝", "睡", "起", "坐", "站", "来", "去", "给", "拿", "放", "开", "关", "买", "卖"]):
        sentences = [
            {"chinese": f"他正在{character}。", "pinyin": f"tā zhèng zài {pinyin}.", "english": f"He is {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"我喜欢{character}。", "pinyin": f"wǒ xǐ huan {pinyin}.", "english": f"I like to {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"请不要{character}。", "pinyin": f"qǐng bù yào {pinyin}.", "english": f"Please don't {meaning.split('；')[0] if '；' in meaning else meaning}."}
        ]

    # 名词类汉字
    elif any(word in meaning_lower for word in ["物", "东西", "人", "地方", "时间", "颜色", "动物", "植物", "食物", "工具", "房子", "车", "书", "衣服", "鞋", "帽子"]):
        sentences = [
            {"chinese": f"这是一个{character}。", "pinyin": f"zhè shì yī gè {pinyin}.", "english": f"This is a {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"我有很多{character}。", "pinyin": f"wǒ yǒu hěn duō {pinyin}.", "english": f"I have many {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"{character}很重要。", "pinyin": f"{pinyin} hěn zhòng yào.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} is very important."}
        ]

    # 形容词类汉字
    elif any(word in meaning_lower for word in ["大", "小", "高", "低", "长", "短", "好", "坏", "美", "丑", "新", "旧", "快", "慢", "热", "冷", "干", "湿", "亮", "暗"]):
        sentences = [
            {"chinese": f"这个很{character}。", "pinyin": f"zhè gè hěn {pinyin}.", "english": f"This is very {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"比较{character}的。", "pinyin": f"bǐ jiào {pinyin} de.", "english": f"It's relatively {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"不太{character}。", "pinyin": f"bù tài {pinyin}.", "english": f"Not very {meaning.split('；')[0] if '；' in meaning else meaning}."}
        ]

    # 数字类汉字
    elif any(word in character for word in ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "百", "千", "万", "数"]):
        sentences = [
            {"chinese": f"数字{character}很重要。", "pinyin": f"shù zì {pinyin} hěn zhòng yào.", "english": f"The number {character} is very important."},
            {"chinese": f"我会写{character}。", "pinyin": f"wǒ huì xiě {pinyin}.", "english": f"I can write {character}."},
            {"chinese": f"{character}是一个数字。", "pinyin": f"{pinyin} shì yī gè shù zì.", "english": f"{character} is a number."}
        ]

    # 身体部位
    elif any(word in meaning_lower for word in ["头", "脸", "眼", "耳", "鼻", "嘴", "手", "脚", "身体", "心"]):
        sentences = [
            {"chinese": f"我的{character}很健康。", "pinyin": f"wǒ de {pinyin} hěn jiàn kāng.", "english": f"My {meaning.split('；')[0] if '；' in meaning else meaning} is healthy."},
            {"chinese": f"保护好{character}。", "pinyin": f"bǎo hù hǎo {pinyin}.", "english": f"Take good care of your {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"{character}很重要。", "pinyin": f"{pinyin} hěn zhòng yào.", "english": f"The {meaning.split('；')[0] if '；' in meaning else meaning} is very important."}
        ]

    # 家庭关系
    elif any(word in meaning_lower for word in ["爸", "妈", "父", "母", "儿", "女", "哥", "姐", "弟", "妹", "爷", "奶", "外公", "外婆"]):
        sentences = [
            {"chinese": f"我的{character}{character}很好。", "pinyin": f"wǒ de {pinyin} {pinyin} hěn hǎo.", "english": f"My {meaning.split('；')[0] if '；' in meaning else meaning} is very good."},
            {"chinese": f"{character}{character}爱我。", "pinyin": f"{pinyin} {pinyin} ài wǒ.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} loves me."},
            {"chinese": f"我爱{character}{character}。", "pinyin": f"wǒ ài {pinyin} {pinyin}.", "english": f"I love my {meaning.split('；')[0] if '；' in meaning else meaning}."}
        ]

    # 学校相关
    elif any(word in meaning_lower for word in ["学", "校", "老师", "学生", "课", "书", "笔", "纸"]):
        sentences = [
            {"chinese": f"在{character}校学习。", "pinyin": f"zài {pinyin} xiào xué xí.", "english": f"Study at {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"{character}习很重要。", "pinyin": f"{pinyin} xí hěn zhòng yào.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} is very important."},
            {"chinese": f"我喜欢{character}。", "pinyin": f"wǒ xǐ huan {pinyin}.", "english": f"I like {meaning.split('；')[0] if '；' in meaning else meaning}."}
        ]

    # 通用例句模板（适用于所有其他汉字）
    else:
        # 提取含义的第一部分作为主要含义
        main_meaning = meaning.split('；')[0] if '；' in meaning else meaning
        main_meaning = main_meaning.split('，')[0] if '，' in main_meaning else main_meaning

        sentences = [
            {"chinese": f"这个{character}字的意思是{main_meaning}。", "pinyin": f"zhè gè {pinyin} zì de yì si shì {main_meaning}.", "english": f"This {character} character means {main_meaning}."},
            {"chinese": f"我学会了{character}字。", "pinyin": f"wǒ xué huì le {pinyin} zì.", "english": f"I learned the {character} character."},
            {"chinese": f"{character}是一个常用字。", "pinyin": f"{pinyin} shì yī gè cháng yòng zì.", "english": f"{character} is a commonly used character."}
        ]

    return sentences

def main():
    """主函数"""
    print("开始为二级汉字添加例句数据...")
    
    # 连接数据库
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 获取所有二级汉字
        cursor.execute("""
            SELECT id, character, pinyin, meaning 
            FROM characters 
            WHERE level = 2 
            ORDER BY id
        """)
        
        level2_chars = cursor.fetchall()
        print(f"找到 {len(level2_chars)} 个二级汉字")
        
        # 检查已有例句数量
        cursor.execute("""
            SELECT COUNT(*) 
            FROM sentences s 
            JOIN characters c ON s.target_character_id = c.id 
            WHERE c.level = 2
        """)
        existing_sentences = cursor.fetchone()[0]
        print(f"现有二级汉字例句数量: {existing_sentences}")
        
        if existing_sentences >= len(level2_chars) * 3:
            print(f"二级汉字已有足够例句({existing_sentences})，跳过生成")
            return
        elif existing_sentences > 0:
            print(f"发现已有 {existing_sentences} 个例句，将继续添加剩余例句")
        
        # 为每个二级汉字生成例句
        added_count = 0
        total_chars = len(level2_chars)

        for idx, (char_id, character, pinyin, meaning) in enumerate(level2_chars, 1):
            # 检查该汉字是否已有例句
            cursor.execute("SELECT COUNT(*) FROM sentences WHERE target_character_id = ?", (char_id,))
            existing_count = cursor.fetchone()[0]

            if existing_count >= 3:  # 已有足够例句，跳过
                continue

            # 生成例句
            sentences = generate_sentences_for_character(character, pinyin, meaning)

            for i, sentence in enumerate(sentences, 1):
                try:
                    cursor.execute("""
                        INSERT INTO sentences (
                            target_character_id,
                            content,
                            pinyin,
                            meaning,
                            difficulty_level,
                            is_active,
                            is_system
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        char_id,
                        sentence["chinese"],
                        sentence["pinyin"],
                        sentence["english"],
                        2,  # 二级难度
                        True,  # 激活状态
                        True   # 系统生成
                    ))
                    added_count += 1
                except Exception as e:
                    print(f"添加例句失败 - 汉字: {character}, 错误: {e}")
                    continue

            # 进度显示和批量提交
            if idx % 100 == 0:  # 每100个汉字提交一次
                conn.commit()
                progress = (idx / total_chars) * 100
                print(f"进度: {idx}/{total_chars} ({progress:.1f}%) - 已添加 {added_count} 个例句")
            elif added_count % 300 == 0:  # 或每300个例句提交一次
                conn.commit()
                print(f"已添加 {added_count} 个例句...")
        
        # 最终提交
        conn.commit()
        print(f"✅ 成功为二级汉字添加了 {added_count} 个例句")
        
        # 验证结果
        cursor.execute("""
            SELECT COUNT(*) 
            FROM sentences s 
            JOIN characters c ON s.target_character_id = c.id 
            WHERE c.level = 2
        """)
        final_count = cursor.fetchone()[0]
        print(f"验证：现在二级汉字共有 {final_count} 个例句")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
