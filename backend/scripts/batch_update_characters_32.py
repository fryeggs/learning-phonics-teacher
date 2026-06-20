#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十二批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十二批常用汉字数据
BATCH_32_CHARACTERS = {
    # 继续缺失列表的汉字
    "悟": {"pinyin": "wù", "meaning": "领悟；觉悟"},
    "悠": {"pinyin": "yōu", "meaning": "悠久；悠闲"},
    "患": {"pinyin": "huàn", "meaning": "患病；忧患"},
    "悦": {"pinyin": "yuè", "meaning": "喜悦；愉悦"},
    "悯": {"pinyin": "mǐn", "meaning": "悯恤；怜悯"},
    "悲": {"pinyin": "bēi", "meaning": "悲伤；悲哀"},
    "悴": {"pinyin": "cuì", "meaning": "憔悴；疲惫"},
    "悸": {"pinyin": "jì", "meaning": "心悸；惊悸"},
    "悼": {"pinyin": "dào", "meaning": "悼念；哀悼"},
    "情": {"pinyin": "qíng", "meaning": "感情；情况"},
    
    # 更多情感汉字
    "惊": {"pinyin": "jīng", "meaning": "惊讶；惊吓"},
    "惋": {"pinyin": "wǎn", "meaning": "惋惜；可惜"},
    "惑": {"pinyin": "huò", "meaning": "疑惑；迷惑"},
    "惕": {"pinyin": "tì", "meaning": "警惕；提防"},
    "惘": {"pinyin": "wǎng", "meaning": "惘然；迷茫"},
    "惚": {"pinyin": "hū", "meaning": "恍惚；迷糊"},
    "惜": {"pinyin": "xī", "meaning": "珍惜；可惜"},
    "惝": {"pinyin": "chǎng", "meaning": "惝恍；迷茫"},
    "惟": {"pinyin": "wéi", "meaning": "惟一；只有"},
    "惠": {"pinyin": "huì", "meaning": "恩惠；优惠"},
    
    # 智慧类汉字
    "惦": {"pinyin": "diàn", "meaning": "惦记；挂念"},
    "惧": {"pinyin": "jù", "meaning": "恐惧；害怕"},
    "惨": {"pinyin": "cǎn", "meaning": "惨烈；悲惨"},
    "惩": {"pinyin": "chéng", "meaning": "惩罚；处罚"},
    "惫": {"pinyin": "bèi", "meaning": "疲惫；困倦"},
    "惬": {"pinyin": "qiè", "meaning": "惬意；满意"},
    "惭": {"pinyin": "cán", "meaning": "惭愧；羞愧"},
    "惮": {"pinyin": "dàn", "meaning": "惮怕；害怕"},
    "惯": {"pinyin": "guàn", "meaning": "习惯；惯例"},
    "愁": {"pinyin": "chóu", "meaning": "忧愁；发愁"},
    
    # 愁苦类汉字
    "愈": {"pinyin": "yù", "meaning": "愈合；更加"},
    "愉": {"pinyin": "yú", "meaning": "愉快；快乐"},
    "愍": {"pinyin": "mǐn", "meaning": "愍恤；怜悯"},
    "意": {"pinyin": "yì", "meaning": "意思；意见"},
    "愕": {"pinyin": "è", "meaning": "愕然；惊讶"},
    "愚": {"pinyin": "yú", "meaning": "愚蠢；愚昧"},
    "愛": {"pinyin": "ài", "meaning": "爱情；喜爱"},
    "感": {"pinyin": "gǎn", "meaning": "感觉；感情"},
    "愣": {"pinyin": "lèng", "meaning": "愣住；发呆"},
    "愤": {"pinyin": "fèn", "meaning": "愤怒；愤慨"},
    
    # 愤怒类汉字
    "愧": {"pinyin": "kuì", "meaning": "愧疚；羞愧"},
    "愫": {"pinyin": "sù", "meaning": "愫情；真情"},
    "愰": {"pinyin": "huǎng", "meaning": "愰惚；恍惚"},
    "愱": {"pinyin": "jiǎo", "meaning": "愱急；着急"},
    "愲": {"pinyin": "sōng", "meaning": "愲恿；怂恿"},
    "愳": {"pinyin": "jù", "meaning": "愳怕；害怕"},
    "愴": {"pinyin": "chuàng", "meaning": "愴然；悲伤"},
    "愵": {"pinyin": "nǐ", "meaning": "愵然；安静"},
    "愶": {"pinyin": "xù", "meaning": "愶恤；抚恤"},
    "愷": {"pinyin": "kǎi", "meaning": "愷悌；和乐"},
    
    # 手部动作汉字
    "扁": {"pinyin": "biǎn", "meaning": "扁平；压扁"},
    "扇": {"pinyin": "shàn", "meaning": "扇子；扇动"},
    "手": {"pinyin": "shǒu", "meaning": "手掌；双手"},
    "才": {"pinyin": "cái", "meaning": "才能；刚才"},
    "扎": {"pinyin": "zhā", "meaning": "扎针；扎实"},
    "扑": {"pinyin": "pū", "meaning": "扑打；扑倒"},
    "扒": {"pinyin": "bā", "meaning": "扒开；扒手"},
    "打": {"pinyin": "dǎ", "meaning": "打击；打球"},
    "扔": {"pinyin": "rēng", "meaning": "扔掉；丢弃"},
    "托": {"pinyin": "tuō", "meaning": "托付；托盘"},
    
    # 更多手部动作
    "扛": {"pinyin": "káng", "meaning": "扛起；承担"},
    "扣": {"pinyin": "kòu", "meaning": "扣子；扣除"},
    "扦": {"pinyin": "qiān", "meaning": "扦插；插入"},
    "执": {"pinyin": "zhí", "meaning": "执行；坚持"},
    "扩": {"pinyin": "kuò", "meaning": "扩大；扩展"},
    "扪": {"pinyin": "mén", "meaning": "扪心；摸索"},
    "扫": {"pinyin": "sǎo", "meaning": "扫地；清扫"},
    "扬": {"pinyin": "yáng", "meaning": "扬起；宣扬"},
    "扭": {"pinyin": "niǔ", "meaning": "扭转；扭动"},
    "扮": {"pinyin": "bàn", "meaning": "扮演；装扮"},
    
    # 技能类汉字
    "扯": {"pinyin": "chě", "meaning": "扯谎；拉扯"},
    "扰": {"pinyin": "rǎo", "meaning": "打扰；干扰"},
    "扳": {"pinyin": "bān", "meaning": "扳手；扳倒"},
    "扶": {"pinyin": "fú", "meaning": "扶持；搀扶"},
    "批": {"pinyin": "pī", "meaning": "批评；批准"},
    "扼": {"pinyin": "è", "meaning": "扼杀；扼制"},
    "找": {"pinyin": "zhǎo", "meaning": "寻找；找到"},
    "承": {"pinyin": "chéng", "meaning": "承担；承认"},
    "技": {"pinyin": "jì", "meaning": "技术；技能"},
    "抄": {"pinyin": "chāo", "meaning": "抄写；抄袭"},
    
    # 抄写类汉字
    "抉": {"pinyin": "jué", "meaning": "抉择；选择"},
    "把": {"pinyin": "bǎ", "meaning": "把握；把手"},
    "抑": {"pinyin": "yì", "meaning": "抑制；压抑"},
    "抒": {"pinyin": "shū", "meaning": "抒发；抒情"},
    "抓": {"pinyin": "zhuā", "meaning": "抓住；抓取"},
    "投": {"pinyin": "tóu", "meaning": "投资；投掷"},
    "抖": {"pinyin": "dǒu", "meaning": "抖动；发抖"},
    "抗": {"pinyin": "kàng", "meaning": "抗争；抵抗"},
    "折": {"pinyin": "zhé", "meaning": "折断；折叠"},
    "抚": {"pinyin": "fǔ", "meaning": "抚摸；抚养"},
    
    # 抚养类汉字
    "抛": {"pinyin": "pāo", "meaning": "抛弃；抛掷"},
    "抜": {"pinyin": "bá", "meaning": "拔出；拔高"},
    "択": {"pinyin": "zé", "meaning": "选择；择优"},
    "抟": {"pinyin": "tuán", "meaning": "抟土；团结"},
    "抠": {"pinyin": "kōu", "meaning": "抠门；挖掘"},
    "抡": {"pinyin": "lūn", "meaning": "抡起；挥舞"},
    "抢": {"pinyin": "qiǎng", "meaning": "抢夺；抢救"},
    "护": {"pinyin": "hù", "meaning": "保护；护理"},
    "报": {"pinyin": "bào", "meaning": "报告；报纸"},
    "抨": {"pinyin": "pēng", "meaning": "抨击；批评"},
    
    # 批评类汉字
    "抬": {"pinyin": "tái", "meaning": "抬起；抬头"},
    "抱": {"pinyin": "bào", "meaning": "拥抱；怀抱"},
    "抵": {"pinyin": "dǐ", "meaning": "抵抗；抵达"},
    "抹": {"pinyin": "mǒ", "meaning": "抹去；涂抹"},
    "抻": {"pinyin": "chēn", "meaning": "抻拉；拉长"},
    "押": {"pinyin": "yā", "meaning": "押金；押送"},
    "抽": {"pinyin": "chōu", "meaning": "抽取；抽烟"},
    "抿": {"pinyin": "mǐn", "meaning": "抿嘴；轻抿"},
    "拂": {"pinyin": "fú", "meaning": "拂拭；拂晓"},
    "拄": {"pinyin": "zhǔ", "meaning": "拄拐；支撑"},
    
    # 支撑类汉字
    "担": {"pinyin": "dān", "meaning": "担任；担心"},
    "拆": {"pinyin": "chāi", "meaning": "拆除；拆开"},
    "拇": {"pinyin": "mǔ", "meaning": "拇指；大拇指"},
    "拈": {"pinyin": "niān", "meaning": "拈花；捻取"},
    "拉": {"pinyin": "lā", "meaning": "拉扯；拉车"},
    "拌": {"pinyin": "bàn", "meaning": "拌菜；搅拌"},
    "拍": {"pinyin": "pāi", "meaning": "拍手；拍照"},
    "拎": {"pinyin": "līn", "meaning": "拎起；提拎"},
    "拐": {"pinyin": "guǎi", "meaning": "拐弯；拐杖"},
    "拒": {"pinyin": "jù", "meaning": "拒绝；抗拒"},
    
    # 拒绝类汉字
    "拓": {"pinyin": "tuò", "meaning": "拓展；开拓"},
    "拔": {"pinyin": "bá", "meaning": "拔出；拔高"},
    "拖": {"pinyin": "tuō", "meaning": "拖拉；拖延"},
    "拗": {"pinyin": "ào", "meaning": "拗口；执拗"},
    "拘": {"pinyin": "jū", "meaning": "拘留；拘束"},
    "拙": {"pinyin": "zhuō", "meaning": "拙劣；笨拙"},
    "拚": {"pinyin": "pīn", "meaning": "拚命；拼搏"},
    "招": {"pinyin": "zhāo", "meaning": "招手；招聘"},
    "拜": {"pinyin": "bài", "meaning": "拜访；崇拜"},
    "拟": {"pinyin": "nǐ", "meaning": "拟定；模拟"},
}

def batch_update_characters_32():
    """第三十二批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_32_CHARACTERS.items():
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
    print("开始第三十二批批量更新一级汉字数据...")
    success = batch_update_characters_32()
    if success:
        print("第三十二批批量更新完成！")
    else:
        print("第三十二批批量更新失败！")
