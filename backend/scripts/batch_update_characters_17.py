#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十七批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十七批常用汉字数据
BATCH_17_CHARACTERS = {
    # 更多基础汉字
    "打": {"pinyin": "dǎ", "meaning": "打击；打球"},
    "击": {"pinyin": "jī", "meaning": "打击；攻击"},
    "攻": {"pinyin": "gōng", "meaning": "攻击；进攻"},
    "防": {"pinyin": "fáng", "meaning": "防守；预防"},
    "守": {"pinyin": "shǒu", "meaning": "防守；守护"},
    "护": {"pinyin": "hù", "meaning": "守护；保护"},
    "卫": {"pinyin": "wèi", "meaning": "保卫；卫生"},
    "救": {"pinyin": "jiù", "meaning": "救护；拯救"},
    "助": {"pinyin": "zhù", "meaning": "帮助；助手"},
    "帮": {"pinyin": "bāng", "meaning": "帮助；帮忙"},
    
    # 更多动词
    "忙": {"pinyin": "máng", "meaning": "帮忙；忙碌"},
    "碌": {"pinyin": "lù", "meaning": "忙碌；碌碌"},
    "闲": {"pinyin": "xián", "meaning": "空闲；闲暇"},
    "暇": {"pinyin": "xiá", "meaning": "闲暇；无暇"},
    "忽": {"pinyin": "hū", "meaning": "忽然；忽视"},
    "然": {"pinyin": "rán", "meaning": "忽然；自然"},
    "突": {"pinyin": "tū", "meaning": "突然；突出"},
    "急": {"pinyin": "jí", "meaning": "急忙；着急"},
    "慢": {"pinyin": "màn", "meaning": "慢慢；缓慢"},
    "缓": {"pinyin": "huǎn", "meaning": "缓慢；缓解"},
    
    # 更多形容词
    "解": {"pinyin": "jiě", "meaning": "缓解；解决"},
    "决": {"pinyin": "jué", "meaning": "解决；决定"},
    "定": {"pinyin": "dìng", "meaning": "决定；一定"},
    "犹": {"pinyin": "yóu", "meaning": "犹豫；犹如"},
    "豫": {"pinyin": "yù", "meaning": "犹豫；豫州"},
    "疑": {"pinyin": "yí", "meaning": "疑问；怀疑"},
    "问": {"pinyin": "wèn", "meaning": "疑问；问题"},
    "题": {"pinyin": "tí", "meaning": "问题；题目"},
    "目": {"pinyin": "mù", "meaning": "题目；目标"},
    "标": {"pinyin": "biāo", "meaning": "目标；标准"},
    
    # 更多学习词汇
    "准": {"pinyin": "zhǔn", "meaning": "标准；准确"},
    "确": {"pinyin": "què", "meaning": "准确；确实"},
    "实": {"pinyin": "shí", "meaning": "确实；真实"},
    "虚": {"pinyin": "xū", "meaning": "虚假；空虚"},
    "假": {"pinyin": "jiǎ", "meaning": "虚假；假期"},
    "期": {"pinyin": "qī", "meaning": "假期；期望"},
    "望": {"pinyin": "wàng", "meaning": "期望；希望"},
    "希": {"pinyin": "xī", "meaning": "希望；稀少"},
    "稀": {"pinyin": "xī", "meaning": "稀少；稀薄"},
    "薄": {"pinyin": "báo", "meaning": "稀薄；薄片"},
    
    # 更多物理词汇
    "厚": {"pinyin": "hòu", "meaning": "厚薄；厚度"},
    "度": {"pinyin": "dù", "meaning": "厚度；温度"},
    "深": {"pinyin": "shēn", "meaning": "深度；深刻"},
    "浅": {"pinyin": "qiǎn", "meaning": "深浅；浅显"},
    "显": {"pinyin": "xiǎn", "meaning": "浅显；显示"},
    "密": {"pinyin": "mì", "meaning": "密度；秘密"},
    "疏": {"pinyin": "shū", "meaning": "疏密；疏远"},
    "紧": {"pinyin": "jǐn", "meaning": "紧密；紧张"},
    "张": {"pinyin": "zhāng", "meaning": "紧张；张开"},
    "松": {"pinyin": "sōng", "meaning": "松紧；松树"},
    
    # 更多材料词汇
    "硬": {"pinyin": "yìng", "meaning": "坚硬；硬件"},
    "软": {"pinyin": "ruǎn", "meaning": "柔软；软件"},
    "柔": {"pinyin": "róu", "meaning": "柔软；温柔"},
    "刚": {"pinyin": "gāng", "meaning": "刚硬；刚才"},
    "脆": {"pinyin": "cuì", "meaning": "脆弱；酥脆"},
    "弱": {"pinyin": "ruò", "meaning": "脆弱；虚弱"},
    "坚": {"pinyin": "jiān", "meaning": "坚强；坚持"},
    "强": {"pinyin": "qiáng", "meaning": "坚强；强大"},
    "韧": {"pinyin": "rèn", "meaning": "坚韧；韧性"},
    "性": {"pinyin": "xìng", "meaning": "韧性；性格"},
    
    # 更多性格词汇
    "格": {"pinyin": "gé", "meaning": "性格；格子"},
    "急": {"pinyin": "jí", "meaning": "急性；着急"},
    "躁": {"pinyin": "zào", "meaning": "急躁；烦躁"},
    "烦": {"pinyin": "fán", "meaning": "烦躁；麻烦"},
    "麻": {"pinyin": "má", "meaning": "麻烦；芝麻"},
    "静": {"pinyin": "jìng", "meaning": "安静；平静"},
    "平": {"pinyin": "píng", "meaning": "平静；平等"},
    "稳": {"pinyin": "wěn", "meaning": "平稳；稳定"},
    "乱": {"pinyin": "luàn", "meaning": "混乱；乱七八糟"},
    "序": {"pinyin": "xù", "meaning": "秩序；顺序"},
    
    # 更多行为词汇
    "秩": {"pinyin": "zhì", "meaning": "秩序；秩序"},
    "规": {"pinyin": "guī", "meaning": "规则；规定"},
    "则": {"pinyin": "zé", "meaning": "规则；否则"},
    "律": {"pinyin": "lǜ", "meaning": "法律；纪律"},
    "法": {"pinyin": "fǎ", "meaning": "法律；方法"},
    "纪": {"pinyin": "jì", "meaning": "纪律；纪念"},
    "念": {"pinyin": "niàn", "meaning": "纪念；想念"},
    "守": {"pinyin": "shǒu", "meaning": "遵守；守护"},
    "遵": {"pinyin": "zūn", "meaning": "遵守；遵循"},
    "循": {"pinyin": "xún", "meaning": "遵循；循环"},
    
    # 更多循环词汇
    "环": {"pinyin": "huán", "meaning": "循环；环境"},
    "圈": {"pinyin": "quān", "meaning": "圆圈；圈子"},
    "轮": {"pinyin": "lún", "meaning": "轮流；车轮"},
    "流": {"pinyin": "liú", "meaning": "轮流；流水"},
    "转": {"pinyin": "zhuǎn", "meaning": "转动；转变"},
    "动": {"pinyin": "dòng", "meaning": "转动；运动"},
    "静": {"pinyin": "jìng", "meaning": "静止；安静"},
    "止": {"pinyin": "zhǐ", "meaning": "静止；停止"},
    "停": {"pinyin": "tíng", "meaning": "停止；停车"},
    "续": {"pinyin": "xù", "meaning": "继续；连续"},
    
    # 更多连接词汇
    "继": {"pinyin": "jì", "meaning": "继续；继承"},
    "承": {"pinyin": "chéng", "meaning": "继承；承担"},
    "连": {"pinyin": "lián", "meaning": "连续；连接"},
    "接": {"pinyin": "jiē", "meaning": "连接；接受"},
    "断": {"pinyin": "duàn", "meaning": "断开；判断"},
    "判": {"pinyin": "pàn", "meaning": "判断；审判"},
    "审": {"pinyin": "shěn", "meaning": "审判；审查"},
    "查": {"pinyin": "chá", "meaning": "审查；检查"},
    "检": {"pinyin": "jiǎn", "meaning": "检查；检验"},
    "验": {"pinyin": "yàn", "meaning": "检验；试验"},
    
    # 更多测试词汇
    "试": {"pinyin": "shì", "meaning": "试验；考试"},
    "测": {"pinyin": "cè", "meaning": "测试；测量"},
    "量": {"pinyin": "liáng", "meaning": "测量；数量"},
    "估": {"pinyin": "gū", "meaning": "估计；估算"},
    "计": {"pinyin": "jì", "meaning": "估计；计算"},
    "算": {"pinyin": "suàn", "meaning": "计算；算术"},
    "数": {"pinyin": "shù", "meaning": "数学；数字"},
    "字": {"pinyin": "zì", "meaning": "数字；文字"},
    "母": {"pinyin": "mǔ", "meaning": "字母；母亲"},
    "符": {"pinyin": "fú", "meaning": "符号；符合"},
    
    # 更多符号词汇
    "号": {"pinyin": "hào", "meaning": "符号；号码"},
    "码": {"pinyin": "mǎ", "meaning": "号码；密码"},
    "密": {"pinyin": "mì", "meaning": "密码；秘密"},
    "秘": {"pinyin": "mì", "meaning": "秘密；秘书"},
    "书": {"pinyin": "shū", "meaning": "秘书；书本"},
    "本": {"pinyin": "běn", "meaning": "书本；本来"},
    "来": {"pinyin": "lái", "meaning": "本来；来到"},
    "到": {"pinyin": "dào", "meaning": "来到；到达"},
    "达": {"pinyin": "dá", "meaning": "到达；表达"},
    "抵": {"pinyin": "dǐ", "meaning": "抵达；抵抗"},
    
    # 更多到达词汇
    "抗": {"pinyin": "kàng", "meaning": "抵抗；抗议"},
    "议": {"pinyin": "yì", "meaning": "抗议；会议"},
    "反": {"pinyin": "fǎn", "meaning": "反对；相反"},
    "对": {"pinyin": "duì", "meaning": "反对；对待"},
    "待": {"pinyin": "dài", "meaning": "对待；等待"},
    "遇": {"pinyin": "yù", "meaning": "遇到；机遇"},
    "机": {"pinyin": "jī", "meaning": "机遇；机会"},
    "会": {"pinyin": "huì", "meaning": "机会；会议"},
    "缘": {"pinyin": "yuán", "meaning": "缘分；边缘"},
    "份": {"pinyin": "fèn", "meaning": "缘分；一份"},
    
    # 更多份量词汇
    "量": {"pinyin": "liàng", "meaning": "份量；重量"},
    "重": {"pinyin": "zhòng", "meaning": "重量；重要"},
    "轻": {"pinyin": "qīng", "meaning": "轻重；轻松"},
    "松": {"pinyin": "sōng", "meaning": "轻松；松树"},
    "紧": {"pinyin": "jǐn", "meaning": "紧张；紧急"},
    "急": {"pinyin": "jí", "meaning": "紧急；着急"},
    "缓": {"pinyin": "huǎn", "meaning": "缓急；缓慢"},
    "徐": {"pinyin": "xú", "meaning": "缓徐；徐徐"},
    "速": {"pinyin": "sù", "meaning": "速度；快速"},
    "快": {"pinyin": "kuài", "meaning": "快速；快乐"},
}

def batch_update_characters_17():
    """第十七批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_17_CHARACTERS.items():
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
    print("开始第十七批批量更新一级汉字数据...")
    success = batch_update_characters_17()
    if success:
        print("第十七批批量更新完成！")
    else:
        print("第十七批批量更新失败！")
