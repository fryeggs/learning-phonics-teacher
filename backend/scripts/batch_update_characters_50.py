#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第五十批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五十批常用汉字数据
BATCH_50_CHARACTERS = {
    # 实际存在的一级汉字
    "曹": {"pinyin": "cáo", "meaning": "曹操；姓氏"},
    "副": {"pinyin": "fù", "meaning": "副手；副的"},
    "酝": {"pinyin": "yùn", "meaning": "酝酿；发酵"},
    "酗": {"pinyin": "xù", "meaning": "酗酒；贪酒"},
    "厢": {"pinyin": "xiāng", "meaning": "厢房；车厢"},
    "戚": {"pinyin": "qī", "meaning": "亲戚；忧戚"},
    "奢": {"pinyin": "shē", "meaning": "奢侈；奢华"},
    "盔": {"pinyin": "kuī", "meaning": "头盔；铠甲"},
    "聋": {"pinyin": "lóng", "meaning": "聋哑；耳聋"},
    "袭": {"pinyin": "xí", "meaning": "袭击；偷袭"},
    "盛": {"pinyin": "shèng", "meaning": "盛大；兴盛"},
    "匾": {"pinyin": "biǎn", "meaning": "匾额；牌匾"},
    "辅": {"pinyin": "fǔ", "meaning": "辅助；辅导"},
    "颅": {"pinyin": "lú", "meaning": "头颅；颅骨"},
    "雀": {"pinyin": "què", "meaning": "麻雀；鸟雀"},
    "匙": {"pinyin": "chí", "meaning": "钥匙；汤匙"},
    "悬": {"pinyin": "xuán", "meaning": "悬挂；悬念"},
    "曼": {"pinyin": "màn", "meaning": "曼妙；优美"},
    "晦": {"pinyin": "huì", "meaning": "晦暗；晦涩"},
    "趾": {"pinyin": "zhǐ", "meaning": "脚趾；足趾"},
    "略": {"pinyin": "lüè", "meaning": "略微；策略"},
    "蚯": {"pinyin": "qiū", "meaning": "蚯蚓；虫名"},
    "蛀": {"pinyin": "zhù", "meaning": "蛀虫；蛀牙"},
    "鄂": {"pinyin": "è", "meaning": "鄂州；湖北"},
    "崖": {"pinyin": "yá", "meaning": "悬崖；山崖"},
    "崭": {"pinyin": "zhǎn", "meaning": "崭新；突出"},
    "逻": {"pinyin": "luó", "meaning": "逻辑；巡逻"},
    "崔": {"pinyin": "cuī", "meaning": "崔姓；高峻"},
    "帷": {"pinyin": "wéi", "meaning": "帷幕；帐帷"},
    "崛": {"pinyin": "jué", "meaning": "崛起；突起"},
    "婴": {"pinyin": "yīng", "meaning": "婴儿；幼儿"},
    "铐": {"pinyin": "kào", "meaning": "手铐；铐住"},
    "铛": {"pinyin": "dāng", "meaning": "铛铛；锅铛"},
    "铭": {"pinyin": "míng", "meaning": "铭记；铭文"},
    "矫": {"pinyin": "jiǎo", "meaning": "矫正；矫健"},
    "秸": {"pinyin": "jiē", "meaning": "秸秆；稻秸"},
    "犁": {"pinyin": "lí", "meaning": "犁田；耕犁"},
    "秽": {"pinyin": "huì", "meaning": "污秽；肮脏"},
    "笼": {"pinyin": "lóng", "meaning": "笼子；鸟笼"},
    "笙": {"pinyin": "shēng", "meaning": "笙箫；乐器"},
    "敏": {"pinyin": "mǐn", "meaning": "敏感；敏捷"},
    "偿": {"pinyin": "cháng", "meaning": "偿还；补偿"},
    "偎": {"pinyin": "wēi", "meaning": "偎依；靠近"},
    "偷": {"pinyin": "tōu", "meaning": "偷盗；偷窃"},
    "您": {"pinyin": "nín", "meaning": "您好；敬称"},
    "偏": {"pinyin": "piān", "meaning": "偏向；偏爱"},
    "兜": {"pinyin": "dōu", "meaning": "兜风；口袋"},
    "衅": {"pinyin": "xìn", "meaning": "衅端；争端"},
    "徘": {"pinyin": "pái", "meaning": "徘徊；来回"},
    "徙": {"pinyin": "xǐ", "meaning": "迁徙；搬迁"},
    "衔": {"pinyin": "xián", "meaning": "衔接；含着"},
    "舶": {"pinyin": "bó", "meaning": "船舶；轮船"},
    "舵": {"pinyin": "duò", "meaning": "舵手；船舵"},
    "敛": {"pinyin": "liǎn", "meaning": "收敛；敛财"},
    "欲": {"pinyin": "yù", "meaning": "欲望；想要"},
    "脖": {"pinyin": "bó", "meaning": "脖子；颈部"},
    "脯": {"pinyin": "fǔ", "meaning": "肉脯；胸脯"},
    "豚": {"pinyin": "tún", "meaning": "豚鼠；小猪"},
    "逸": {"pinyin": "yì", "meaning": "逸出；安逸"},
    "猜": {"pinyin": "cāi", "meaning": "猜测；猜想"},
    "猎": {"pinyin": "liè", "meaning": "猎人；打猎"},
    "凰": {"pinyin": "huáng", "meaning": "凤凰；神鸟"},
    "猖": {"pinyin": "chāng", "meaning": "猖狂；放肆"},
    "猛": {"pinyin": "měng", "meaning": "猛烈；勇猛"},
    "祭": {"pinyin": "jì", "meaning": "祭祀；祭奠"},
    "馅": {"pinyin": "xiàn", "meaning": "馅料；包子馅"},
    "凑": {"pinyin": "còu", "meaning": "凑合；凑数"},
    "烹": {"pinyin": "pēng", "meaning": "烹饪；烹调"},
    "庶": {"pinyin": "shù", "meaning": "庶民；众多"},
    "庵": {"pinyin": "ān", "meaning": "庵堂；小庙"},
    "痒": {"pinyin": "yǎng", "meaning": "痒痒；发痒"},
    "痕": {"pinyin": "hén", "meaning": "痕迹；伤痕"},
    "盗": {"pinyin": "dào", "meaning": "盗贼；偷盗"},
    "竟": {"pinyin": "jìng", "meaning": "竟然；居然"},
    "旋": {"pinyin": "xuán", "meaning": "旋转；回旋"},
    "率": {"pinyin": "lǜ", "meaning": "效率；比率"},
    "阎": {"pinyin": "yán", "meaning": "阎王；姓氏"},
    "阐": {"pinyin": "chǎn", "meaning": "阐述；阐明"},
    "羚": {"pinyin": "líng", "meaning": "羚羊；动物"},
    "粘": {"pinyin": "zhān", "meaning": "粘贴；黏性"},
    "粒": {"pinyin": "lì", "meaning": "颗粒；粒子"},
    "焊": {"pinyin": "hàn", "meaning": "焊接；电焊"},
    "焕": {"pinyin": "huàn", "meaning": "焕发；焕然"},
    "添": {"pinyin": "tiān", "meaning": "添加；增添"},
    "鸿": {"pinyin": "hóng", "meaning": "鸿雁；鸿运"},
    "淋": {"pinyin": "lín", "meaning": "淋雨；淋湿"},
    "涯": {"pinyin": "yá", "meaning": "天涯；边涯"},
    "淹": {"pinyin": "yān", "meaning": "淹没；淹死"},
    "渠": {"pinyin": "qú", "meaning": "渠道；沟渠"},
    "渐": {"pinyin": "jiàn", "meaning": "渐渐；逐渐"},
    "淑": {"pinyin": "shū", "meaning": "淑女；贤淑"},
    "淌": {"pinyin": "tǎng", "meaning": "淌水；流淌"},
    "淮": {"pinyin": "huái", "meaning": "淮河；河名"},
    "淆": {"pinyin": "xiáo", "meaning": "混淆；淆乱"},
    "渊": {"pinyin": "yuān", "meaning": "深渊；渊博"},
    "淫": {"pinyin": "yín", "meaning": "淫乱；过度"},
    "渔": {"pinyin": "yú", "meaning": "渔民；捕鱼"},
    "淘": {"pinyin": "táo", "meaning": "淘汰；淘气"},
    "淳": {"pinyin": "chún", "meaning": "淳朴；纯厚"},
    "淤": {"pinyin": "yū", "meaning": "淤泥；淤积"},
}

