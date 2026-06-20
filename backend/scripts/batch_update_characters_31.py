#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十一批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十一批常用汉字数据
BATCH_31_CHARACTERS = {
    # 继续缺失列表的汉字
    "己": {"pinyin": "jǐ", "meaning": "自己；本身"},
    "巳": {"pinyin": "sì", "meaning": "巳时；地支"},
    "巴": {"pinyin": "bā", "meaning": "巴掌；尾巴"},
    "巷": {"pinyin": "xiàng", "meaning": "巷子；小巷"},
    "帝": {"pinyin": "dì", "meaning": "皇帝；帝王"},
    "帖": {"pinyin": "tiē", "meaning": "帖子；字帖"},
    "帘": {"pinyin": "lián", "meaning": "门帘；窗帘"},
    "帚": {"pinyin": "zhǒu", "meaning": "扫帚；清扫"},
    "帜": {"pinyin": "zhì", "meaning": "旗帜；标志"},
    "帧": {"pinyin": "zhēn", "meaning": "帧数；画面"},
    
    # 更多汉字
    "幅": {"pinyin": "fú", "meaning": "幅度；一幅"},
    "幌": {"pinyin": "huǎng", "meaning": "幌子；招牌"},
    "幔": {"pinyin": "màn", "meaning": "幔帐；帷幔"},
    "幕": {"pinyin": "mù", "meaning": "幕布；开幕"},
    "干": {"pinyin": "gàn", "meaning": "干活；树干"},
    "平": {"pinyin": "píng", "meaning": "平等；平静"},
    "年": {"pinyin": "nián", "meaning": "年龄；新年"},
    "并": {"pinyin": "bìng", "meaning": "并且；合并"},
    "幸": {"pinyin": "xìng", "meaning": "幸福；幸运"},
    "庄": {"pinyin": "zhuāng", "meaning": "庄园；村庄"},
    
    # 建筑类
    "庆": {"pinyin": "qìng", "meaning": "庆祝；庆典"},
    "庇": {"pinyin": "bì", "meaning": "庇护；保护"},
    "床": {"pinyin": "chuáng", "meaning": "床铺；河床"},
    "库": {"pinyin": "kù", "meaning": "仓库；库存"},
    "应": {"pinyin": "yīng", "meaning": "应该；回应"},
    "底": {"pinyin": "dǐ", "meaning": "底部；到底"},
    "庞": {"pinyin": "páng", "meaning": "庞大；巨大"},
    "废": {"pinyin": "fèi", "meaning": "废物；废弃"},
    "庙": {"pinyin": "miào", "meaning": "庙宇；寺庙"},
    "康": {"pinyin": "kāng", "meaning": "健康；安康"},
    
    # 情感类
    "庸": {"pinyin": "yōng", "meaning": "庸俗；平庸"},
    "廉": {"pinyin": "lián", "meaning": "廉洁；便宜"},
    "廊": {"pinyin": "láng", "meaning": "走廊；廊桥"},
    "弃": {"pinyin": "qì", "meaning": "放弃；抛弃"},
    "弄": {"pinyin": "nòng", "meaning": "弄清；搞"},
    "弊": {"pinyin": "bì", "meaning": "弊端；害处"},
    "弋": {"pinyin": "yì", "meaning": "弋猎；射猎"},
    "弌": {"pinyin": "yī", "meaning": "弌（一）；数字"},
    "弍": {"pinyin": "èr", "meaning": "弍（二）；数字"},
    "弎": {"pinyin": "sān", "meaning": "弎（三）；数字"},
    
    # 数字类
    "式": {"pinyin": "shì", "meaning": "方式；样式"},
    "弓": {"pinyin": "gōng", "meaning": "弓箭；弯曲"},
    "引": {"pinyin": "yǐn", "meaning": "引导；引起"},
    "弗": {"pinyin": "fú", "meaning": "弗如；不"},
    "弘": {"pinyin": "hóng", "meaning": "弘扬；宽广"},
    "弛": {"pinyin": "chí", "meaning": "弛缓；松弛"},
    "张": {"pinyin": "zhāng", "meaning": "张开；紧张"},
    "弥": {"pinyin": "mí", "meaning": "弥补；弥漫"},
    "弦": {"pinyin": "xián", "meaning": "弦乐；琴弦"},
    "弯": {"pinyin": "wān", "meaning": "弯曲；转弯"},
    
    # 形状类
    "弱": {"pinyin": "ruò", "meaning": "弱小；虚弱"},
    "强": {"pinyin": "qiáng", "meaning": "强大；强壮"},
    "归": {"pinyin": "guī", "meaning": "归来；归还"},
    "当": {"pinyin": "dāng", "meaning": "当时；应当"},
    "录": {"pinyin": "lù", "meaning": "记录；录音"},
    "彝": {"pinyin": "yí", "meaning": "彝族；彝器"},
    "彦": {"pinyin": "yàn", "meaning": "彦士；才德"},
    "彩": {"pinyin": "cǎi", "meaning": "彩色；色彩"},
    "彪": {"pinyin": "biāo", "meaning": "彪悍；勇猛"},
    "彬": {"pinyin": "bīn", "meaning": "彬彬；文雅"},
    
    # 文雅类
    "彭": {"pinyin": "péng", "meaning": "彭氏；姓氏"},
    "彰": {"pinyin": "zhāng", "meaning": "彰显；表彰"},
    "影": {"pinyin": "yǐng", "meaning": "影子；影响"},
    "役": {"pinyin": "yì", "meaning": "役使；服役"},
    "彻": {"pinyin": "chè", "meaning": "彻底；透彻"},
    "彼": {"pinyin": "bǐ", "meaning": "彼此；那个"},
    "往": {"pinyin": "wǎng", "meaning": "往来；过往"},
    "征": {"pinyin": "zhēng", "meaning": "征服；征收"},
    "径": {"pinyin": "jìng", "meaning": "径直；小径"},
    "待": {"pinyin": "dài", "meaning": "等待；对待"},
    
    # 行动类
    "很": {"pinyin": "hěn", "meaning": "很好；非常"},
    "律": {"pinyin": "lǜ", "meaning": "法律；纪律"},
    "後": {"pinyin": "hòu", "meaning": "後来；以後"},
    "徐": {"pinyin": "xú", "meaning": "徐徐；缓慢"},
    "徒": {"pinyin": "tú", "meaning": "徒弟；步行"},
    "得": {"pinyin": "dé", "meaning": "得到；获得"},
    "从": {"pinyin": "cóng", "meaning": "从来；跟从"},
    "御": {"pinyin": "yù", "meaning": "御驾；抵御"},
    "循": {"pinyin": "xún", "meaning": "循环；遵循"},
    "微": {"pinyin": "wēi", "meaning": "微小；微笑"},
    
    # 心理类
    "德": {"pinyin": "dé", "meaning": "品德；道德"},
    "心": {"pinyin": "xīn", "meaning": "心脏；心情"},
    "必": {"pinyin": "bì", "meaning": "必须；必要"},
    "忌": {"pinyin": "jì", "meaning": "忌讳；嫉妒"},
    "忍": {"pinyin": "rěn", "meaning": "忍耐；忍受"},
    "志": {"pinyin": "zhì", "meaning": "志向；意志"},
    "忘": {"pinyin": "wàng", "meaning": "忘记；遗忘"},
    "忙": {"pinyin": "máng", "meaning": "忙碌；繁忙"},
    "忠": {"pinyin": "zhōng", "meaning": "忠诚；忠实"},
    "忧": {"pinyin": "yōu", "meaning": "忧愁；担忧"},
    
    # 情绪类
    "快": {"pinyin": "kuài", "meaning": "快乐；快速"},
    "忽": {"pinyin": "hū", "meaning": "忽然；忽视"},
    "怀": {"pinyin": "huái", "meaning": "怀念；怀抱"},
    "态": {"pinyin": "tài", "meaning": "态度；状态"},
    "怎": {"pinyin": "zěn", "meaning": "怎么；怎样"},
    "怒": {"pinyin": "nù", "meaning": "愤怒；生气"},
    "怕": {"pinyin": "pà", "meaning": "害怕；恐怕"},
    "怖": {"pinyin": "bù", "meaning": "恐怖；害怕"},
    "思": {"pinyin": "sī", "meaning": "思考；思想"},
    "怠": {"pinyin": "dài", "meaning": "怠慢；懈怠"},
    
    # 思维类
    "急": {"pinyin": "jí", "meaning": "急忙；着急"},
    "性": {"pinyin": "xìng", "meaning": "性格；性质"},
    "怨": {"pinyin": "yuàn", "meaning": "怨恨；抱怨"},
    "怪": {"pinyin": "guài", "meaning": "奇怪；怪物"},
    "总": {"pinyin": "zǒng", "meaning": "总是；总计"},
    "恃": {"pinyin": "shì", "meaning": "恃强；依仗"},
    "恍": {"pinyin": "huǎng", "meaning": "恍然；恍惚"},
    "恐": {"pinyin": "kǒng", "meaning": "恐怕；恐惧"},
    "恕": {"pinyin": "shù", "meaning": "恕罪；宽恕"},
    "恢": {"pinyin": "huī", "meaning": "恢复；恢宏"},
    
    # 恢复类
    "恤": {"pinyin": "xù", "meaning": "恤金；抚恤"},
    "恨": {"pinyin": "hèn", "meaning": "仇恨；恨不得"},
    "恩": {"pinyin": "ēn", "meaning": "恩情；感恩"},
    "恭": {"pinyin": "gōng", "meaning": "恭敬；恭喜"},
    "息": {"pinyin": "xī", "meaning": "休息；利息"},
    "恰": {"pinyin": "qià", "meaning": "恰好；恰当"},
    "恳": {"pinyin": "kěn", "meaning": "恳求；诚恳"},
    "恶": {"pinyin": "è", "meaning": "恶劣；邪恶"},
    "恸": {"pinyin": "tòng", "meaning": "恸哭；悲痛"},
    "恹": {"pinyin": "yān", "meaning": "恹恹；病弱"},
    
    # 病弱类
    "恺": {"pinyin": "kǎi", "meaning": "恺悌；和乐"},
    "恻": {"pinyin": "cè", "meaning": "恻隐；同情"},
    "恼": {"pinyin": "nǎo", "meaning": "恼怒；烦恼"},
    "恽": {"pinyin": "yùn", "meaning": "恽氏；姓氏"},
    "悄": {"pinyin": "qiāo", "meaning": "悄悄；安静"},
    "悉": {"pinyin": "xī", "meaning": "悉知；全部"},
    "悌": {"pinyin": "tì", "meaning": "悌弟；友爱"},
    "悍": {"pinyin": "hàn", "meaning": "悍勇；凶悍"},
    "悔": {"pinyin": "huǐ", "meaning": "后悔；悔恨"},
    "悖": {"pinyin": "bèi", "meaning": "悖逆；违背"},
}

def batch_update_characters_31():
    """第三十一批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_31_CHARACTERS.items():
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
    print("开始第三十一批批量更新一级汉字数据...")
    success = batch_update_characters_31()
    if success:
        print("第三十一批批量更新完成！")
    else:
        print("第三十一批批量更新失败！")
