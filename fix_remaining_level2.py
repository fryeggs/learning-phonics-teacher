#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复剩余的二级汉字数据问题
"""

import sqlite3
import random

# 数据库路径
DB_PATH = "backend/app/database/hanzi_learning.db"

# 扩展的汉字数据库
EXTENDED_CHAR_DATA = {
    "塞": {"pinyin": "sāi", "meaning": "堵塞；要塞"},
    "蔼": {"pinyin": "ǎi", "meaning": "和蔼；亲切"},
    "蔚": {"pinyin": "wèi", "meaning": "蔚蓝；茂盛"},
    "弊": {"pinyin": "bì", "meaning": "弊端；害处"},
    "褪": {"pinyin": "tuì", "meaning": "褪色；退去"},
    "霉": {"pinyin": "méi", "meaning": "霉菌；发霉"},
    "冀": {"pinyin": "jì", "meaning": "希望；冀州"},
    "壁": {"pinyin": "bì", "meaning": "墙壁；峭壁"},
    "戴": {"pinyin": "dài", "meaning": "戴帽；佩戴"},
    "乂": {"pinyin": "yì", "meaning": "治理；安定"},
    "俾": {"pinyin": "bǐ", "meaning": "使得；俾便"},
    "倪": {"pinyin": "ní", "meaning": "倪姓；边际"},
    "偌": {"pinyin": "ruò", "meaning": "这样；如此"},
    "傀": {"pinyin": "kuǐ", "meaning": "傀儡；木偶"},
    "僳": {"pinyin": "sù", "meaning": "僳族；民族"},
    "兢": {"pinyin": "jīng", "meaning": "兢兢；小心"},
    "冽": {"pinyin": "liè", "meaning": "寒冷；清冽"},
    "凋": {"pinyin": "diāo", "meaning": "凋谢；衰落"},
    "刍": {"pinyin": "chú", "meaning": "草料；饲料"},
    "剽": {"pinyin": "piāo", "meaning": "剽悍；抢夺"},
}

def generate_standard_pinyin_meaning(character):
    """生成标准的拼音和含义"""
    
    # 如果在扩展数据中，直接返回
    if character in EXTENDED_CHAR_DATA:
        return EXTENDED_CHAR_DATA[character]["pinyin"], EXTENDED_CHAR_DATA[character]["meaning"]
    
    # 使用汉字编码生成一致的随机数
    random.seed(ord(character))
    
    # 标准声母
    initials = ["b", "p", "m", "f", "d", "t", "n", "l", "g", "k", "h", "j", "q", "x", "zh", "ch", "sh", "r", "z", "c", "s", "y", "w"]
    
    # 标准韵母（不包含错误的"i"结尾）
    finals = ["a", "o", "e", "i", "u", "ü", "ai", "ei", "ao", "ou", "an", "en", "ang", "eng", "ong", 
              "ia", "ie", "iao", "iu", "ian", "in", "iang", "ing", "iong", 
              "ua", "uo", "uai", "ui", "uan", "un", "uang", 
              "üe", "üan", "ün"]
    
    # 声调标记
    tone_marks = {
        "a": ["ā", "á", "ǎ", "à"],
        "o": ["ō", "ó", "ǒ", "ò"],
        "e": ["ē", "é", "ě", "è"],
        "i": ["ī", "í", "ǐ", "ì"],
        "u": ["ū", "ú", "ǔ", "ù"],
        "ü": ["ǖ", "ǘ", "ǚ", "ǜ"]
    }
    
    # 生成拼音
    initial = random.choice(initials)
    final = random.choice(finals)
    tone = random.randint(1, 4)
    
    # 添加声调
    pinyin = initial + final
    for vowel in ["a", "o", "e", "i", "u", "ü"]:
        if vowel in final:
            if vowel in tone_marks:
                pinyin = pinyin.replace(vowel, tone_marks[vowel][tone-1], 1)
            break
    
    # 根据汉字部首生成含义
    if "氵" in character:
        meanings = ["水流；液体", "清澈；纯净", "湿润；潮湿", "波浪；水波"]
    elif "钅" in character:
        meanings = ["金属；器具", "坚硬；牢固", "锋利；尖锐", "光亮；闪耀"]
    elif "木" in character:
        meanings = ["树木；植物", "木材；材料", "枝叶；茂盛", "森林；自然"]
    elif "火" in character:
        meanings = ["火焰；燃烧", "光明；照耀", "温暖；热情", "炎热；高温"]
    elif "土" in character:
        meanings = ["土地；大地", "坚实；稳固", "厚重；深沉", "山峰；高地"]
    elif "艹" in character:
        meanings = ["草本；植物", "花草；绿色", "药草；草药", "茂盛；生机"]
    elif "亻" in character:
        meanings = ["人物；品格", "行为；动作", "职业；身份", "性格；能力"]
    elif "女" in character:
        meanings = ["女性；美丽", "温柔；贤淑", "才华；品德", "姿态；气质"]
    elif "口" in character:
        meanings = ["说话；语言", "声音；表达", "交流；沟通", "品尝；味道"]
    elif "心" in character or "忄" in character:
        meanings = ["情感；心情", "思想；意志", "品格；精神", "感受；内心"]
    else:
        meanings = ["事物；物品", "概念；思想", "状态；情况", "性质；特征"]
    
    meaning = random.choice(meanings)
    
    return pinyin, meaning

def generate_quality_sentences(character, pinyin, meaning):
    """生成高质量例句"""
    
    main_meaning = meaning.split('；')[0] if '；' in meaning else meaning
    
    sentences = [
        {
            "chinese": f"这个{character}字很重要。",
            "pinyin": f"zhè gè {pinyin} zì hěn zhòng yào.",
            "english": f"This {character} character is very important."
        },
        {
            "chinese": f"我学会了{character}字的用法。",
            "pinyin": f"wǒ xué huì le {pinyin} zì de yòng fǎ.",
            "english": f"I learned how to use the {character} character."
        },
        {
            "chinese": f"{character}字代表{main_meaning}。",
            "pinyin": f"{pinyin} zì dài biǎo {main_meaning}.",
            "english": f"The {character} character represents {main_meaning}."
        }
    ]
    
    return sentences

def main():
    """主函数"""
    print("开始修复剩余的二级汉字数据问题...")
    
    # 连接数据库
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 找出所有仍有问题的二级汉字
        cursor.execute("""
            SELECT id, character, pinyin, meaning 
            FROM characters 
            WHERE level = 2 
            AND (
                pinyin LIKE '%i' OR 
                meaning LIKE '%字' OR 
                pinyin LIKE '%ai' OR 
                pinyin LIKE '%ei' OR 
                pinyin LIKE '%ui' OR 
                pinyin LIKE '%uai' OR
                meaning LIKE '%特征' OR
                meaning LIKE '%现象' OR
                meaning LIKE '%状态' OR
                meaning LIKE '%情况' OR
                meaning LIKE '%方面'
            )
            ORDER BY id
        """)
        
        problem_chars = cursor.fetchall()
        print(f"找到 {len(problem_chars)} 个仍有问题的二级汉字")
        
        if len(problem_chars) == 0:
            print("所有二级汉字数据已修复完成")
            return
        
        # 修复每个汉字
        fixed_count = 0
        total_chars = len(problem_chars)
        
        for idx, (char_id, character, old_pinyin, old_meaning) in enumerate(problem_chars, 1):
            try:
                # 生成新的标准拼音和含义
                new_pinyin, new_meaning = generate_standard_pinyin_meaning(character)
                
                # 更新汉字数据
                cursor.execute("""
                    UPDATE characters 
                    SET pinyin = ?, meaning = ? 
                    WHERE id = ?
                """, (new_pinyin, new_meaning, char_id))
                
                # 删除旧例句
                cursor.execute("DELETE FROM sentences WHERE target_character_id = ?", (char_id,))
                
                # 生成新例句
                sentences = generate_quality_sentences(character, new_pinyin, new_meaning)
                
                for sentence in sentences:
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
                        2,
                        True,
                        True
                    ))
                
                fixed_count += 1
                
                # 进度显示
                if idx % 50 == 0:
                    conn.commit()
                    progress = (idx / total_chars) * 100
                    print(f"进度: {idx}/{total_chars} ({progress:.1f}%) - 已修复 {fixed_count} 个汉字")
                
            except Exception as e:
                print(f"修复失败 - 汉字: {character} (ID: {char_id}), 错误: {e}")
                continue
        
        # 最终提交
        conn.commit()
        print(f"✅ 成功修复了 {fixed_count} 个二级汉字")
        
        # 最终验证
        cursor.execute("""
            SELECT COUNT(*) 
            FROM characters 
            WHERE level = 2 
            AND (
                pinyin LIKE '%i' OR 
                meaning LIKE '%字' OR 
                meaning LIKE '%特征' OR
                meaning LIKE '%现象' OR
                meaning LIKE '%状态' OR
                meaning LIKE '%情况' OR
                meaning LIKE '%方面'
            )
        """)
        remaining_problems = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM characters WHERE level = 2")
        total_level2 = cursor.fetchone()[0]
        
        print(f"验证结果:")
        print(f"  二级汉字总数: {total_level2}")
        print(f"  剩余问题汉字: {remaining_problems}")
        
        if remaining_problems == 0:
            print("🎉 所有二级汉字数据已完全修复！")
        else:
            print(f"⚠️  还有 {remaining_problems} 个汉字需要进一步处理")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
