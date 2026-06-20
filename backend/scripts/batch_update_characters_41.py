#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十一批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十一批常用汉字数据（基于缺失列表的常用汉字）
BATCH_41_CHARACTERS = {
    # 基于缺失列表的常用汉字
    "殴": {"pinyin": "ōu", "meaning": "殴打；打击"},
    "歧": {"pinyin": "qí", "meaning": "歧视；分歧"},
    "卓": {"pinyin": "zhuó", "meaning": "卓越；杰出"},
    "哎": {"pinyin": "āi", "meaning": "哎呀；感叹"},
    "咕": {"pinyin": "gū", "meaning": "咕噜；声音"},
    "呵": {"pinyin": "hē", "meaning": "呵护；呵斥"},
    "咙": {"pinyin": "lóng", "meaning": "咽喉；喉咙"},
    "迪": {"pinyin": "dí", "meaning": "启迪；迪斯科"},
    "呻": {"pinyin": "shēn", "meaning": "呻吟；痛苦"},
    "咒": {"pinyin": "zhòu", "meaning": "咒语；诅咒"},
    
    # 更多声音类汉字
    "咋": {"pinyin": "zǎ", "meaning": "咋样；怎么"},
    "咄": {"pinyin": "duō", "meaning": "咄咄；惊叹"},
    "凯": {"pinyin": "kǎi", "meaning": "凯旋；胜利"},
    "贩": {"pinyin": "fàn", "meaning": "贩卖；商贩"},
    "贬": {"pinyin": "biǎn", "meaning": "贬低；贬值"},
    "贮": {"pinyin": "zhù", "meaning": "贮存；储藏"},
    "钓": {"pinyin": "diào", "meaning": "钓鱼；垂钓"},
    "迭": {"pinyin": "dié", "meaning": "迭代；重叠"},
    "氛": {"pinyin": "fēn", "meaning": "氛围；气氛"},
    "垂": {"pinyin": "chuí", "meaning": "垂直；下垂"},
    
    # 更多动作类汉字
    "牧": {"pinyin": "mù", "meaning": "牧场；放牧"},
    "秆": {"pinyin": "gǎn", "meaning": "秸秆；茎秆"},
    "秉": {"pinyin": "bǐng", "meaning": "秉承；秉性"},
    "佳": {"pinyin": "jiā", "meaning": "佳人；美好"},
    "侍": {"pinyin": "shì", "meaning": "侍候；服侍"},
    "使": {"pinyin": "shǐ", "meaning": "使用；使者"},
    "侠": {"pinyin": "xiá", "meaning": "侠客；大侠"},
    "侥": {"pinyin": "jiǎo", "meaning": "侥幸；幸运"},
    "版": {"pinyin": "bǎn", "meaning": "版本；出版"},
    "侄": {"pinyin": "zhí", "meaning": "侄子；侄女"},
    
    # 更多人物类汉字
    "侦": {"pinyin": "zhēn", "meaning": "侦探；侦察"},
    "侣": {"pinyin": "lǚ", "meaning": "伴侣；同侣"},
    "凭": {"pinyin": "píng", "meaning": "凭借；凭证"},
    "侨": {"pinyin": "qiáo", "meaning": "华侨；侨胞"},
    "佩": {"pinyin": "pèi", "meaning": "佩戴；佩服"},
    "侈": {"pinyin": "chǐ", "meaning": "奢侈；侈谈"},
    "依": {"pinyin": "yī", "meaning": "依靠；依赖"},
    "卑": {"pinyin": "bēi", "meaning": "卑微；卑鄙"},
    "迫": {"pinyin": "pò", "meaning": "迫切；逼迫"},
    "欣": {"pinyin": "xīn", "meaning": "欣赏；欣喜"},
    
    # 更多情感类汉字
    "舍": {"pinyin": "shě", "meaning": "舍弃；宿舍"},
    "肴": {"pinyin": "yáo", "meaning": "肴馔；菜肴"},
    "采": {"pinyin": "cǎi", "meaning": "采摘；采用"},
    "觅": {"pinyin": "mì", "meaning": "觅食；寻觅"},
    "乳": {"pinyin": "rǔ", "meaning": "乳汁；牛奶"},
    "贪": {"pinyin": "tān", "meaning": "贪心；贪婪"},
    "贫": {"pinyin": "pín", "meaning": "贫穷；贫困"},
    "忿": {"pinyin": "fèn", "meaning": "忿怒；愤怒"},
    "肿": {"pinyin": "zhǒng", "meaning": "肿胀；浮肿"},
    "胀": {"pinyin": "zhàng", "meaning": "胀大；膨胀"},
    
    # 更多身体类汉字
    "股": {"pinyin": "gǔ", "meaning": "股票；大腿"},
    "肮": {"pinyin": "āng", "meaning": "肮脏；污秽"},
    "肪": {"pinyin": "fáng", "meaning": "脂肪；肥肪"},
    "胁": {"pinyin": "xié", "meaning": "胁迫；威胁"},
    "狞": {"pinyin": "níng", "meaning": "狰狞；凶恶"},
    "饰": {"pinyin": "shì", "meaning": "装饰；首饰"},
    "饱": {"pinyin": "bǎo", "meaning": "饱满；吃饱"},
    "饲": {"pinyin": "sì", "meaning": "饲料；饲养"},
    "京": {"pinyin": "jīng", "meaning": "京城；北京"},
    "疟": {"pinyin": "nüè", "meaning": "疟疾；疾病"},
    
    # 更多疾病类汉字
    "疙": {"pinyin": "gē", "meaning": "疙瘩；肿块"},
    "疚": {"pinyin": "jiù", "meaning": "疚心；内疚"},
    "剂": {"pinyin": "jì", "meaning": "药剂；剂量"},
    "卒": {"pinyin": "zú", "meaning": "士卒；突然"},
    "郊": {"pinyin": "jiāo", "meaning": "郊外；郊区"},
    "庚": {"pinyin": "gēng", "meaning": "庚子；天干"},
    "氓": {"pinyin": "méng", "meaning": "流氓；氓民"},
    "闸": {"pinyin": "zhá", "meaning": "闸门；水闸"},
    "郑": {"pinyin": "zhèng", "meaning": "郑重；姓氏"},
    "券": {"pinyin": "quàn", "meaning": "券商；票券"},
    
    # 更多商业类汉字
    "炬": {"pinyin": "jù", "meaning": "火炬；火把"},
    "炊": {"pinyin": "chuī", "meaning": "炊事；做饭"},
    "炕": {"pinyin": "kàng", "meaning": "火炕；炕头"},
    "炎": {"pinyin": "yán", "meaning": "炎热；发炎"},
    "沫": {"pinyin": "mò", "meaning": "泡沫；唾沫"},
    "泄": {"pinyin": "xiè", "meaning": "泄露；排泄"},
    "沽": {"pinyin": "gū", "meaning": "沽酒；沽名"},
    "沾": {"pinyin": "zhān", "meaning": "沾染；沾光"},
    "沮": {"pinyin": "jǔ", "meaning": "沮丧；阻沮"},
    "泡": {"pinyin": "pào", "meaning": "泡沫；水泡"},
    
    # 更多水相关汉字
    "注": {"pinyin": "zhù", "meaning": "注意；注入"},
    "泞": {"pinyin": "nìng", "meaning": "泥泞；泞滑"},
    "泻": {"pinyin": "xiè", "meaning": "泻药；腹泻"},
    "泌": {"pinyin": "mì", "meaning": "分泌；泌尿"},
    "沸": {"pinyin": "fèi", "meaning": "沸腾；沸水"},
    "沼": {"pinyin": "zhǎo", "meaning": "沼泽；池沼"},
    "波": {"pinyin": "bō", "meaning": "波浪；波动"},
    "泼": {"pinyin": "pō", "meaning": "泼水；泼辣"},
    "泽": {"pinyin": "zé", "meaning": "泽润；恩泽"},
    "怔": {"pinyin": "zhèng", "meaning": "怔忡；发怔"},
    
    # 更多心理类汉字
    "怜": {"pinyin": "lián", "meaning": "怜悯；可怜"},
    "怡": {"pinyin": "yí", "meaning": "怡然；怡悦"},
    "宛": {"pinyin": "wǎn", "meaning": "宛如；宛转"},
    "郎": {"pinyin": "láng", "meaning": "郎君；新郎"},
    "诗": {"pinyin": "shī", "meaning": "诗歌；诗人"},
    "衬": {"pinyin": "chèn", "meaning": "衬托；衬衫"},
    "诞": {"pinyin": "dàn", "meaning": "诞生；荒诞"},
    "诡": {"pinyin": "guǐ", "meaning": "诡异；诡计"},
    "详": {"pinyin": "xiáng", "meaning": "详细；详情"},
    "肃": {"pinyin": "sù", "meaning": "肃静；严肃"},
    
    # 更多严肃类汉字
    "隶": {"pinyin": "lì", "meaning": "隶属；奴隶"},
    "屉": {"pinyin": "tì", "meaning": "抽屉；屉子"},
    "届": {"pinyin": "jiè", "meaning": "届时；应届"},
    "屈": {"pinyin": "qū", "meaning": "屈服；委屈"},
    "孟": {"pinyin": "mèng", "meaning": "孟春；姓氏"},
    "陌": {"pinyin": "mò", "meaning": "陌生；田陌"},
    "孤": {"pinyin": "gū", "meaning": "孤独；孤儿"},
    "陕": {"pinyin": "shǎn", "meaning": "陕西；陕北"},
    "函": {"pinyin": "hán", "meaning": "函数；信函"},
    "限": {"pinyin": "xiàn", "meaning": "限制；期限"},
    
    # 更多限制类汉字
    "妮": {"pinyin": "nī", "meaning": "妮子；小妮"},
    "姆": {"pinyin": "mǔ", "meaning": "保姆；姆妈"},
    "迢": {"pinyin": "tiáo", "meaning": "迢遥；遥远"},
    "参": {"pinyin": "cān", "meaning": "参加；参考"},
    "艰": {"pinyin": "jiān", "meaning": "艰难；艰苦"},
    "绅": {"pinyin": "shēn", "meaning": "绅士；乡绅"},
    "驹": {"pinyin": "jū", "meaning": "驹马；小马"},
    "驻": {"pinyin": "zhù", "meaning": "驻扎；驻守"},
    "绊": {"pinyin": "bàn", "meaning": "绊倒；羁绊"},
    "驼": {"pinyin": "tuó", "meaning": "骆驼；驼背"},
    
    # 更多动物类汉字
    "绍": {"pinyin": "shào", "meaning": "绍兴；介绍"},
    "绎": {"pinyin": "yì", "meaning": "绎思；演绎"},
    "贯": {"pinyin": "guàn", "meaning": "贯通；一贯"},
    "契": {"pinyin": "qì", "meaning": "契约；契机"},
    "玷": {"pinyin": "diàn", "meaning": "玷污；污玷"},
    "珍": {"pinyin": "zhēn", "meaning": "珍贵；珍惜"},
    "玲": {"pinyin": "líng", "meaning": "玲珑；玲玲"},
    "珊": {"pinyin": "shān", "meaning": "珊瑚；珊珊"},
    "玻": {"pinyin": "bō", "meaning": "玻璃；玻璃"},
    "毒": {"pinyin": "dú", "meaning": "毒药；中毒"},
}

def batch_update_characters_41():
    """第四十一批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_41_CHARACTERS.items():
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
    print("开始第四十一批批量更新一级汉字数据...")
    success = batch_update_characters_41()
    if success:
        print("第四十一批批量更新完成！")
    else:
        print("第四十一批批量更新失败！")