def batch_update_characters_50():
    """第五十批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_50_CHARACTERS.items():
            # 检查汉字是否存在于一级汉字中
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 1",
                (character,)
            )
            result = cursor.fetchone()
            
            if result:
                # 检查是否已有数据
                cursor.execute(
                    "SELECT pinyin, meaning FROM characters WHERE character = ? AND level = 1",
                    (character,)
                )
                existing = cursor.fetchone()
                
                if not existing[0] or not existing[1]:  # 如果拼音或含义为空
                    # 更新拼音和含义
                    cursor.execute(
                        "UPDATE characters SET pinyin = ?, meaning = ? WHERE character = ? AND level = 1",
                        (data["pinyin"], data["meaning"], character)
                    )
                    updated_count += 1
                    print(f"更新: {character} - {data['pinyin']} - {data['meaning']}")
        
        # 提交更改
        conn.commit()
        print(f"\n成功更新了 {updated_count} 个一级汉字的数据")
        
        # 检查更新后的统计
        cursor.execute('''
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
            COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning
        FROM characters 
        WHERE level = 1
        ''')
        
        result = cursor.fetchone()
        print(f"\n更新后统计:")
        print(f"一级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第五十批批量更新一级汉字数据...")
    success = batch_update_characters_50()
    if success:
        print("第五十批批量更新完成！")
    else:
        print("第五十批批量更新失败！")
