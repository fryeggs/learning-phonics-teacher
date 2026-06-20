#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十一批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十一批常用汉字数据
BATCH_11_CHARACTERS = {
    # 更多基础汉字
    "帮": {"pinyin": "bāng", "meaning": "帮助；帮忙"},
    "助": {"pinyin": "zhù", "meaning": "帮助；协助"},
    "援": {"pinyin": "yuán", "meaning": "援助；支援"},
    "救": {"pinyin": "jiù", "meaning": "救助；拯救"},
    "护": {"pinyin": "hù", "meaning": "保护；护理"},
    "卫": {"pinyin": "wèi", "meaning": "保卫；卫生"},
    "守": {"pinyin": "shǒu", "meaning": "守护；遵守"},
    "防": {"pinyin": "fáng", "meaning": "防护；预防"},
    "挡": {"pinyin": "dǎng", "meaning": "阻挡；遮挡"},
    "阻": {"pinyin": "zǔ", "meaning": "阻止；阻挡"},
    
    # 更多动词
    "洗": {"pinyin": "xǐ", "meaning": "洗涤；清洗"},
    "刷": {"pinyin": "shuā", "meaning": "刷洗；刷牙"},
    "擦": {"pinyin": "cā", "meaning": "擦拭；摩擦"},
    "抹": {"pinyin": "mǒ", "meaning": "抹去；涂抹"},
    "涂": {"pinyin": "tú", "meaning": "涂抹；涂料"},
    "刮": {"pinyin": "guā", "meaning": "刮风；刮胡子"},
    "削": {"pinyin": "xiāo", "meaning": "削减；削皮"},
    "切": {"pinyin": "qiē", "meaning": "切割；切菜"},
    "割": {"pinyin": "gē", "meaning": "割草；收割"},
    "砍": {"pinyin": "kǎn", "meaning": "砍伐；砍柴"},
    
    # 更多形容词
    "粗": {"pinyin": "cū", "meaning": "粗糙；粗大"},
    "细": {"pinyin": "xì", "meaning": "细致；细小"},
    "尖": {"pinyin": "jiān", "meaning": "尖锐；尖端"},
    "钝": {"pinyin": "dùn", "meaning": "钝器；迟钝"},
    "锋": {"pinyin": "fēng", "meaning": "锋利；先锋"},
    "利": {"pinyin": "lì", "meaning": "锋利；利益"},
    "益": {"pinyin": "yì", "meaning": "利益；有益"},
    "害": {"pinyin": "hài", "meaning": "害怕；伤害"},
    "损": {"pinyin": "sǔn", "meaning": "损失；损害"},
    "失": {"pinyin": "shī", "meaning": "失去；丢失"},
    
    # 更多时间词汇
    "昨": {"pinyin": "zuó", "meaning": "昨天；昨日"},
    "今": {"pinyin": "jīn", "meaning": "今天；今日"},
    "明": {"pinyin": "míng", "meaning": "明天；明亮"},
    "后": {"pinyin": "hòu", "meaning": "后天；以后"},
    "前": {"pinyin": "qián", "meaning": "前天；以前"},
    "刚": {"pinyin": "gāng", "meaning": "刚才；刚刚"},
    "才": {"pinyin": "cái", "meaning": "刚才；才能"},
    "刻": {"pinyin": "kè", "meaning": "时刻；刻苦"},
    "秒": {"pinyin": "miǎo", "meaning": "秒钟；分秒"},
    "钟": {"pinyin": "zhōng", "meaning": "钟表；时钟"},
    
    # 更多地点词汇
    "城": {"pinyin": "chéng", "meaning": "城市；城墙"},
    "市": {"pinyin": "shì", "meaning": "城市；市场"},
    "镇": {"pinyin": "zhèn", "meaning": "城镇；镇定"},
    "村": {"pinyin": "cūn", "meaning": "村庄；农村"},
    "庄": {"pinyin": "zhuāng", "meaning": "村庄；庄园"},
    "乡": {"pinyin": "xiāng", "meaning": "乡村；家乡"},
    "县": {"pinyin": "xiàn", "meaning": "县城；县政府"},
    "省": {"pinyin": "shěng", "meaning": "省份；节省"},
    "国": {"pinyin": "guó", "meaning": "国家；祖国"},
    "州": {"pinyin": "zhōu", "meaning": "州府；九州"},
    
    # 更多学习词汇
    "题": {"pinyin": "tí", "meaning": "题目；问题"},
    "目": {"pinyin": "mù", "meaning": "目标；题目"},
    "标": {"pinyin": "biāo", "meaning": "目标；标准"},
    "准": {"pinyin": "zhǔn", "meaning": "标准；准确"},
    "确": {"pinyin": "què", "meaning": "确定；准确"},
    "定": {"pinyin": "dìng", "meaning": "确定；决定"},
    "决": {"pinyin": "jué", "meaning": "决定；决心"},
    "解": {"pinyin": "jiě", "meaning": "解决；理解"},
    "释": {"pinyin": "shì", "meaning": "解释；释放"},
    "答": {"pinyin": "dá", "meaning": "回答；答案"},
    
    # 更多运动词汇
    "跳": {"pinyin": "tiào", "meaning": "跳跃；跳舞"},
    "蹦": {"pinyin": "bèng", "meaning": "蹦跳；活蹦"},
    "跨": {"pinyin": "kuà", "meaning": "跨越；跨步"},
    "越": {"pinyin": "yuè", "meaning": "跨越；超越"},
    "超": {"pinyin": "chāo", "meaning": "超过；超级"},
    "过": {"pinyin": "guò", "meaning": "过去；经过"},
    "穿": {"pinyin": "chuān", "meaning": "穿过；穿衣"},
    "透": {"pinyin": "tòu", "meaning": "透过；透明"},
    "钻": {"pinyin": "zuān", "meaning": "钻石；钻研"},
    "爬": {"pinyin": "pá", "meaning": "爬山；爬行"},
    
    # 更多感官词汇
    "闻": {"pinyin": "wén", "meaning": "闻到；新闻"},
    "嗅": {"pinyin": "xiù", "meaning": "嗅觉；嗅到"},
    "尝": {"pinyin": "cháng", "meaning": "品尝；尝试"},
    "品": {"pinyin": "pǐn", "meaning": "品尝；品质"},
    "摸": {"pinyin": "mō", "meaning": "摸索；触摸"},
    "触": {"pinyin": "chù", "meaning": "触摸；接触"},
    "碰": {"pinyin": "pèng", "meaning": "碰撞；碰到"},
    "撞": {"pinyin": "zhuàng", "meaning": "碰撞；撞击"},
    "敲": {"pinyin": "qiāo", "meaning": "敲打；敲门"},
    "击": {"pinyin": "jī", "meaning": "打击；击中"},
    
    # 更多音乐词汇
    "唱": {"pinyin": "chàng", "meaning": "唱歌；歌唱"},
    "吟": {"pinyin": "yín", "meaning": "吟唱；吟诗"},
    "哼": {"pinyin": "hēng", "meaning": "哼唱；哼声"},
    "哨": {"pinyin": "shào", "meaning": "口哨；哨兵"},
    "笛": {"pinyin": "dí", "meaning": "笛子；竹笛"},
    "箫": {"pinyin": "xiāo", "meaning": "箫声；洞箫"},
    "琴": {"pinyin": "qín", "meaning": "钢琴；古琴"},
    "弦": {"pinyin": "xián", "meaning": "琴弦；弦乐"},
    "鼓": {"pinyin": "gǔ", "meaning": "鼓声；打鼓"},
    "锣": {"pinyin": "luó", "meaning": "锣鼓；敲锣"},
    
    # 更多颜色词汇
    "红": {"pinyin": "hóng", "meaning": "红色；红旗"},
    "绿": {"pinyin": "lǜ", "meaning": "绿色；绿叶"},
    "蓝": {"pinyin": "lán", "meaning": "蓝色；蓝天"},
    "黄": {"pinyin": "huáng", "meaning": "黄色；黄金"},
    "紫": {"pinyin": "zǐ", "meaning": "紫色；紫花"},
    "橙": {"pinyin": "chéng", "meaning": "橙色；橙子"},
    "粉": {"pinyin": "fěn", "meaning": "粉色；面粉"},
    "灰": {"pinyin": "huī", "meaning": "灰色；灰尘"},
    "棕": {"pinyin": "zōng", "meaning": "棕色；棕榈"},
    "银": {"pinyin": "yín", "meaning": "银色；银子"},
    
    # 更多材质词汇
    "金": {"pinyin": "jīn", "meaning": "金子；黄金"},
    "银": {"pinyin": "yín", "meaning": "银子；银行"},
    "铜": {"pinyin": "tóng", "meaning": "铜钱；青铜"},
    "铁": {"pinyin": "tiě", "meaning": "铁器；钢铁"},
    "钢": {"pinyin": "gāng", "meaning": "钢铁；钢琴"},
    "木": {"pinyin": "mù", "meaning": "木头；树木"},
    "竹": {"pinyin": "zhú", "meaning": "竹子；竹林"},
    "石": {"pinyin": "shí", "meaning": "石头；岩石"},
    "土": {"pinyin": "tǔ", "meaning": "土地；泥土"},
    "沙": {"pinyin": "shā", "meaning": "沙子；沙滩"},
    
    # 更多天气词汇
    "雷": {"pinyin": "léi", "meaning": "雷声；打雷"},
    "电": {"pinyin": "diàn", "meaning": "闪电；电力"},
    "闪": {"pinyin": "shǎn", "meaning": "闪电；闪亮"},
    "雹": {"pinyin": "báo", "meaning": "冰雹；雹子"},
    "霞": {"pinyin": "xiá", "meaning": "晚霞；朝霞"},
    "虹": {"pinyin": "hóng", "meaning": "彩虹；虹桥"},
    "雾": {"pinyin": "wù", "meaning": "雾气；迷雾"},
    "霜": {"pinyin": "shuāng", "meaning": "霜冻；白霜"},
    "雪": {"pinyin": "xuě", "meaning": "雪花；下雪"},
    "冰": {"pinyin": "bīng", "meaning": "冰块；结冰"},
    
    # 更多节日词汇
    "节": {"pinyin": "jié", "meaning": "节日；节约"},
    "庆": {"pinyin": "qìng", "meaning": "庆祝；庆典"},
    "祝": {"pinyin": "zhù", "meaning": "祝福；庆祝"},
    "贺": {"pinyin": "hè", "meaning": "祝贺；贺卡"},
    "礼": {"pinyin": "lǐ", "meaning": "礼物；礼貌"},
    "物": {"pinyin": "wù", "meaning": "礼物；事物"},
    "福": {"pinyin": "fú", "meaning": "幸福；福气"},
    "寿": {"pinyin": "shòu", "meaning": "长寿；寿命"},
    "喜": {"pinyin": "xǐ", "meaning": "喜悦；喜欢"},
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    
    # 更多家具词汇
    "桌": {"pinyin": "zhuō", "meaning": "桌子；餐桌"},
    "椅": {"pinyin": "yǐ", "meaning": "椅子；座椅"},
    "凳": {"pinyin": "dèng", "meaning": "凳子；板凳"},
    "沙": {"pinyin": "shā", "meaning": "沙发；沙子"},
    "发": {"pinyin": "fā", "meaning": "沙发；发现"},
    "柜": {"pinyin": "guì", "meaning": "柜子；衣柜"},
    "架": {"pinyin": "jià", "meaning": "书架；架子"},
    "台": {"pinyin": "tái", "meaning": "台子；舞台"},
    "几": {"pinyin": "jī", "meaning": "茶几；几个"},
    "橱": {"pinyin": "chú", "meaning": "橱柜；厨房"},
}

def batch_update_characters_11():
    """第十一批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_11_CHARACTERS.items():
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
    print("开始第十一批批量更新一级汉字数据...")
    success = batch_update_characters_11()
    if success:
        print("第十一批批量更新完成！")
    else:
        print("第十一批批量更新失败！")
