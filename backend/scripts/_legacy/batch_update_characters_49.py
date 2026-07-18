#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十九批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十九批常用汉字数据
BATCH_49_CHARACTERS = {
    # 实际存在的一级汉字
    "凌": {"pinyin": "líng", "meaning": "凌晨；欺凌"},
    "凄": {"pinyin": "qī", "meaning": "凄凉；悲凄"},
    "桨": {"pinyin": "jiǎng", "meaning": "船桨；划桨"},
    "衰": {"pinyin": "shuāi", "meaning": "衰老；衰弱"},
    "衷": {"pinyin": "zhōng", "meaning": "衷心；内心"},
    "郭": {"pinyin": "guō", "meaning": "郭姓；外城"},
    "斋": {"pinyin": "zhāi", "meaning": "斋戒；书斋"},
    "疹": {"pinyin": "zhěn", "meaning": "疹子；皮疹"},
    "疼": {"pinyin": "téng", "meaning": "疼痛；心疼"},
    "脊": {"pinyin": "jǐ", "meaning": "脊椎；脊背"},
    "紊": {"pinyin": "wěn", "meaning": "紊乱；混乱"},
    "瓷": {"pinyin": "cí", "meaning": "瓷器；陶瓷"},
    "资": {"pinyin": "zī", "meaning": "资金；资源"},
    "剖": {"pinyin": "pōu", "meaning": "剖析；解剖"},
    "旅": {"pinyin": "lǚ", "meaning": "旅行；旅游"},
    "阅": {"pinyin": "yuè", "meaning": "阅读；阅览"},
    "羔": {"pinyin": "gāo", "meaning": "羔羊；小羊"},
    "兼": {"pinyin": "jiān", "meaning": "兼职；兼顾"},
    "烤": {"pinyin": "kǎo", "meaning": "烤肉；烘烤"},
    "烘": {"pinyin": "hōng", "meaning": "烘干；烘烤"},
    "烧": {"pinyin": "shāo", "meaning": "烧火；发烧"},
    "烛": {"pinyin": "zhú", "meaning": "蜡烛；火烛"},
    "烙": {"pinyin": "lào", "meaning": "烙印；烙饼"},
    "涛": {"pinyin": "tāo", "meaning": "波涛；海涛"},
    "浙": {"pinyin": "zhè", "meaning": "浙江；省名"},
    "涝": {"pinyin": "lào", "meaning": "涝灾；水涝"},
    "浦": {"pinyin": "pǔ", "meaning": "浦东；河浦"},
    "涉": {"pinyin": "shè", "meaning": "涉及；涉水"},
    "涡": {"pinyin": "wō", "meaning": "漩涡；涡流"},
    "浩": {"pinyin": "hào", "meaning": "浩大；浩瀚"},
    "浮": {"pinyin": "fú", "meaning": "浮动；漂浮"},
    "涣": {"pinyin": "huàn", "meaning": "涣散；涣然"},
    "涤": {"pinyin": "dí", "meaning": "涤荡；洗涤"},
    "涧": {"pinyin": "jiàn", "meaning": "山涧；溪涧"},
    "涕": {"pinyin": "tì", "meaning": "涕泪；鼻涕"},
    "浪": {"pinyin": "làng", "meaning": "波浪；浪费"},
    "浸": {"pinyin": "jìn", "meaning": "浸泡；浸湿"},
    "烫": {"pinyin": "tàng", "meaning": "烫伤；烫手"},
    "涩": {"pinyin": "sè", "meaning": "涩味；艰涩"},
    "涌": {"pinyin": "yǒng", "meaning": "涌现；涌出"},
    "宵": {"pinyin": "xiāo", "meaning": "宵夜；夜宵"},
    "宴": {"pinyin": "yàn", "meaning": "宴会；宴请"},
    "窍": {"pinyin": "qiào", "meaning": "窍门；七窍"},
    "宰": {"pinyin": "zǎi", "meaning": "宰杀；宰相"},
    "诸": {"pinyin": "zhū", "meaning": "诸位；诸多"},
    "诺": {"pinyin": "nuò", "meaning": "诺言；承诺"},
    "诽": {"pinyin": "fěi", "meaning": "诽谤；诋毁"},
    "冥": {"pinyin": "míng", "meaning": "冥想；冥冥"},
    "冤": {"pinyin": "yuān", "meaning": "冤枉；冤屈"},
    "谅": {"pinyin": "liàng", "meaning": "谅解；原谅"},
    "谆": {"pinyin": "zhūn", "meaning": "谆谆；恳切"},
    "谊": {"pinyin": "yì", "meaning": "友谊；情谊"},
    "剥": {"pinyin": "bāo", "meaning": "剥皮；剥削"},
    "展": {"pinyin": "zhǎn", "meaning": "展示；展览"},
    "屑": {"pinyin": "xiè", "meaning": "屑末；不屑"},
    "陵": {"pinyin": "líng", "meaning": "陵墓；丘陵"},
    "陶": {"pinyin": "táo", "meaning": "陶瓷；陶冶"},
    "陷": {"pinyin": "xiàn", "meaning": "陷阱；陷入"},
    "娟": {"pinyin": "juān", "meaning": "娟秀；美好"},
    "娥": {"pinyin": "é", "meaning": "嫦娥；美女"},
    "娘": {"pinyin": "niáng", "meaning": "娘亲；母亲"},
    "预": {"pinyin": "yù", "meaning": "预测；预备"},
    "桑": {"pinyin": "sāng", "meaning": "桑树；桑叶"},
    "绢": {"pinyin": "juàn", "meaning": "绢丝；丝绢"},
    "绣": {"pinyin": "xiù", "meaning": "绣花；刺绣"},
    "骏": {"pinyin": "jùn", "meaning": "骏马；俊美"},
    "琐": {"pinyin": "suǒ", "meaning": "琐事；繁琐"},
    "琉": {"pinyin": "liú", "meaning": "琉璃；玻璃"},
    "琅": {"pinyin": "láng", "meaning": "琅琅；清脆"},
    "捺": {"pinyin": "nà", "meaning": "捺印；按捺"},
    "捷": {"pinyin": "jié", "meaning": "捷径；敏捷"},
    "焉": {"pinyin": "yān", "meaning": "焉能；语气"},
    "赦": {"pinyin": "shè", "meaning": "赦免；大赦"},
    "埠": {"pinyin": "bù", "meaning": "埠头；港埠"},
    "捻": {"pinyin": "niǎn", "meaning": "捻线；搓捻"},
    "基": {"pinyin": "jī", "meaning": "基础；基本"},
    "聆": {"pinyin": "líng", "meaning": "聆听；倾听"},
    "勘": {"pinyin": "kān", "meaning": "勘探；勘察"},
    "聊": {"pinyin": "liáo", "meaning": "聊天；聊斋"},
    "娶": {"pinyin": "qǔ", "meaning": "娶妻；迎娶"},
    "著": {"pinyin": "zhù", "meaning": "著作；著名"},
    "菱": {"pinyin": "líng", "meaning": "菱角；菱形"},
    "勒": {"pinyin": "lè", "meaning": "勒索；勒紧"},
    "菲": {"pinyin": "fēi", "meaning": "菲薄；菲律宾"},
    "萌": {"pinyin": "méng", "meaning": "萌芽；萌发"},
    "菌": {"pinyin": "jūn", "meaning": "细菌；菌类"},
    "萎": {"pinyin": "wěi", "meaning": "萎缩；枯萎"},
    "菩": {"pinyin": "pú", "meaning": "菩萨；菩提"},
    "萍": {"pinyin": "píng", "meaning": "萍水；浮萍"},
    "菠": {"pinyin": "bō", "meaning": "菠菜；蔬菜"},
    "萤": {"pinyin": "yíng", "meaning": "萤火虫；发光"},
    "营": {"pinyin": "yíng", "meaning": "营业；军营"},
    "乾": {"pinyin": "qián", "meaning": "乾坤；干燥"},
    "萧": {"pinyin": "xiāo", "meaning": "萧条；萧瑟"},
    "萨": {"pinyin": "sà", "meaning": "萨满；菩萨"},
    "菇": {"pinyin": "gū", "meaning": "蘑菇；菌菇"},
    "婪": {"pinyin": "lán", "meaning": "贪婪；贪心"},
    "梗": {"pinyin": "gěng", "meaning": "梗概；花梗"},
    "梢": {"pinyin": "shāo", "meaning": "树梢；末梢"},
    "梭": {"pinyin": "suō", "meaning": "梭子；穿梭"},
}

def batch_update_characters_49():
    """第四十九批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_49_CHARACTERS.items():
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
    print("开始第四十九批批量更新一级汉字数据...")
    success = batch_update_characters_49()
    if success:
        print("第四十九批批量更新完成！")
    else:
        print("第四十九批批量更新失败！")
