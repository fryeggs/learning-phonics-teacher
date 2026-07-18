#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十八批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十八批常用汉字数据
BATCH_28_CHARACTERS = {
    # 更多新汉字
    "袍": {"pinyin": "páo", "meaning": "长袍；袍子"},
    "袖": {"pinyin": "xiù", "meaning": "袖子；袖口"},
    "襟": {"pinyin": "jīn", "meaning": "衣襟；襟怀"},
    "膛": {"pinyin": "táng", "meaning": "胸膛；膛音"},
    "腔": {"pinyin": "qiāng", "meaning": "胸腔；腔调"},
    "调": {"pinyin": "diào", "meaning": "腔调；调节"},
    "约": {"pinyin": "yuē", "meaning": "节约；约定"},
    "俭": {"pinyin": "jiǎn", "meaning": "节俭；俭朴"},
    "朴": {"pinyin": "pǔ", "meaning": "俭朴；朴素"},
    "邪": {"pinyin": "xié", "meaning": "邪恶；邪门"},
    
    # 更多品德词汇
    "伪": {"pinyin": "wěi", "meaning": "虚伪；伪造"},
    "诈": {"pinyin": "zhà", "meaning": "欺诈；诈骗"},
    "晓": {"pinyin": "xiǎo", "meaning": "知晓；拂晓"},
    "拂": {"pinyin": "fú", "meaning": "拂晓；拂拭"},
    "拭": {"pinyin": "shì", "meaning": "拂拭；擦拭"},
    "摩": {"pinyin": "mó", "meaning": "摩擦；摩托"},
    "付": {"pinyin": "fù", "meaning": "托付；付出"},
    "返": {"pinyin": "fǎn", "meaning": "返回；往返"},
    "归": {"pinyin": "guī", "meaning": "归来；归还"},
    "恢": {"pinyin": "huī", "meaning": "恢复；恢宏"},
    
    # 更多恢复词汇
    "宏": {"pinyin": "hóng", "meaning": "恢宏；宏大"},
    "伟": {"pinyin": "wěi", "meaning": "伟大；伟人"},
    "微": {"pinyin": "wēi", "meaning": "微小；微笑"},
    "符": {"pinyin": "fú", "meaning": "符号；符合"},
    "抵": {"pinyin": "dǐ", "meaning": "抵达；抵抗"},
    "遇": {"pinyin": "yù", "meaning": "遇到；机遇"},
    "缘": {"pinyin": "yuán", "meaning": "缘分；边缘"},
    "份": {"pinyin": "fèn", "meaning": "缘分；一份"},
    "徐": {"pinyin": "xú", "meaning": "缓徐；徐徐"},
    "速": {"pinyin": "sù", "meaning": "速度；快速"},
    
    # 更多速度词汇
    "悲": {"pinyin": "bēi", "meaning": "悲伤；悲哀"},
    "哀": {"pinyin": "āi", "meaning": "悲哀；哀愁"},
    "宁": {"pinyin": "níng", "meaning": "安宁；宁静"},
    "谐": {"pinyin": "xié", "meaning": "和谐；谐音"},
    "巴": {"pinyin": "bā", "meaning": "泥巴；巴掌"},
    "膏": {"pinyin": "gāo", "meaning": "唇膏；药膏"},
    "愈": {"pinyin": "yù", "meaning": "愈合；痊愈"},
    "痊": {"pinyin": "quán", "meaning": "痊愈；完全"},
    "齐": {"pinyin": "qí", "meaning": "整齐；齐全"},
    "伍": {"pinyin": "wǔ", "meaning": "队伍；五"},
    
    # 更多数字词汇
    "榈": {"pinyin": "lǘ", "meaning": "棕榈；椰榈"},
    "椰": {"pinyin": "yē", "meaning": "椰子；椰树"},
    "桐": {"pinyin": "tóng", "meaning": "梧桐；桐树"},
    "梧": {"pinyin": "wú", "meaning": "梧桐；梧叶"},
    "洲": {"pinyin": "zhōu", "meaning": "大洲；九州"},
    "陆": {"pinyin": "lù", "meaning": "大陆；陆地"},
    "岛": {"pinyin": "dǎo", "meaning": "岛屿；小岛"},
    "屿": {"pinyin": "yǔ", "meaning": "岛屿；小屿"},
    "湾": {"pinyin": "wān", "meaning": "海湾；港湾"},
    "港": {"pinyin": "gǎng", "meaning": "港口；香港"},
    
    # 更多地理词汇
    "候": {"pinyin": "hòu", "meaning": "气候；时候"},
    "湿": {"pinyin": "shī", "meaning": "湿度；潮湿"},
    "燥": {"pinyin": "zào", "meaning": "干燥；急躁"},
    "润": {"pinyin": "rùn", "meaning": "湿润；润泽"},
    "爽": {"pinyin": "shuǎng", "meaning": "凉爽；爽快"},
    "闷": {"pinyin": "mēn", "meaning": "闷热；沉闷"},
    "植": {"pinyin": "zhí", "meaning": "植物；种植"},
    "栽": {"pinyin": "zāi", "meaning": "栽种；栽培"},
    "野": {"pinyin": "yě", "meaning": "野生；野外"},
    "宠": {"pinyin": "chǒng", "meaning": "宠物；宠爱"},
    
    # 更多动物词汇
    "污": {"pinyin": "wū", "meaning": "污染；污垢"},
    "染": {"pinyin": "rǎn", "meaning": "污染；染色"},
    "澈": {"pinyin": "chè", "meaning": "清澈；澄澈"},
    "浊": {"pinyin": "zhuó", "meaning": "浑浊；污浊"},
    "浑": {"pinyin": "hún", "meaning": "浑浊；浑身"},
    "源": {"pinyin": "yuán", "meaning": "能源；源头"},
    "石": {"pinyin": "shí", "meaning": "石油；石头"},
    "煤": {"pinyin": "méi", "meaning": "煤炭；煤气"},
    "炭": {"pinyin": "tàn", "meaning": "煤炭；木炭"},
    "然": {"pinyin": "rán", "meaning": "天然；自然"},
    
    # 更多能源词汇
    "桥": {"pinyin": "qiáo", "meaning": "桥梁；大桥"},
    "梁": {"pinyin": "liáng", "meaning": "桥梁；房梁"},
    "隧": {"pinyin": "suì", "meaning": "隧道；地道"},
    "台": {"pinyin": "tái", "meaning": "站台；舞台"},
    "传": {"pinyin": "chuán", "meaning": "传播；传递"},
    "播": {"pinyin": "bō", "meaning": "传播；播种"},
    "递": {"pinyin": "dì", "meaning": "传递；递给"},
    "送": {"pinyin": "sòng", "meaning": "传送；赠送"},
    "示": {"pinyin": "shì", "meaning": "表示；显示"},
    "隐": {"pinyin": "yǐn", "meaning": "隐藏；隐瞒"},
    
    # 更多隐藏词汇
    "藏": {"pinyin": "cáng", "meaning": "隐藏；收藏"},
    "瞒": {"pinyin": "mán", "meaning": "隐瞒；欺瞒"},
    "诚": {"pinyin": "chéng", "meaning": "诚实；真诚"},
    "触": {"pinyin": "chù", "meaning": "感触；触摸"},
    "激": {"pinyin": "jī", "meaning": "激动；激励"},
    "励": {"pinyin": "lì", "meaning": "激励；鼓励"},
    "鼓": {"pinyin": "gǔ", "meaning": "鼓励；打鼓"},
    "安": {"pinyin": "ān", "meaning": "安慰；安全"},
    "慰": {"pinyin": "wèi", "meaning": "安慰；慰问"},
    "忆": {"pinyin": "yì", "meaning": "回忆；记忆"},
    
    # 更多记忆词汇
    "遗": {"pinyin": "yí", "meaning": "遗忘；遗失"},
    "导": {"pinyin": "dǎo", "meaning": "指导；导师"},
    "指": {"pinyin": "zhǐ", "meaning": "指导；手指"},
    "引": {"pinyin": "yǐn", "meaning": "引导；引起"},
    "领": {"pinyin": "lǐng", "meaning": "引领；领导"},
    "职": {"pinyin": "zhí", "meaning": "职业；职务"},
    "岗": {"pinyin": "gǎng", "meaning": "岗位；站岗"},
    "技": {"pinyin": "jì", "meaning": "技能；技术"},
    "才": {"pinyin": "cái", "meaning": "才能；刚才"},
    "华": {"pinyin": "huá", "meaning": "才华；中华"},
    
    # 更多才华词汇
    "智": {"pinyin": "zhì", "meaning": "智慧；智力"},
    "慧": {"pinyin": "huì", "meaning": "智慧；聪慧"},
    "聪": {"pinyin": "cōng", "meaning": "聪明；聪慧"},
    "巧": {"pinyin": "qiǎo", "meaning": "巧妙；技巧"},
    "德": {"pinyin": "dé", "meaning": "品德；道德"},
    "善": {"pinyin": "shàn", "meaning": "善良；善于"},
    "恶": {"pinyin": "è", "meaning": "善恶；邪恶"},
    "坏": {"pinyin": "huài", "meaning": "坏人；损坏"},
    "直": {"pinyin": "zhí", "meaning": "正直；直线"},
    "健": {"pinyin": "jiàn", "meaning": "健康；健壮"},
    
    # 更多健康词汇
    "康": {"pinyin": "kāng", "meaning": "健康；安康"},
    "病": {"pinyin": "bìng", "meaning": "生病；疾病"},
    "疾": {"pinyin": "jí", "meaning": "疾病；急速"},
    "症": {"pinyin": "zhèng", "meaning": "症状；病症"},
    "态": {"pinyin": "tài", "meaning": "状态；态度"},
    "锻": {"pinyin": "duàn", "meaning": "锻炼；锻造"},
    "炼": {"pinyin": "liàn", "meaning": "锻炼；炼钢"},
    "操": {"pinyin": "cāo", "meaning": "体操；操作"},
    "娱": {"pinyin": "yú", "meaning": "娱乐；娱乐"},
    "致": {"pinyin": "zhì", "meaning": "兴致；致意"},
    
    # 更多娱乐词汇
    "劲": {"pinyin": "jìn", "meaning": "干劲；力劲"},
    "精": {"pinyin": "jīng", "meaning": "精神；精力"},
    "神": {"pinyin": "shén", "meaning": "精神；神仙"},
    "社": {"pinyin": "shè", "meaning": "社交；社会"},
    "流": {"pinyin": "liú", "meaning": "交流；流水"},
    "沟": {"pinyin": "gōu", "meaning": "沟通；水沟"},
    "联": {"pinyin": "lián", "meaning": "联系；联合"},
    "系": {"pinyin": "xì", "meaning": "联系；系统"},
    "络": {"pinyin": "luò", "meaning": "网络；联络"},
    "际": {"pinyin": "jì", "meaning": "国际；交际"},
    
    # 更多国际词汇
    "礼": {"pinyin": "lǐ", "meaning": "礼貌；礼物"},
    "貌": {"pinyin": "mào", "meaning": "礼貌；相貌"},
    "相": {"pinyin": "xiāng", "meaning": "相貌；相互"},
    "互": {"pinyin": "hù", "meaning": "相互；互相"},
    "尊": {"pinyin": "zūn", "meaning": "尊重；尊敬"},
    "敬": {"pinyin": "jìng", "meaning": "尊敬；敬爱"},
    "谢": {"pinyin": "xiè", "meaning": "感谢；谢谢"},
    "恩": {"pinyin": "ēn", "meaning": "感恩；恩情"},
    "宜": {"pinyin": "yí", "meaning": "适宜；便宜"},
    "配": {"pinyin": "pèi", "meaning": "配合；搭配"},
}

def batch_update_characters_28():
    """第二十八批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_28_CHARACTERS.items():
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
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第二十八批批量更新一级汉字数据...")
    success = batch_update_characters_28()
    if success:
        print("第二十八批批量更新完成！")
    else:
        print("第二十八批批量更新失败！")
