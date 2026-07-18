#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第五十一批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第五十一批常用汉字数据
BATCH_51_CHARACTERS = {
    # 实际存在的一级汉字
    "淀": {"pinyin": "diàn", "meaning": "淀粉；沉淀"},
    "涮": {"pinyin": "shuàn", "meaning": "涮锅；涮肉"},
    "涵": {"pinyin": "hán", "meaning": "涵养；包涵"},
    "婆": {"pinyin": "pó", "meaning": "婆婆；老婆"},
    "渗": {"pinyin": "shèn", "meaning": "渗透；渗漏"},
    "寇": {"pinyin": "kòu", "meaning": "敌寇；盗寇"},
    "寅": {"pinyin": "yín", "meaning": "寅时；地支"},
    "寄": {"pinyin": "jì", "meaning": "寄信；寄托"},
    "寂": {"pinyin": "jì", "meaning": "寂静；寂寞"},
    "宿": {"pinyin": "sù", "meaning": "住宿；宿舍"},
    "窒": {"pinyin": "zhì", "meaning": "窒息；阻塞"},
    "窑": {"pinyin": "yáo", "meaning": "窑洞；陶窑"},
    "谋": {"pinyin": "móu", "meaning": "谋划；计谋"},
    "谍": {"pinyin": "dié", "meaning": "间谍；特务"},
    "袱": {"pinyin": "fú", "meaning": "包袱；负担"},
    "祷": {"pinyin": "dǎo", "meaning": "祷告；祈祷"},
    "祸": {"pinyin": "huò", "meaning": "祸害；灾祸"},
    "谓": {"pinyin": "wèi", "meaning": "谓语；所谓"},
    "谚": {"pinyin": "yàn", "meaning": "谚语；俗语"},
    "谜": {"pinyin": "mí", "meaning": "谜语；谜团"},
    "逮": {"pinyin": "dǎi", "meaning": "逮捕；抓捕"},
    "尉": {"pinyin": "wèi", "meaning": "尉官；校尉"},
    "屠": {"pinyin": "tú", "meaning": "屠杀；屠夫"},
    "隋": {"pinyin": "suí", "meaning": "隋朝；朝代"},
    "堕": {"pinyin": "duò", "meaning": "堕落；坠落"},
    "隅": {"pinyin": "yú", "meaning": "角隅；一隅"},
    "隆": {"pinyin": "lóng", "meaning": "隆重；兴隆"},
    "婚": {"pinyin": "hūn", "meaning": "婚姻；结婚"},
    "婶": {"pinyin": "shěn", "meaning": "婶婶；叔母"},
    "婉": {"pinyin": "wǎn", "meaning": "婉转；委婉"},
    "颇": {"pinyin": "pō", "meaning": "颇为；相当"},
    "绰": {"pinyin": "chuò", "meaning": "绰号；宽绰"},
    "维": {"pinyin": "wéi", "meaning": "维护；维持"},
    "绵": {"pinyin": "mián", "meaning": "绵羊；连绵"},
    "绷": {"pinyin": "bēng", "meaning": "绷带；绷紧"},
    "综": {"pinyin": "zōng", "meaning": "综合；综述"},
    "绽": {"pinyin": "zhàn", "meaning": "绽放；裂开"},
    "缀": {"pinyin": "zhuì", "meaning": "缀补；点缀"},
    "巢": {"pinyin": "cháo", "meaning": "鸟巢；巢穴"},
    "琳": {"pinyin": "lín", "meaning": "琳琅；美玉"},
    "琢": {"pinyin": "zhuó", "meaning": "琢磨；雕琢"},
    "琼": {"pinyin": "qióng", "meaning": "琼浆；美玉"},
    "斑": {"pinyin": "bān", "meaning": "斑点；斑马"},
    "替": {"pinyin": "tì", "meaning": "替代；代替"},
    "堪": {"pinyin": "kān", "meaning": "堪称；能够"},
    "堰": {"pinyin": "yàn", "meaning": "堰塞；水坝"},
    "趁": {"pinyin": "chèn", "meaning": "趁机；趁早"},
    "趋": {"pinyin": "qū", "meaning": "趋势；趋向"},
    "堤": {"pinyin": "dī", "meaning": "堤坝；河堤"},
    "博": {"pinyin": "bó", "meaning": "博士；博大"},
    "裁": {"pinyin": "cái", "meaning": "裁判；裁缝"},
    "斯": {"pinyin": "sī", "meaning": "斯文；这个"},
    "葫": {"pinyin": "hú", "meaning": "葫芦；瓢"},
    "惹": {"pinyin": "rě", "meaning": "惹事；招惹"},
    "葬": {"pinyin": "zàng", "meaning": "葬礼；埋葬"},
    "募": {"pinyin": "mù", "meaning": "募集；招募"},
    "葛": {"pinyin": "gé", "meaning": "葛藤；姓氏"},
    "董": {"pinyin": "dǒng", "meaning": "董事；姓氏"},
    "蒋": {"pinyin": "jiǎng", "meaning": "蒋姓；姓氏"},
    "蒂": {"pinyin": "dì", "meaning": "花蒂；根蒂"},
    "韩": {"pinyin": "hán", "meaning": "韩国；姓氏"},
    "辜": {"pinyin": "gū", "meaning": "辜负；无辜"},
    "葵": {"pinyin": "kuí", "meaning": "葵花；向日葵"},
    "棒": {"pinyin": "bàng", "meaning": "棒子；很棒"},
    "棱": {"pinyin": "léng", "meaning": "棱角；边棱"},
    "棋": {"pinyin": "qí", "meaning": "棋子；下棋"},
    "焚": {"pinyin": "fén", "meaning": "焚烧；焚毁"},
    "棵": {"pinyin": "kē", "meaning": "棵树；量词"},
    "棍": {"pinyin": "gùn", "meaning": "棍子；木棍"},
    "椎": {"pinyin": "zhuī", "meaning": "椎骨；脊椎"},
    "棚": {"pinyin": "péng", "meaning": "棚子；大棚"},
    "棺": {"pinyin": "guān", "meaning": "棺材；棺木"},
    "榔": {"pinyin": "láng", "meaning": "榔头；槟榔"},
    "椭": {"pinyin": "tuǒ", "meaning": "椭圆；椭球"},
    "逼": {"pinyin": "bī", "meaning": "逼迫；逼近"},
    "粟": {"pinyin": "sù", "meaning": "粟米；小米"},
    "棘": {"pinyin": "jí", "meaning": "棘手；荆棘"},
    "酣": {"pinyin": "hān", "meaning": "酣睡；酣畅"},
    "酥": {"pinyin": "sū", "meaning": "酥脆；酥软"},
    "厦": {"pinyin": "shà", "meaning": "厦门；大厦"},
    "殖": {"pinyin": "zhí", "meaning": "殖民；繁殖"},
    "雄": {"pinyin": "xióng", "meaning": "雄性；英雄"},
    "颊": {"pinyin": "jiá", "meaning": "脸颊；面颊"},
    "雳": {"pinyin": "lì", "meaning": "霹雳；雷电"},
    "雅": {"pinyin": "yǎ", "meaning": "雅致；优雅"},
    "翘": {"pinyin": "qiào", "meaning": "翘起；翘首"},
    "凿": {"pinyin": "záo", "meaning": "凿子；凿洞"},
    "敞": {"pinyin": "chǎng", "meaning": "敞开；宽敞"},
    "棠": {"pinyin": "táng", "meaning": "海棠；棠梨"},
    "赏": {"pinyin": "shǎng", "meaning": "赏识；欣赏"},
    "睐": {"pinyin": "lài", "meaning": "青睐；看重"},
    "暑": {"pinyin": "shǔ", "meaning": "暑假；炎暑"},
    "最": {"pinyin": "zuì", "meaning": "最好；最多"},
    "晰": {"pinyin": "xī", "meaning": "清晰；明晰"},
    "鼎": {"pinyin": "dǐng", "meaning": "鼎盛；三足鼎"},
    "遏": {"pinyin": "è", "meaning": "遏制；阻止"},
    "晾": {"pinyin": "liàng", "meaning": "晾晒；晾干"},
    "景": {"pinyin": "jǐng", "meaning": "景色；风景"},
    "畴": {"pinyin": "chóu", "meaning": "畴昔；田畴"},
    "践": {"pinyin": "jiàn", "meaning": "践踏；实践"},
}

def batch_update_characters_51():
    """第五十一批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_51_CHARACTERS.items():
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
    print("开始第五十一批批量更新一级汉字数据...")
    success = batch_update_characters_51()
    if success:
        print("第五十一批批量更新完成！")
    else:
        print("第五十一批批量更新失败！")
