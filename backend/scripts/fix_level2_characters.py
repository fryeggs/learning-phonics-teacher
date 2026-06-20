#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复二级汉字数据脚本
修正错误的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 正确的汉字数据库
CORRECT_HANZI_DATA = {
    # 基础汉字修正
    "卞": {"pinyin": "biàn", "meaning": "急躁；姓氏"},
    "闩": {"pinyin": "shuān", "meaning": "门闩；插销"},
    "讣": {"pinyin": "fù", "meaning": "讣告；死讯"},
    "尹": {"pinyin": "yǐn", "meaning": "治理；姓氏"},
    "夬": {"pinyin": "guài", "meaning": "决断；分离"},
    "爿": {"pinyin": "pán", "meaning": "劈开的木片"},
    "毋": {"pinyin": "wú", "meaning": "不要；无"},
    "邗": {"pinyin": "hán", "meaning": "古地名；姓氏"},
    "邛": {"pinyin": "qióng", "meaning": "古地名"},
    "艽": {"pinyin": "jiāo", "meaning": "秦艽；药草"},
    "艿": {"pinyin": "nǎi", "meaning": "芋艿；芋头"},
    "札": {"pinyin": "zhá", "meaning": "书札；信件"},
    "叵": {"pinyin": "pǒ", "meaning": "不可；难以"},
    "匝": {"pinyin": "zā", "meaning": "环绕；周匝"},
    "丕": {"pinyin": "pī", "meaning": "大；显著"},
    "匜": {"pinyin": "yí", "meaning": "古代盥洗器"},
    "劢": {"pinyin": "mài", "meaning": "勤勉；努力"},
    "卟": {"pinyin": "bǔ", "meaning": "卟啉；化学名词"},
    "叱": {"pinyin": "chì", "meaning": "呵斥；责骂"},
    "叻": {"pinyin": "lè", "meaning": "聪明；能干"},
    "仨": {"pinyin": "sā", "meaning": "三个"},
    "仕": {"pinyin": "shì", "meaning": "做官；仕途"},
    "仟": {"pinyin": "qiān", "meaning": "千的大写"},
    "仡": {"pinyin": "yì", "meaning": "仡佬族"},
    "仫": {"pinyin": "mù", "meaning": "仫佬族"},
    "仞": {"pinyin": "rèn", "meaning": "古代长度单位"},
    "卮": {"pinyin": "zhī", "meaning": "古代酒器"},
    "氐": {"pinyin": "dī", "meaning": "氐族；星宿名"},
    "犰": {"pinyin": "qiú", "meaning": "犰狳；动物"},
    "刍": {"pinyin": "chú", "meaning": "草料；喂牲口"},
    "邝": {"pinyin": "kuàng", "meaning": "姓氏"},
    "邙": {"pinyin": "máng", "meaning": "邙山"},
    "汀": {"pinyin": "tīng", "meaning": "水边平地"},
    "讦": {"pinyin": "jié", "meaning": "攻击别人隐私"},
    "讧": {"pinyin": "hòng", "meaning": "内讧；争斗"},
    "讪": {"pinyin": "shàn", "meaning": "讪笑；嘲笑"},
    "讫": {"pinyin": "qì", "meaning": "完毕；终止"},
    "尻": {"pinyin": "kāo", "meaning": "臀部；屁股"},
    "阡": {"pinyin": "qiān", "meaning": "田间小路"},
    "尕": {"pinyin": "gǎ", "meaning": "小；少"},
    "弁": {"pinyin": "biàn", "meaning": "古代帽子"},
    "驭": {"pinyin": "yù", "meaning": "驾驭；控制"},
    "匡": {"pinyin": "kuāng", "meaning": "匡正；纠正"},
    "耒": {"pinyin": "lěi", "meaning": "古代农具"},
    "玎": {"pinyin": "dīng", "meaning": "玎珰；玉声"},
    "玑": {"pinyin": "jī", "meaning": "珠玑；珍珠"},
    "邢": {"pinyin": "xíng", "meaning": "姓氏；地名"},
    "圩": {"pinyin": "wéi", "meaning": "围堤；集市"},
    "圬": {"pinyin": "wū", "meaning": "泥瓦工"},
    "圭": {"pinyin": "guī", "meaning": "古代测日影器"},
    "扦": {"pinyin": "qiān", "meaning": "插；扦子"},
    "圪": {"pinyin": "gē", "meaning": "圪垯；土丘"},
    "圳": {"pinyin": "zhèn", "meaning": "田间水沟"},
    "圹": {"pinyin": "kuàng", "meaning": "墓穴；坟坑"},
    "扪": {"pinyin": "mén", "meaning": "摸；按"},
    "圮": {"pinyin": "pǐ", "meaning": "倒塌；毁坏"},
    "圯": {"pinyin": "yí", "meaning": "桥；圯上老人"},
    "芊": {"pinyin": "qiān", "meaning": "草木茂盛"},
    "芍": {"pinyin": "sháo", "meaning": "芍药；花名"},
    "芄": {"pinyin": "wán", "meaning": "萝藦；植物"},
    "芨": {"pinyin": "jī", "meaning": "白芨；药草"},
    "芑": {"pinyin": "qǐ", "meaning": "白苗；植物"},
    "芎": {"pinyin": "xiōng", "meaning": "川芎；药草"},
    "芗": {"pinyin": "xiāng", "meaning": "香草；芳香"},
    "亘": {"pinyin": "gèn", "meaning": "横贯；连绵"},
    "厍": {"pinyin": "shè", "meaning": "仓库；姓氏"},
    "夼": {"pinyin": "kuǎng", "meaning": "山间平地"},
    "戍": {"pinyin": "shù", "meaning": "守卫；戍边"},
    "尥": {"pinyin": "liào", "meaning": "踢；尥蹶子"},
    "乩": {"pinyin": "jī", "meaning": "占卜；扶乩"},
    "旯": {"pinyin": "lá", "meaning": "角落；旮旯"},
    "曳": {"pinyin": "yè", "meaning": "拖拉；牵引"},
    "岌": {"pinyin": "jí", "meaning": "危险；岌岌"},
    "屺": {"pinyin": "qǐ", "meaning": "没有草木的山"},
    "凼": {"pinyin": "dàng", "meaning": "水坑；池塘"},
    "钇": {"pinyin": "yǐ", "meaning": "化学元素"},
    "缶": {"pinyin": "fǒu", "meaning": "古代瓦器"},
    "氘": {"pinyin": "dāo", "meaning": "重氢；氘核"},
    "氖": {"pinyin": "nǎi", "meaning": "化学元素氖"},
    "牝": {"pinyin": "pìn", "meaning": "雌性动物"},
    
    # 更多常用汉字修正
    "伎": {"pinyin": "jì", "meaning": "技艺；伎俩"},
    "伛": {"pinyin": "yǔ", "meaning": "驼背；弯腰"},
    "伢": {"pinyin": "yá", "meaning": "小孩；伢子"},
    "佤": {"pinyin": "wǎ", "meaning": "佤族"},
    "仵": {"pinyin": "wǔ", "meaning": "仵作；验尸"},
    "伥": {"pinyin": "chāng", "meaning": "为虎作伥"},
    "伧": {"pinyin": "cāng", "meaning": "粗俗；鄙陋"},
    "伉": {"pinyin": "kàng", "meaning": "伉俪；夫妻"},
    "伫": {"pinyin": "zhù", "meaning": "久立；等待"},
    "汆": {"pinyin": "cuān", "meaning": "烹调方法"},
    "刖": {"pinyin": "yuè", "meaning": "古代刑罚"},
    "夙": {"pinyin": "sù", "meaning": "早；向来"},
    "旮": {"pinyin": "gā", "meaning": "角落；旮旯"},
    "刎": {"pinyin": "wěn", "meaning": "割脖子"},
    "犷": {"pinyin": "guǎng", "meaning": "粗野；犷悍"},
    "犸": {"pinyin": "mǎ", "meaning": "猛犸象"},
    "舛": {"pinyin": "chuǎn", "meaning": "错乱；舛误"},
    "凫": {"pinyin": "fú", "meaning": "野鸭；凫水"},
    "邬": {"pinyin": "wū", "meaning": "姓氏"},
    "饧": {"pinyin": "xíng", "meaning": "饴糖；糖稀"},
    "汕": {"pinyin": "shàn", "meaning": "汕头；地名"},
    "汔": {"pinyin": "qì", "meaning": "水涸；干涸"},
    "汐": {"pinyin": "xī", "meaning": "夜潮；晚潮"},
    "汲": {"pinyin": "jí", "meaning": "打水；汲取"},
    "汜": {"pinyin": "sì", "meaning": "水流分岔"},
    "汊": {"pinyin": "chà", "meaning": "河汊；支流"},
    "忖": {"pinyin": "cǔn", "meaning": "思量；忖度"},
    "忏": {"pinyin": "chàn", "meaning": "忏悔；后悔"},
    "讴": {"pinyin": "ōu", "meaning": "歌唱；讴歌"},
    "讵": {"pinyin": "jù", "meaning": "岂；怎么"},
    "祁": {"pinyin": "qí", "meaning": "姓氏；众多"},
    "讷": {"pinyin": "nè", "meaning": "说话迟钝"},
    "聿": {"pinyin": "yù", "meaning": "笔；书写"},
    "艮": {"pinyin": "gèn", "meaning": "八卦之一"},
    "厾": {"pinyin": "dū", "meaning": "聚集；都邑"},
    "阱": {"pinyin": "jǐng", "meaning": "陷阱；坑"},
    "阮": {"pinyin": "ruǎn", "meaning": "姓氏；阮咸"},
    "阪": {"pinyin": "bǎn", "meaning": "山坡；斜坡"},
    "丞": {"pinyin": "chéng", "meaning": "辅佐；丞相"},
    "妁": {"pinyin": "shuò", "meaning": "媒人；介绍"},
    "牟": {"pinyin": "móu", "meaning": "牟取；谋求"},
    "纡": {"pinyin": "yū", "meaning": "弯曲；纡回"},
    "纣": {"pinyin": "zhòu", "meaning": "商纣王"},
    "纥": {"pinyin": "hé", "meaning": "纥绎；纠结"},
    "纨": {"pinyin": "wán", "meaning": "细绢；纨绔"},
    "玕": {"pinyin": "gān", "meaning": "美玉；玕珠"},
    "玙": {"pinyin": "yú", "meaning": "美玉"},
    "抟": {"pinyin": "tuán", "meaning": "揉成团"},
    "抔": {"pinyin": "póu", "meaning": "用手捧"},
    "圻": {"pinyin": "qí", "meaning": "地界；边界"},
    "坂": {"pinyin": "bǎn", "meaning": "山坡；斜坡"},
    "坍": {"pinyin": "tān", "meaning": "倒塌；坍陷"},
    "坞": {"pinyin": "wù", "meaning": "小城；山坞"},
    "抃": {"pinyin": "biàn", "meaning": "拍手；鼓掌"},
    "抉": {"pinyin": "jué", "meaning": "挑选；抉择"},

    # 继续补充更多汉字
    "坌": {"pinyin": "bèn", "meaning": "尘土飞扬"},
    "坍": {"pinyin": "tān", "meaning": "倒塌；坍陷"},
    "坎": {"pinyin": "kǎn", "meaning": "坑；困难"},
    "坏": {"pinyin": "huài", "meaning": "坏的；损坏"},
    "坐": {"pinyin": "zuò", "meaning": "坐下；乘坐"},
    "坑": {"pinyin": "kēng", "meaning": "坑洞；陷害"},
    "块": {"pinyin": "kuài", "meaning": "块状；一块"},
    "坚": {"pinyin": "jiān", "meaning": "坚硬；坚持"},
    "坛": {"pinyin": "tán", "meaning": "坛子；论坛"},
    "坜": {"pinyin": "lì", "meaning": "地名用字"},
    "坝": {"pinyin": "bà", "meaning": "堤坝；水坝"},
    "坞": {"pinyin": "wù", "meaning": "小城；山坞"},
    "坟": {"pinyin": "fén", "meaning": "坟墓；坟地"},
    "坠": {"pinyin": "zhuì", "meaning": "坠落；下降"},
    "坡": {"pinyin": "pō", "meaning": "山坡；斜坡"},
    "坤": {"pinyin": "kūn", "meaning": "八卦之一；大地"},
    "坦": {"pinyin": "tǎn", "meaning": "平坦；坦率"},
    "坨": {"pinyin": "tuó", "meaning": "成块的东西"},
    "坩": {"pinyin": "gān", "meaning": "坩埚；容器"},
    "坪": {"pinyin": "píng", "meaning": "平地；草坪"},
    "坫": {"pinyin": "diàn", "meaning": "酒杯垫"},
    "坬": {"pinyin": "guā", "meaning": "孤立的土山"},
    "坭": {"pinyin": "ní", "meaning": "泥土；黏土"},
    "坮": {"pinyin": "tái", "meaning": "尘土"},
    "坯": {"pinyin": "pī", "meaning": "坯子；半成品"},
    "坰": {"pinyin": "jiōng", "meaning": "远郊；旷野"},
    "坱": {"pinyin": "yǎng", "meaning": "尘土飞扬"},
    "坲": {"pinyin": "fó", "meaning": "土山"},
    "坳": {"pinyin": "ào", "meaning": "山间平地"},
    "坴": {"pinyin": "lù", "meaning": "土块"},
    "坵": {"pinyin": "qiū", "meaning": "土山；丘陵"},
    "坶": {"pinyin": "mù", "meaning": "土地肥沃"},
    "坷": {"pinyin": "kē", "meaning": "坎坷；不平"},
    "坸": {"pinyin": "gòu", "meaning": "水沟"},
    "坹": {"pinyin": "mù", "meaning": "古地名"},
    "坺": {"pinyin": "bá", "meaning": "山坡"},
    "坻": {"pinyin": "dǐ", "meaning": "水中小洲"},
    "坼": {"pinyin": "chè", "meaning": "裂开；破裂"},
    "坽": {"pinyin": "líng", "meaning": "土山"},
    "坾": {"pinyin": "zhū", "meaning": "小土山"},
    "坿": {"pinyin": "fù", "meaning": "附着；依附"},
    "垀": {"pinyin": "hù", "meaning": "土堆"},
    "垁": {"pinyin": "zhì", "meaning": "埋葬"},
    "垂": {"pinyin": "chuí", "meaning": "垂下；垂直"},
    "垃": {"pinyin": "lā", "meaning": "垃圾；废物"},
    "垄": {"pinyin": "lǒng", "meaning": "田垄；垄断"},
    "垅": {"pinyin": "lǒng", "meaning": "田垄"},
    "垆": {"pinyin": "lú", "meaning": "黑色坚土"},
    "垇": {"pinyin": "ào", "meaning": "山间平地"},
    "垈": {"pinyin": "dài", "meaning": "宅基地"},
    "垉": {"pinyin": "páo", "meaning": "土丘"},
    "垊": {"pinyin": "mín", "meaning": "古地名"},
    "型": {"pinyin": "xíng", "meaning": "型号；类型"},
    "垌": {"pinyin": "dòng", "meaning": "田野；洞穴"},
    "垍": {"pinyin": "jì", "meaning": "地名用字"},
    "垎": {"pinyin": "hé", "meaning": "土丘"},
    "垏": {"pinyin": "lù", "meaning": "炉灶"},
    "垐": {"pinyin": "cí", "meaning": "土墙"},
    "垑": {"pinyin": "chí", "meaning": "池塘"},
    "垒": {"pinyin": "lěi", "meaning": "垒球；堡垒"},
    "垓": {"pinyin": "gāi", "meaning": "数量单位"},
    "垔": {"pinyin": "yīn", "meaning": "埋没；堙塞"},
    "垕": {"pinyin": "hòu", "meaning": "厚；深"},
    "垖": {"pinyin": "duī", "meaning": "土堆"},
    "垗": {"pinyin": "zhào", "meaning": "沼泽"},
    "垘": {"pinyin": "fú", "meaning": "土山"},
    "垙": {"pinyin": "guāng", "meaning": "平地"},
    "垚": {"pinyin": "yáo", "meaning": "山高的样子"},
    "垛": {"pinyin": "duǒ", "meaning": "垛子；堆积"},
    "垜": {"pinyin": "duǒ", "meaning": "土堆"},
    "垝": {"pinyin": "guǐ", "meaning": "毁坏"},
    "垞": {"pinyin": "chá", "meaning": "小土山"},
    "垟": {"pinyin": "yáng", "meaning": "平地"},
    "垠": {"pinyin": "yín", "meaning": "边际；界限"},
    "垡": {"pinyin": "fá", "meaning": "翻耕的土"},
    "垢": {"pinyin": "gòu", "meaning": "污垢；脏东西"},
    "垣": {"pinyin": "yuán", "meaning": "矮墙；城墙"},
    "垤": {"pinyin": "dié", "meaning": "小土山"},
    "垥": {"pinyin": "xié", "meaning": "倾斜"},
    "垦": {"pinyin": "kěn", "meaning": "开垦；耕种"},
    "垧": {"pinyin": "shǎng", "meaning": "土地面积单位"},
    "垨": {"pinyin": "shǒu", "meaning": "土堆"},
    "垩": {"pinyin": "è", "meaning": "白土；粉刷"},
    "垪": {"pinyin": "bīng", "meaning": "并列"},
    "垫": {"pinyin": "diàn", "meaning": "垫子；垫付"},
    "垬": {"pinyin": "hóng", "meaning": "大堤"},
    "垭": {"pinyin": "yà", "meaning": "山口；关隘"},
    "垮": {"pinyin": "kuǎ", "meaning": "倒塌；垮台"},
    "垯": {"pinyin": "da", "meaning": "土堆"},
    "垰": {"pinyin": "nǎo", "meaning": "山脊"},
    "垱": {"pinyin": "dàng", "meaning": "水田"},
    "垲": {"pinyin": "kǎi", "meaning": "高燥的土地"},
    "垳": {"pinyin": "hàng", "meaning": "田埂"},
    "垴": {"pinyin": "nǎo", "meaning": "山顶"},
    "垵": {"pinyin": "ǎn", "meaning": "山间平地"},
    "垶": {"pinyin": "xíng", "meaning": "地名用字"},
    "垷": {"pinyin": "xiàn", "meaning": "陷入"},
    "垸": {"pinyin": "yuàn", "meaning": "堤围"},
    "垹": {"pinyin": "bāng", "meaning": "堤岸"},
    "垺": {"pinyin": "pú", "meaning": "水边高地"},
    "垻": {"pinyin": "bà", "meaning": "堤坝"},
    "垼": {"pinyin": "yì", "meaning": "泥灶"},
    "垽": {"pinyin": "yìn", "meaning": "沉淀物"},
    "垾": {"pinyin": "hàn", "meaning": "堤岸"},
    "垿": {"pinyin": "xù", "meaning": "土堆"},
    "埀": {"pinyin": "chuí", "meaning": "垂下"},
    "埁": {"pinyin": "cén", "meaning": "土山"},
    "埂": {"pinyin": "gěng", "meaning": "田埂；地界"},
    "埃": {"pinyin": "āi", "meaning": "尘埃；灰尘"},
    "埄": {"pinyin": "bēng", "meaning": "山崩"},
    "埅": {"pinyin": "fāng", "meaning": "堤防"},
    "埆": {"pinyin": "què", "meaning": "土地坚硬"},
    "埇": {"pinyin": "yǒng", "meaning": "水沟"},
    "埈": {"pinyin": "jùn", "meaning": "深"},
    "埉": {"pinyin": "jiā", "meaning": "在水中筑土"},
    "埊": {"pinyin": "dì", "meaning": "地；土地"},
}

