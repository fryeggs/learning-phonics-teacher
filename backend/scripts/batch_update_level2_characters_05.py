#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第五批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五批二级汉字数据（常用汉字）
BATCH_L2_05_CHARACTERS = {
    # 常用二级汉字
    "幢": {"pinyin": "zhuàng", "meaning": "幢幢；建筑物"},
    "墨": {"pinyin": "mò", "meaning": "墨水；墨汁"},
    "镇": {"pinyin": "zhèn", "meaning": "镇压；城镇"},
    "镐": {"pinyin": "gǎo", "meaning": "镐京；古都"},
    "镑": {"pinyin": "bàng", "meaning": "英镑；货币"},
    "靠": {"pinyin": "kào", "meaning": "靠近；依靠"},
    "稽": {"pinyin": "jī", "meaning": "稽查；考核"},
    "稻": {"pinyin": "dào", "meaning": "稻谷；水稻"},
    "黎": {"pinyin": "lí", "meaning": "黎明；黎族"},
    "稿": {"pinyin": "gǎo", "meaning": "稿件；草稿"},
    "稼": {"pinyin": "jià", "meaning": "庄稼；农作物"},
    "箱": {"pinyin": "xiāng", "meaning": "箱子；行李箱"},
    "篓": {"pinyin": "lǒu", "meaning": "篓子；竹篓"},
    "箭": {"pinyin": "jiàn", "meaning": "箭头；弓箭"},
    "篇": {"pinyin": "piān", "meaning": "篇章；文章"},
    "僵": {"pinyin": "jiāng", "meaning": "僵硬；僵持"},
    "僻": {"pinyin": "pì", "meaning": "偏僻；僻静"},
    "德": {"pinyin": "dé", "meaning": "德行；品德"},
    "艘": {"pinyin": "sōu", "meaning": "艘船；量词"},
    "鲤": {"pinyin": "lǐ", "meaning": "鲤鱼；鱼类"},
    "鲫": {"pinyin": "jì", "meaning": "鲫鱼；鱼类"},
    "熟": {"pinyin": "shú", "meaning": "熟悉；成熟"},
    "摩": {"pinyin": "mó", "meaning": "摩擦；按摩"},
    "褒": {"pinyin": "bāo", "meaning": "褒奖；表扬"},
    "瘪": {"pinyin": "biē", "meaning": "瘪三；干瘪"},
    "瘤": {"pinyin": "liú", "meaning": "肿瘤；瘤子"},
    "瘫": {"pinyin": "tān", "meaning": "瘫痪；瘫软"},
    "凛": {"pinyin": "lǐn", "meaning": "凛冽；严寒"},
    "颜": {"pinyin": "yán", "meaning": "颜色；容颜"},
    "毅": {"pinyin": "yì", "meaning": "毅力；坚毅"},
    "糊": {"pinyin": "hú", "meaning": "糊涂；糊状"},
    "遵": {"pinyin": "zūn", "meaning": "遵守；遵循"},
    "憋": {"pinyin": "biē", "meaning": "憋气；憋闷"},
    "潜": {"pinyin": "qián", "meaning": "潜水；潜伏"},
    "澎": {"pinyin": "péng", "meaning": "澎湃；汹涌"},
    "潮": {"pinyin": "cháo", "meaning": "潮水；潮流"},
    "潭": {"pinyin": "tán", "meaning": "水潭；深潭"},
    "鲨": {"pinyin": "shā", "meaning": "鲨鱼；海鱼"},
    "澳": {"pinyin": "ào", "meaning": "澳洲；海湾"},
    "潘": {"pinyin": "pān", "meaning": "潘姓；姓氏"},
    "澈": {"pinyin": "chè", "meaning": "清澈；透明"},
    "澜": {"pinyin": "lán", "meaning": "波澜；水波"},
    "澄": {"pinyin": "chéng", "meaning": "澄清；清澄"},
    "懂": {"pinyin": "dǒng", "meaning": "懂得；明白"},
    "憔": {"pinyin": "qiáo", "meaning": "憔悴；消瘦"},
    "懊": {"pinyin": "ào", "meaning": "懊悔；后悔"},
    "憎": {"pinyin": "zēng", "meaning": "憎恨；厌恶"},
    "额": {"pinyin": "é", "meaning": "额头；数额"},
    "翩": {"pinyin": "piān", "meaning": "翩翩；轻盈"},
    "褥": {"pinyin": "rù", "meaning": "褥子；垫子"},
    "谴": {"pinyin": "qiǎn", "meaning": "谴责；责备"},
    "鹤": {"pinyin": "hè", "meaning": "仙鹤；鸟类"},
    "憨": {"pinyin": "hān", "meaning": "憨厚；老实"},
    "慰": {"pinyin": "wèi", "meaning": "安慰；慰问"},
    "劈": {"pinyin": "pī", "meaning": "劈开；劈柴"},
    "履": {"pinyin": "lǚ", "meaning": "履行；鞋履"},
    "豫": {"pinyin": "yù", "meaning": "豫州；河南"},
    "缭": {"pinyin": "liáo", "meaning": "缭绕；环绕"},
    "撼": {"pinyin": "hàn", "meaning": "撼动；震撼"},
    "擂": {"pinyin": "léi", "meaning": "擂鼓；擂台"},
    "操": {"pinyin": "cāo", "meaning": "操作；操心"},
    "擅": {"pinyin": "shàn", "meaning": "擅长；擅自"},
    "燕": {"pinyin": "yàn", "meaning": "燕子；燕国"},
    "蕾": {"pinyin": "lěi", "meaning": "花蕾；蓓蕾"},
    "薯": {"pinyin": "shǔ", "meaning": "薯类；红薯"},
    "薛": {"pinyin": "xuē", "meaning": "薛姓；姓氏"},
    "薇": {"pinyin": "wēi", "meaning": "薇草；蔷薇"},
    "擎": {"pinyin": "qíng", "meaning": "擎举；举起"},
    "薪": {"pinyin": "xīn", "meaning": "薪水；柴薪"},
    "薄": {"pinyin": "báo", "meaning": "薄片；单薄"},
    "颠": {"pinyin": "diān", "meaning": "颠倒；山颠"},
    "翰": {"pinyin": "hàn", "meaning": "翰墨；文翰"},
    "橱": {"pinyin": "chú", "meaning": "橱柜；厨橱"},
    "橙": {"pinyin": "chéng", "meaning": "橙子；橙色"},
    "橘": {"pinyin": "jú", "meaning": "橘子；柑橘"},
    "整": {"pinyin": "zhěng", "meaning": "整齐；整理"},
    "融": {"pinyin": "róng", "meaning": "融化；融合"},
    "瓢": {"pinyin": "piáo", "meaning": "瓢虫；水瓢"},
    "醒": {"pinyin": "xǐng", "meaning": "醒悟；清醒"},
    "霍": {"pinyin": "huò", "meaning": "霍姓；霍然"},
    "霎": {"pinyin": "shà", "meaning": "霎时；瞬间"},
    "辙": {"pinyin": "zhé", "meaning": "车辙；轨迹"},
    "冀": {"pinyin": "jì", "meaning": "冀州；希冀"},
    "餐": {"pinyin": "cān", "meaning": "餐厅；用餐"},
    "踱": {"pinyin": "duó", "meaning": "踱步；慢走"},
    "蹄": {"pinyin": "tí", "meaning": "蹄子；马蹄"},
    "蹂": {"pinyin": "róu", "meaning": "蹂躏；践踏"},
    "蟆": {"pinyin": "má", "meaning": "蛤蟆；青蛙"},
    "螃": {"pinyin": "páng", "meaning": "螃蟹；甲壳"},
    "鹦": {"pinyin": "yīng", "meaning": "鹦鹉；鸟类"},
    "赠": {"pinyin": "zèng", "meaning": "赠送；赠品"},
    "默": {"pinyin": "mò", "meaning": "默认；沉默"},
    "黔": {"pinyin": "qián", "meaning": "黔州；贵州"},
    "镜": {"pinyin": "jìng", "meaning": "镜子；眼镜"},
    "赞": {"pinyin": "zàn", "meaning": "赞美；称赞"},
    "穆": {"pinyin": "mù", "meaning": "穆姓；庄穆"},
    "篮": {"pinyin": "lán", "meaning": "篮子；篮球"},
    "篡": {"pinyin": "cuàn", "meaning": "篡夺；篡改"},
    "篷": {"pinyin": "péng", "meaning": "篷布；帐篷"},
    "篱": {"pinyin": "lí", "meaning": "篱笆；栅栏"},
    "簇": {"pinyin": "cù", "meaning": "簇拥；花簇"},
    "簸": {"pinyin": "bò", "meaning": "簸箕；簸动"},
    "簿": {"pinyin": "bù", "meaning": "簿册；账簿"},
    "籍": {"pinyin": "jí", "meaning": "籍贯；书籍"},
    "粮": {"pinyin": "liáng", "meaning": "粮食；口粮"},
    "糙": {"pinyin": "cāo", "meaning": "糙米；粗糙"},
    "糖": {"pinyin": "táng", "meaning": "糖果；白糖"},
    "糕": {"pinyin": "gāo", "meaning": "糕点；蛋糕"},
    "糟": {"pinyin": "zāo", "meaning": "糟糕；酒糟"},
    "糠": {"pinyin": "kāng", "meaning": "糠秕；米糠"},
    "糯": {"pinyin": "nuò", "meaning": "糯米；黏米"},
    "糸": {"pinyin": "mì", "meaning": "糸部；丝线"},
    "糺": {"pinyin": "jiū", "meaning": "糺纠；纠正"},
    "紀": {"pinyin": "jì", "meaning": "紀录；记录"},
    "紂": {"pinyin": "zhòu", "meaning": "紂王；暴君"},
    "約": {"pinyin": "yuē", "meaning": "約定；约束"},
}

