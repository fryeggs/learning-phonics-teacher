#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十八批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十八批常用汉字数据
BATCH_48_CHARACTERS = {
    # 实际存在的一级汉字
    "顽": {"pinyin": "wán", "meaning": "顽固；顽皮"},
    "盏": {"pinyin": "zhǎn", "meaning": "盏灯；量词"},
    "匪": {"pinyin": "fěi", "meaning": "土匪；强盗"},
    "埂": {"pinyin": "gěng", "meaning": "田埂；土埂"},
    "埋": {"pinyin": "mái", "meaning": "埋葬；掩埋"},
    "袁": {"pinyin": "yuán", "meaning": "袁氏；姓氏"},
    "埃": {"pinyin": "āi", "meaning": "尘埃；灰尘"},
    "耻": {"pinyin": "chǐ", "meaning": "耻辱；羞耻"},
    "耿": {"pinyin": "gěng", "meaning": "耿直；正直"},
    "耽": {"pinyin": "dān", "meaning": "耽误；延误"},
    "聂": {"pinyin": "niè", "meaning": "聂耳；姓氏"},
    "莽": {"pinyin": "mǎng", "meaning": "莽撞；草莽"},
    "莱": {"pinyin": "lái", "meaning": "莱菔；蔬菜"},
    "莫": {"pinyin": "mò", "meaning": "莫非；不要"},
    "莉": {"pinyin": "lì", "meaning": "茉莉；花名"},
    "晋": {"pinyin": "jìn", "meaning": "晋级；晋朝"},
    "莹": {"pinyin": "yíng", "meaning": "晶莹；透明"},
    "莺": {"pinyin": "yīng", "meaning": "黄莺；鸟名"},
    "框": {"pinyin": "kuàng", "meaning": "框架；边框"},
    "梆": {"pinyin": "bāng", "meaning": "梆子；乐器"},
    "桂": {"pinyin": "guì", "meaning": "桂花；桂树"},
    "栖": {"pinyin": "qī", "meaning": "栖息；居住"},
    "株": {"pinyin": "zhū", "meaning": "株式；植株"},
    "栓": {"pinyin": "shuān", "meaning": "栓塞；木栓"},
    "桩": {"pinyin": "zhuāng", "meaning": "桩子；木桩"},
    "核": {"pinyin": "hé", "meaning": "核心；果核"},
    "逗": {"pinyin": "dòu", "meaning": "逗留；逗趣"},
    "栗": {"pinyin": "lì", "meaning": "栗子；板栗"},
    "贾": {"pinyin": "jiǎ", "meaning": "贾商；商人"},
    "酌": {"pinyin": "zhuó", "meaning": "酌情；斟酌"},
    "翅": {"pinyin": "chì", "meaning": "翅膀；鸟翅"},
    "辱": {"pinyin": "rǔ", "meaning": "侮辱；羞辱"},
    "原": {"pinyin": "yuán", "meaning": "原来；原因"},
    "逐": {"pinyin": "zhú", "meaning": "逐步；追逐"},
    "烈": {"pinyin": "liè", "meaning": "烈火；强烈"},
    "殉": {"pinyin": "xùn", "meaning": "殉职；殉国"},
    "顾": {"pinyin": "gù", "meaning": "顾客；照顾"},
    "顿": {"pinyin": "dùn", "meaning": "顿时；停顿"},
    "毙": {"pinyin": "bì", "meaning": "毙命；击毙"},
    "柴": {"pinyin": "chái", "meaning": "柴火；木柴"},
    "监": {"pinyin": "jiān", "meaning": "监督；监狱"},
    "党": {"pinyin": "dǎng", "meaning": "党员；政党"},
    "逞": {"pinyin": "chěng", "meaning": "逞强；逞能"},
    "晒": {"pinyin": "shài", "meaning": "晒太阳；晾晒"},
    "晃": {"pinyin": "huàng", "meaning": "晃动；摇晃"},
    "晌": {"pinyin": "shǎng", "meaning": "晌午；中午"},
    "剔": {"pinyin": "tī", "meaning": "剔除；挑剔"},
    "晕": {"pinyin": "yūn", "meaning": "晕倒；头晕"},
    "蚌": {"pinyin": "bàng", "meaning": "蚌壳；河蚌"},
    "畔": {"pinyin": "pàn", "meaning": "河畔；岸边"},
    "蚣": {"pinyin": "gōng", "meaning": "蜈蚣；虫名"},
    "蚪": {"pinyin": "dǒu", "meaning": "蝌蚪；幼蛙"},
    "蚓": {"pinyin": "yǐn", "meaning": "蚯蚓；虫名"},
    "圃": {"pinyin": "pǔ", "meaning": "菜圃；园圃"},
    "鸯": {"pinyin": "yāng", "meaning": "鸳鸯；水鸟"},
    "罢": {"pinyin": "bà", "meaning": "罢工；停止"},
    "峭": {"pinyin": "qiào", "meaning": "峭壁；陡峭"},
    "峨": {"pinyin": "é", "meaning": "峨眉；高峻"},
    "峻": {"pinyin": "jùn", "meaning": "峻岭；险峻"},
    "贼": {"pinyin": "zéi", "meaning": "小贼；盗贼"},
    "贿": {"pinyin": "huì", "meaning": "贿赂；行贿"},
    "赂": {"pinyin": "lù", "meaning": "贿赂；收买"},
    "赃": {"pinyin": "zāng", "meaning": "赃物；脏款"},
    "钾": {"pinyin": "jiǎ", "meaning": "钾肥；化学元素"},
    "铃": {"pinyin": "líng", "meaning": "铃铛；门铃"},
    "氧": {"pinyin": "yǎng", "meaning": "氧气；化学元素"},
    "氨": {"pinyin": "ān", "meaning": "氨气；化学物质"},
    "牺": {"pinyin": "xī", "meaning": "牺牲；献身"},
    "秤": {"pinyin": "chèng", "meaning": "秤杆；称重"},
    "租": {"pinyin": "zū", "meaning": "租房；出租"},
    "称": {"pinyin": "chēng", "meaning": "称呼；称赞"},
    "笋": {"pinyin": "sǔn", "meaning": "竹笋；嫩芽"},
    "赁": {"pinyin": "lìn", "meaning": "租赁；出租"},
    "射": {"pinyin": "shè", "meaning": "射击；发射"},
    "躬": {"pinyin": "gōng", "meaning": "躬身；亲自"},
    "殷": {"pinyin": "yīn", "meaning": "殷勤；殷切"},
    "舰": {"pinyin": "jiàn", "meaning": "军舰；战舰"},
    "舱": {"pinyin": "cāng", "meaning": "船舱；货舱"},
    "航": {"pinyin": "háng", "meaning": "航行；航空"},
    "耸": {"pinyin": "sǒng", "meaning": "耸立；高耸"},
    "爹": {"pinyin": "diē", "meaning": "爹爹；父亲"},
    "舀": {"pinyin": "yǎo", "meaning": "舀水；盛取"},
    "颁": {"pinyin": "bān", "meaning": "颁发；颁布"},
    "颂": {"pinyin": "sòng", "meaning": "颂扬；赞颂"},
    "翁": {"pinyin": "wēng", "meaning": "老翁；老人"},
    "胰": {"pinyin": "yí", "meaning": "胰腺；器官"},
    "脂": {"pinyin": "zhī", "meaning": "脂肪；油脂"},
    "胳": {"pinyin": "gē", "meaning": "胳膊；手臂"},
    "脐": {"pinyin": "qí", "meaning": "肚脐；脐带"},
    "脓": {"pinyin": "nóng", "meaning": "脓液；化脓"},
    "逛": {"pinyin": "guàng", "meaning": "逛街；闲逛"},
    "狸": {"pinyin": "lí", "meaning": "狐狸；动物"},
    "卿": {"pinyin": "qīng", "meaning": "卿相；爱卿"},
    "逢": {"pinyin": "féng", "meaning": "逢年；遇到"},
    "鸵": {"pinyin": "tuó", "meaning": "鸵鸟；大鸟"},
    "留": {"pinyin": "liú", "meaning": "留下；保留"},
    "鸳": {"pinyin": "yuān", "meaning": "鸳鸯；水鸟"},
    "皱": {"pinyin": "zhòu", "meaning": "皱纹；起皱"},
    "饿": {"pinyin": "è", "meaning": "饿肚子；饥饿"},
    "馁": {"pinyin": "něi", "meaning": "气馁；沮丧"},
}

def batch_update_characters_48():
    """第四十八批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_48_CHARACTERS.items():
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
    print("开始第四十八批批量更新一级汉字数据...")
    success = batch_update_characters_48()
    if success:
        print("第四十八批批量更新完成！")
    else:
        print("第四十八批批量更新失败！")
