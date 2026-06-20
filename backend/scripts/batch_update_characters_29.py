#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十九批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十九批常用汉字数据（基于缺失列表）
BATCH_29_CHARACTERS = {
    # 基础汉字
    "丐": {"pinyin": "gài", "meaning": "乞丐；乞讨"},
    "扎": {"pinyin": "zhā", "meaning": "扎针；扎实"},
    "犬": {"pinyin": "quǎn", "meaning": "犬类；狗"},
    "歹": {"pinyin": "dǎi", "meaning": "歹人；坏"},
    "尤": {"pinyin": "yóu", "meaning": "尤其；特别"},
    "匹": {"pinyin": "pǐ", "meaning": "匹配；一匹"},
    "牙": {"pinyin": "yá", "meaning": "牙齿；象牙"},
    "屯": {"pinyin": "tún", "meaning": "屯积；村屯"},
    "戈": {"pinyin": "gē", "meaning": "戈矛；兵器"},
    "曰": {"pinyin": "yuē", "meaning": "曰说；说"},
    
    # 更多基础汉字
    "贝": {"pinyin": "bèi", "meaning": "贝壳；宝贝"},
    "冈": {"pinyin": "gāng", "meaning": "山冈；冈峦"},
    "午": {"pinyin": "wǔ", "meaning": "中午；午时"},
    "壬": {"pinyin": "rén", "meaning": "壬水；天干"},
    "夭": {"pinyin": "yāo", "meaning": "夭折；年轻"},
    "仁": {"pinyin": "rén", "meaning": "仁爱；仁慈"},
    "仆": {"pinyin": "pú", "meaning": "仆人；奴仆"},
    "仍": {"pinyin": "réng", "meaning": "仍然；依然"},
    "仅": {"pinyin": "jǐn", "meaning": "仅仅；只是"},
    "斤": {"pinyin": "jīn", "meaning": "斤两；重量"},
    
    # 更多常用字
    "介": {"pinyin": "jiè", "meaning": "介绍；中介"},
    "仑": {"pinyin": "lún", "meaning": "昆仑；山仑"},
    "凶": {"pinyin": "xiōng", "meaning": "凶恶；凶险"},
    "仓": {"pinyin": "cāng", "meaning": "仓库；粮仓"},
    "勿": {"pinyin": "wù", "meaning": "勿要；不要"},
    "欠": {"pinyin": "qiàn", "meaning": "欠债；缺欠"},
    "丹": {"pinyin": "dān", "meaning": "丹药；红色"},
    "匀": {"pinyin": "yún", "meaning": "匀称；均匀"},
    "乌": {"pinyin": "wū", "meaning": "乌鸦；黑色"},
    "勾": {"pinyin": "gōu", "meaning": "勾画；钩子"},
    
    # 更多字符
    "亢": {"pinyin": "kàng", "meaning": "亢奋；高昂"},
    "订": {"pinyin": "dìng", "meaning": "订购；预订"},
    "冗": {"pinyin": "rǒng", "meaning": "冗长；多余"},
    "讥": {"pinyin": "jī", "meaning": "讥笑；嘲讽"},
    "允": {"pinyin": "yǔn", "meaning": "允许；答应"},
    "邓": {"pinyin": "dèng", "meaning": "邓氏；姓氏"},
    "劝": {"pinyin": "quàn", "meaning": "劝说；劝告"},
    "幻": {"pinyin": "huàn", "meaning": "幻想；虚幻"},
    "刊": {"pinyin": "kān", "meaning": "刊物；杂志"},
    "未": {"pinyin": "wèi", "meaning": "未来；没有"},
    
    # 动作字
    "扑": {"pinyin": "pū", "meaning": "扑打；扑倒"},
    "卉": {"pinyin": "huì", "meaning": "花卉；草木"},
    "扒": {"pinyin": "bā", "meaning": "扒开；扒手"},
    "扔": {"pinyin": "rēng", "meaning": "扔掉；丢弃"},
    "甘": {"pinyin": "gān", "meaning": "甘甜；甘愿"},
    "艾": {"pinyin": "ài", "meaning": "艾草；艾叶"},
    "丙": {"pinyin": "bǐng", "meaning": "丙级；天干"},
    "厉": {"pinyin": "lì", "meaning": "厉害；严厉"},
    "夯": {"pinyin": "hāng", "meaning": "夯实；打夯"},
    "戊": {"pinyin": "wù", "meaning": "戊土；天干"},
    
    # 更多动作
    "轧": {"pinyin": "zhá", "meaning": "轧制；碾压"},
    "占": {"pinyin": "zhàn", "meaning": "占据；占有"},
    "凸": {"pinyin": "tū", "meaning": "凸出；突出"},
    "卢": {"pinyin": "lú", "meaning": "卢氏；姓氏"},
    "旦": {"pinyin": "dàn", "meaning": "旦夕；早晨"},
    "甲": {"pinyin": "jiǎ", "meaning": "甲级；盔甲"},
    "申": {"pinyin": "shēn", "meaning": "申请；申报"},
    "叮": {"pinyin": "dīng", "meaning": "叮咬；叮嘱"},
    "田": {"pinyin": "tián", "meaning": "田地；农田"},
    "由": {"pinyin": "yóu", "meaning": "由于；原因"},
    
    # 声音字
    "叭": {"pinyin": "bā", "meaning": "喇叭；号角"},
    "叽": {"pinyin": "jī", "meaning": "叽喳；鸟叫"},
    "叼": {"pinyin": "diāo", "meaning": "叼住；衔着"},
    "叫": {"pinyin": "jiào", "meaning": "叫喊；呼叫"},
    "叩": {"pinyin": "kòu", "meaning": "叩门；敲击"},
    "叨": {"pinyin": "dāo", "meaning": "叨扰；唠叨"},
    "另": {"pinyin": "lìng", "meaning": "另外；别的"},
    "冉": {"pinyin": "rǎn", "meaning": "冉冉；缓慢"},
    "皿": {"pinyin": "mǐn", "meaning": "皿器；器皿"},
    "凹": {"pinyin": "āo", "meaning": "凹陷；凹凸"},
    
    # 形状字
    "囚": {"pinyin": "qiú", "meaning": "囚犯；监禁"},
    "矢": {"pinyin": "shǐ", "meaning": "矢量；箭矢"},
    "乍": {"pinyin": "zhà", "meaning": "乍看；忽然"},
    "禾": {"pinyin": "hé", "meaning": "禾苗；庄稼"},
    "丘": {"pinyin": "qiū", "meaning": "丘陵；小山"},
    "仗": {"pinyin": "zhàng", "meaning": "仗义；依仗"},
    "仙": {"pinyin": "xiān", "meaning": "仙人；神仙"},
    "仔": {"pinyin": "zǐ", "meaning": "仔细；小孩"},
    "斥": {"pinyin": "chì", "meaning": "斥责；排斥"},
    "乎": {"pinyin": "hū", "meaning": "乎哉；语气"},
    
    # 更多常用字
    "丛": {"pinyin": "cóng", "meaning": "丛林；聚集"},
    "令": {"pinyin": "lìng", "meaning": "令人；命令"},
    "甩": {"pinyin": "shuǎi", "meaning": "甩手；抛弃"},
    "印": {"pinyin": "yìn", "meaning": "印章；印刷"},
    "尔": {"pinyin": "ěr", "meaning": "尔等；你们"},
    "匆": {"pinyin": "cōng", "meaning": "匆忙；急忙"},
    "卯": {"pinyin": "mǎo", "meaning": "卯时；地支"},
    "犯": {"pinyin": "fàn", "meaning": "犯罪；违犯"},
    "饥": {"pinyin": "jī", "meaning": "饥饿；饥荒"},
    "主": {"pinyin": "zhǔ", "meaning": "主人；主要"},
    
    # 姓氏字
    "冯": {"pinyin": "féng", "meaning": "冯氏；姓氏"},
    "玄": {"pinyin": "xuán", "meaning": "玄妙；深奥"},
    "汇": {"pinyin": "huì", "meaning": "汇集；汇率"},
    "汉": {"pinyin": "hàn", "meaning": "汉族；汉语"},
    "讯": {"pinyin": "xùn", "meaning": "讯息；审讯"},
    "尼": {"pinyin": "ní", "meaning": "尼姑；尼龙"},
    "弗": {"pinyin": "fú", "meaning": "弗如；不"},
    "弘": {"pinyin": "hóng", "meaning": "弘扬；宽广"},
    "辽": {"pinyin": "liáo", "meaning": "辽阔；辽宁"},
    "奴": {"pinyin": "nú", "meaning": "奴隶；奴仆"},
    
    # 更多字符
    "召": {"pinyin": "zhào", "meaning": "召唤；召集"},
    "孕": {"pinyin": "yùn", "meaning": "孕育；怀孕"},
    "圣": {"pinyin": "shèng", "meaning": "圣人；神圣"},
    "矛": {"pinyin": "máo", "meaning": "矛盾；长矛"},
    "纠": {"pinyin": "jiū", "meaning": "纠正；纠纷"},
    "邦": {"pinyin": "bāng", "meaning": "邦国；国家"},
    "迂": {"pinyin": "yū", "meaning": "迂回；迂腐"},
    "刑": {"pinyin": "xíng", "meaning": "刑罚；刑法"},
    "戎": {"pinyin": "róng", "meaning": "戎装；军事"},
    "吉": {"pinyin": "jí", "meaning": "吉利；吉祥"},
}

def batch_update_characters_29():
    """第二十九批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_29_CHARACTERS.items():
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
    print("开始第二十九批批量更新一级汉字数据...")
    success = batch_update_characters_29()
    if success:
        print("第二十九批批量更新完成！")
    else:
        print("第二十九批批量更新失败！")