def batch_update_level2_characters_05():
    """第五批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_05_CHARACTERS.items():
            # 检查汉字是否存在于二级汉字中
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 2",
                (character,)
            )
            result = cursor.fetchone()
            
            if result:
                # 检查是否已有数据
                cursor.execute(
                    "SELECT pinyin, meaning FROM characters WHERE character = ? AND level = 2",
                    (character,)
                )
                existing = cursor.fetchone()
                
                if not existing[0] or not existing[1]:  # 如果拼音或含义为空
                    # 更新拼音和含义
                    cursor.execute(
                        "UPDATE characters SET pinyin = ?, meaning = ? WHERE character = ? AND level = 2",
                        (data["pinyin"], data["meaning"], character)
                    )
                    updated_count += 1
                    print(f"更新: {character} - {data['pinyin']} - {data['meaning']}")
        
        # 提交更改
        conn.commit()
        print(f"\n成功更新了 {updated_count} 个二级汉字的数据")
        
        # 检查更新后的统计
        cursor.execute('''
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
            COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning
        FROM characters 
        WHERE level = 2
        ''')
        
        result = cursor.fetchone()
        print(f"\n二级汉字更新后统计:")
        print(f"二级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第五批批量更新二级汉字数据...")
    success = batch_update_level2_characters_05()
    if success:
        print("第五批二级汉字批量更新完成！")
    else:
        print("第五批二级汉字批量更新失败！")
