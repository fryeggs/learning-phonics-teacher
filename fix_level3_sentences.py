#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为三级汉字添加例句数据
"""

import sqlite3
import json
from pathlib import Path

# 数据库路径
DB_PATH = "backend/app/database/hanzi_learning.db"

# 为三级汉字生成例句的智能模板
def generate_sentences_for_character(character, pinyin, meaning):
    """为指定汉字生成3个例句"""
    
    # 基于汉字含义生成合适的例句
    sentences = []
    
    # 根据汉字的含义和常用搭配生成相关例句
    meaning_lower = meaning.lower() if meaning else ""
    
    # 高级动词类汉字
    if any(word in meaning_lower for word in ["创", "建", "造", "制", "研", "究", "发", "展", "管", "理", "组", "织", "计", "划", "设", "计", "分", "析", "评", "估"]):
        sentences = [
            {"chinese": f"我们需要{character}新的方法。", "pinyin": f"wǒ men xū yào {pinyin} xīn de fāng fǎ.", "english": f"We need to {meaning.split('；')[0] if '；' in meaning else meaning} new methods."},
            {"chinese": f"他正在{character}这个项目。", "pinyin": f"tā zhèng zài {pinyin} zhè gè xiàng mù.", "english": f"He is {meaning.split('；')[0] if '；' in meaning else meaning} this project."},
            {"chinese": f"公司决定{character}新产品。", "pinyin": f"gōng sī jué dìng {pinyin} xīn chǎn pǐn.", "english": f"The company decided to {meaning.split('；')[0] if '；' in meaning else meaning} new products."}
        ]
    
    # 抽象概念类汉字
    elif any(word in meaning_lower for word in ["思", "想", "念", "考", "虑", "理", "解", "知", "识", "智", "慧", "文", "化", "精", "神", "意", "义", "价", "值"]):
        sentences = [
            {"chinese": f"这种{character}很深刻。", "pinyin": f"zhè zhǒng {pinyin} hěn shēn kè.", "english": f"This kind of {meaning.split('；')[0] if '；' in meaning else meaning} is very profound."},
            {"chinese": f"我们要培养{character}能力。", "pinyin": f"wǒ men yào péi yǎng {pinyin} néng lì.", "english": f"We should cultivate {meaning.split('；')[0] if '；' in meaning else meaning} ability."},
            {"chinese": f"{character}对社会很重要。", "pinyin": f"{pinyin} duì shè huì hěn zhòng yào.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} is very important to society."}
        ]
    
    # 科技相关汉字
    elif any(word in meaning_lower for word in ["技", "术", "科", "学", "电", "脑", "网", "络", "信", "息", "数", "据", "系", "统", "软", "件", "硬", "件"]):
        sentences = [
            {"chinese": f"现代{character}发展很快。", "pinyin": f"xiàn dài {pinyin} fā zhǎn hěn kuài.", "english": f"Modern {meaning.split('；')[0] if '；' in meaning else meaning} develops very quickly."},
            {"chinese": f"我们学习{character}知识。", "pinyin": f"wǒ men xué xí {pinyin} zhī shi.", "english": f"We study {meaning.split('；')[0] if '；' in meaning else meaning} knowledge."},
            {"chinese": f"{character}改变了生活。", "pinyin": f"{pinyin} gǎi biàn le shēng huó.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} has changed life."}
        ]
    
    # 经济商业类汉字
    elif any(word in meaning_lower for word in ["经", "济", "商", "业", "市", "场", "贸", "易", "投", "资", "金", "融", "银", "行", "企", "业", "公", "司"]):
        sentences = [
            {"chinese": f"这个{character}很重要。", "pinyin": f"zhè gè {pinyin} hěn zhòng yào.", "english": f"This {meaning.split('；')[0] if '；' in meaning else meaning} is very important."},
            {"chinese": f"国家发展{character}。", "pinyin": f"guó jiā fā zhǎn {pinyin}.", "english": f"The country develops {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"{character}影响很大。", "pinyin": f"{pinyin} yǐng xiǎng hěn dà.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} has great influence."}
        ]
    
    # 政治法律类汉字
    elif any(word in meaning_lower for word in ["政", "治", "法", "律", "权", "利", "义", "务", "责", "任", "制", "度", "规", "则", "条", "例"]):
        sentences = [
            {"chinese": f"我们要遵守{character}。", "pinyin": f"wǒ men yào zūn shǒu {pinyin}.", "english": f"We should abide by {meaning.split('；')[0] if '；' in meaning else meaning}."},
            {"chinese": f"{character}保护人民。", "pinyin": f"{pinyin} bǎo hù rén mín.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} protects the people."},
            {"chinese": f"建立完善的{character}。", "pinyin": f"jiàn lì wán shàn de {pinyin}.", "english": f"Establish a perfect {meaning.split('；')[0] if '；' in meaning else meaning}."}
        ]
    
    # 艺术文学类汉字
    elif any(word in meaning_lower for word in ["艺", "术", "文", "学", "诗", "歌", "音", "乐", "画", "画", "书", "法", "舞", "蹈", "戏", "剧"]):
        sentences = [
            {"chinese": f"我喜欢{character}作品。", "pinyin": f"wǒ xǐ huan {pinyin} zuò pǐn.", "english": f"I like {meaning.split('；')[0] if '；' in meaning else meaning} works."},
            {"chinese": f"{character}很有魅力。", "pinyin": f"{pinyin} hěn yǒu mèi lì.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} is very charming."},
            {"chinese": f"学习{character}很有趣。", "pinyin": f"xué xí {pinyin} hěn yǒu qù.", "english": f"Learning {meaning.split('；')[0] if '；' in meaning else meaning} is very interesting."}
        ]
    
    # 自然环境类汉字
    elif any(word in meaning_lower for word in ["环", "境", "自", "然", "生", "态", "气", "候", "天", "气", "地", "理", "山", "水", "森", "林"]):
        sentences = [
            {"chinese": f"保护{character}很重要。", "pinyin": f"bǎo hù {pinyin} hěn zhòng yào.", "english": f"Protecting {meaning.split('；')[0] if '；' in meaning else meaning} is very important."},
            {"chinese": f"{character}影响生活。", "pinyin": f"{pinyin} yǐng xiǎng shēng huó.", "english": f"{meaning.split('；')[0] if '；' in meaning else meaning} affects life."},
            {"chinese": f"我们热爱{character}。", "pinyin": f"wǒ men rè ài {pinyin}.", "english": f"We love {meaning.split('；')[0] if '；' in meaning else meaning}."}
        ]
    
    # 通用高级例句模板
    else:
        # 提取含义的第一部分作为主要含义
        main_meaning = meaning.split('；')[0] if '；' in meaning else meaning
        main_meaning = main_meaning.split('，')[0] if '，' in main_meaning else main_meaning
        
        sentences = [
            {"chinese": f"{character}是一个重要概念。", "pinyin": f"{pinyin} shì yī gè zhòng yào gài niàn.", "english": f"{character} is an important concept."},
            {"chinese": f"深入理解{character}的含义。", "pinyin": f"shēn rù lǐ jiě {pinyin} de hán yì.", "english": f"Deeply understand the meaning of {character}."},
            {"chinese": f"在实践中运用{character}。", "pinyin": f"zài shí jiàn zhōng yùn yòng {pinyin}.", "english": f"Apply {character} in practice."}
        ]
    
    return sentences

def main():
    """主函数"""
    print("开始为三级汉字添加例句数据...")
    
    # 连接数据库
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # 获取所有三级汉字
        cursor.execute("""
            SELECT id, character, pinyin, meaning 
            FROM characters 
            WHERE level = 3 
            ORDER BY id
        """)
        
        level3_chars = cursor.fetchall()
        print(f"找到 {len(level3_chars)} 个三级汉字")
        
        # 检查已有例句数量
        cursor.execute("""
            SELECT COUNT(*) 
            FROM sentences s 
            JOIN characters c ON s.target_character_id = c.id 
            WHERE c.level = 3
        """)
        existing_sentences = cursor.fetchone()[0]
        print(f"现有三级汉字例句数量: {existing_sentences}")
        
        if existing_sentences >= len(level3_chars) * 3:
            print(f"三级汉字已有足够例句({existing_sentences})，跳过生成")
            return
        elif existing_sentences > 0:
            print(f"发现已有 {existing_sentences} 个例句，将继续添加剩余例句")
        
        # 为每个三级汉字生成例句
        added_count = 0
        total_chars = len(level3_chars)
        
        for idx, (char_id, character, pinyin, meaning) in enumerate(level3_chars, 1):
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
                        3,  # 三级难度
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
        print(f"✅ 成功为三级汉字添加了 {added_count} 个例句")
        
        # 验证结果
        cursor.execute("""
            SELECT COUNT(*) 
            FROM sentences s 
            JOIN characters c ON s.target_character_id = c.id 
            WHERE c.level = 3
        """)
        final_count = cursor.fetchone()[0]
        print(f"验证：现在三级汉字共有 {final_count} 个例句")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    main()