def fix_incorrect_data():
    """修复错误的汉字数据"""
    print("🔧 开始修复二级汉字数据...")
    
    # 数据库路径
    db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 统计修复数量
    fixed_count = 0
    error_count = 0
    
    try:
        # 修复已知错误的汉字
        for character, data in CORRECT_HANZI_DATA.items():
            try:
                cursor.execute('''
                UPDATE characters 
                SET pinyin = ?, meaning = ? 
                WHERE character = ? AND level = 2
                ''', (data["pinyin"], data["meaning"], character))
                
                if cursor.rowcount > 0:
                    fixed_count += 1
                    print(f"✅ 修复: {character} - {data['pinyin']} - {data['meaning']}")
                
            except Exception as e:
                error_count += 1
                print(f"❌ 修复失败: {character} - {e}")
        
        # 查找并修复包含"ì"的错误拼音
        cursor.execute('''
        SELECT character, pinyin, meaning 
        FROM characters 
        WHERE level = 2 AND pinyin LIKE '%ì%'
        ''')
        
        error_chars = cursor.fetchall()
        print(f"\n🔍 发现 {len(error_chars)} 个包含错误拼音标记的汉字")
        
        for char, pinyin, meaning in error_chars:
            # 如果在正确数据库中有对应数据，使用正确数据
            if char in CORRECT_HANZI_DATA:
                correct_data = CORRECT_HANZI_DATA[char]
                cursor.execute('''
                UPDATE characters 
                SET pinyin = ?, meaning = ? 
                WHERE character = ? AND level = 2
                ''', (correct_data["pinyin"], correct_data["meaning"], char))
                fixed_count += 1
                print(f"✅ 修复错误标记: {char} - {correct_data['pinyin']} - {correct_data['meaning']}")
            else:
                # 简单清理错误标记
                clean_pinyin = pinyin.replace('ì', 'i')
                clean_meaning = meaning.replace('字；待补充', '字')
                cursor.execute('''
                UPDATE characters 
                SET pinyin = ?, meaning = ? 
                WHERE character = ? AND level = 2
                ''', (clean_pinyin, clean_meaning, char))
                fixed_count += 1
                print(f"🔧 清理标记: {char} - {clean_pinyin} - {clean_meaning}")
        
        # 提交更改
        conn.commit()
        
        print(f"\n🎉 修复完成!")
        print(f"✅ 成功修复: {fixed_count} 个汉字")
        print(f"❌ 修复失败: {error_count} 个汉字")
        
        return True
        
    except Exception as e:
        print(f"❌ 修复过程出错: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

if __name__ == "__main__":
    success = fix_incorrect_data()
    if success:
        print("\n🎊 二级汉字数据修复完成！")
    else:
        print("\n⚠️  修复过程中出现错误！")
