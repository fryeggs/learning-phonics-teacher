#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十四批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十四批常用汉字数据
BATCH_34_CHARACTERS = {
    # 更多常用汉字
    "授": {"pinyin": "shòu", "meaning": "授予；传授"},
    "掀": {"pinyin": "xiān", "meaning": "掀起；掀开"},
    "掂": {"pinyin": "diān", "meaning": "掂量；估量"},
    "排": {"pinyin": "pái", "meaning": "排列；排队"},
    "掉": {"pinyin": "diào", "meaning": "掉落；丢失"},
    "掌": {"pinyin": "zhǎng", "meaning": "手掌；掌握"},
    "掏": {"pinyin": "tāo", "meaning": "掏出；掏钱"},
    "掐": {"pinyin": "qiā", "meaning": "掐住；掐断"},
    "掑": {"pinyin": "qí", "meaning": "掑取；奇取"},
    "排": {"pinyin": "péng", "meaning": "排击；碰击"},
    
    # 更多掌握类汉字
    "掓": {"pinyin": "shū", "meaning": "掓取；疏取"},
    "掔": {"pinyin": "qiān", "meaning": "掔引；牵引"},
    "掕": {"pinyin": "líng", "meaning": "掕取；零取"},
    "掖": {"pinyin": "yè", "meaning": "掖住；腋下"},
    "掗": {"pinyin": "yá", "meaning": "掗取；牙取"},
    "掘": {"pinyin": "jué", "meaning": "掘土；挖掘"},
    "掙": {"pinyin": "zhèng", "meaning": "掙扎；挣脱"},
    "掚": {"pinyin": "liáng", "meaning": "掚量；量取"},
    "掛": {"pinyin": "guà", "meaning": "掛起；悬挂"},
    "掜": {"pinyin": "nǐ", "meaning": "掜取；拟取"},
    
    # 更多挖掘类汉字
    "掝": {"pinyin": "huò", "meaning": "掝取；获取"},
    "掞": {"pinyin": "shàn", "meaning": "掞取；善取"},
    "掟": {"pinyin": "zhèng", "meaning": "掟取；正取"},
    "掠": {"pinyin": "lüè", "meaning": "掠夺；掠过"},
    "採": {"pinyin": "cǎi", "meaning": "採集；采摘"},
    "探": {"pinyin": "tàn", "meaning": "探索；探望"},
    "掣": {"pinyin": "chè", "meaning": "掣肘；牵制"},
    "掤": {"pinyin": "bīng", "meaning": "掤起；撑起"},
    "接": {"pinyin": "jiē", "meaning": "接受；接触"},
    "控": {"pinyin": "kòng", "meaning": "控制；控告"},
    
    # 更多控制类汉字
    "推": {"pinyin": "tuī", "meaning": "推动；推荐"},
    "掩": {"pinyin": "yǎn", "meaning": "掩盖；掩护"},
    "措": {"pinyin": "cuò", "meaning": "措施；措辞"},
    "掬": {"pinyin": "jū", "meaning": "掬水；捧水"},
    "掭": {"pinyin": "tiàn", "meaning": "掭取；舔取"},
    "掮": {"pinyin": "qián", "meaning": "掮客；中介"},
    "掯": {"pinyin": "kèn", "meaning": "掯价；压价"},
    "掰": {"pinyin": "bāi", "meaning": "掰开；分开"},
    "掱": {"pinyin": "pá", "meaning": "掱手；扒手"},
    "掲": {"pinyin": "jiē", "meaning": "掲示；揭示"},
    
    # 更多揭示类汉字
    "掳": {"pinyin": "lǔ", "meaning": "掳掠；掠夺"},
    "掴": {"pinyin": "guāi", "meaning": "掴打；打耳光"},
    "掵": {"pinyin": "mǐng", "meaning": "掵取；明取"},
    "掶": {"pinyin": "gāng", "meaning": "掶取；刚取"},
    "掷": {"pinyin": "zhì", "meaning": "掷出；投掷"},
    "掸": {"pinyin": "dǎn", "meaning": "掸尘；拂尘"},
    "掹": {"pinyin": "méng", "meaning": "掹取；蒙取"},
    "掺": {"pinyin": "chān", "meaning": "掺和；混合"},
    "掻": {"pinyin": "sāo", "meaning": "掻痒；搔痒"},
    "掼": {"pinyin": "guàn", "meaning": "掼蛋；摔蛋"},
    
    # 更多摔打类汉字
    "掽": {"pinyin": "pèng", "meaning": "掽撞；碰撞"},
    "掾": {"pinyin": "yuàn", "meaning": "掾吏；属官"},
    "掿": {"pinyin": "nuò", "meaning": "掿取；诺取"},
    "揀": {"pinyin": "jiǎn", "meaning": "揀选；挑选"},
    "揁": {"pinyin": "zhēng", "meaning": "揁取；争取"},
    "揂": {"pinyin": "jiū", "meaning": "揂酒；酒类"},
    "揃": {"pinyin": "jiǎn", "meaning": "揃齐；剪齐"},
    "揄": {"pinyin": "yú", "meaning": "揄扬；赞扬"},
    "揅": {"pinyin": "yán", "meaning": "揅究；研究"},
    "揆": {"pinyin": "kuí", "meaning": "揆度；揣度"},
    
    # 更多研究类汉字
    "揇": {"pinyin": "nǎn", "meaning": "揇取；难取"},
    "揈": {"pinyin": "hóng", "meaning": "揈取；宏取"},
    "揉": {"pinyin": "róu", "meaning": "揉搓；柔软"},
    "揊": {"pinyin": "hé", "meaning": "揊取；合取"},
    "揋": {"pinyin": "wèi", "meaning": "揋取；慰取"},
    "揌": {"pinyin": "sāi", "meaning": "揌塞；塞住"},
    "揍": {"pinyin": "zòu", "meaning": "揍打；殴打"},
    "揎": {"pinyin": "xuān", "meaning": "揎袖；卷袖"},
    "描": {"pinyin": "miáo", "meaning": "描写；描绘"},
    "提": {"pinyin": "tí", "meaning": "提起；提高"},
    
    # 更多提高类汉字
    "插": {"pinyin": "chā", "meaning": "插入；插花"},
    "揑": {"pinyin": "niē", "meaning": "揑造；捏造"},
    "插": {"pinyin": "sù", "meaning": "插取；速取"},
    "揓": {"pinyin": "sī", "meaning": "揓取；撕取"},
    "揔": {"pinyin": "zǒng", "meaning": "揔括；总括"},
    "揕": {"pinyin": "zhèn", "meaning": "揕刺；刺入"},
    "揖": {"pinyin": "yī", "meaning": "揖让；作揖"},
    "揗": {"pinyin": "shùn", "meaning": "揗取；顺取"},
    "揘": {"pinyin": "huáng", "meaning": "揘取；皇取"},
    "揙": {"pinyin": "bì", "meaning": "揙取；闭取"},
    
    # 更多作揖类汉字
    "揚": {"pinyin": "yáng", "meaning": "揚起；飞扬"},
    "換": {"pinyin": "huàn", "meaning": "換取；交换"},
    "揜": {"pinyin": "yǎn", "meaning": "揜盖；掩盖"},
    "揝": {"pinyin": "zǔn", "meaning": "揝取；遵取"},
    "揞": {"pinyin": "ǎn", "meaning": "揞住；按住"},
    "揟": {"pinyin": "xū", "meaning": "揟取；虚取"},
    "揠": {"pinyin": "yà", "meaning": "揠苗；拔苗"},
    "握": {"pinyin": "wò", "meaning": "握手；把握"},
    "揢": {"pinyin": "kē", "meaning": "揢取；科取"},
    "揣": {"pinyin": "chuāi", "meaning": "揣测；猜测"},
    
    # 更多猜测类汉字
    "揤": {"pinyin": "jí", "meaning": "揤取；急取"},
    "揥": {"pinyin": "tì", "meaning": "揥取；剃取"},
    "揦": {"pinyin": "là", "meaning": "揦取；腊取"},
    "揧": {"pinyin": "lǎ", "meaning": "揧取；喇取"},
    "揨": {"pinyin": "chéng", "meaning": "揨取；程取"},
    "揩": {"pinyin": "kāi", "meaning": "揩拭；擦拭"},
    "揪": {"pinyin": "jiū", "meaning": "揪住；抓住"},
    "揫": {"pinyin": "jiū", "meaning": "揫取；纠取"},
    "揬": {"pinyin": "tū", "meaning": "揬出；突出"},
    "揭": {"pinyin": "jiē", "meaning": "揭露；揭开"},
    
    # 更多揭露类汉字
    "揮": {"pinyin": "huī", "meaning": "揮手；挥舞"},
    "揯": {"pinyin": "gēng", "meaning": "揯取；更取"},
    "揰": {"pinyin": "chòng", "meaning": "揰击；冲击"},
    "揱": {"pinyin": "xiāo", "meaning": "揱取；消取"},
    "揲": {"pinyin": "shé", "meaning": "揲草；折草"},
    "揳": {"pinyin": "xiē", "meaning": "揳入；楔入"},
    "援": {"pinyin": "yuán", "meaning": "援助；支援"},
    "揵": {"pinyin": "jiàn", "meaning": "揵立；建立"},
    "揶": {"pinyin": "yé", "meaning": "揶揄；嘲笑"},
    "揷": {"pinyin": "chā", "meaning": "揷入；插入"},
    
    # 更多插入类汉字
    "揸": {"pinyin": "zhā", "meaning": "揸住；抓住"},
    "揹": {"pinyin": "bēi", "meaning": "揹负；背负"},
    "揺": {"pinyin": "yáo", "meaning": "揺动；摇动"},
    "揻": {"pinyin": "wēi", "meaning": "揻取；威取"},
    "揼": {"pinyin": "biān", "meaning": "揼打；鞭打"},
    "揽": {"pinyin": "lǎn", "meaning": "揽住；拉住"},
    "揾": {"pinyin": "wèn", "meaning": "揾取；问取"},
    "揿": {"pinyin": "qìn", "meaning": "揿住；按住"},
    "搀": {"pinyin": "chān", "meaning": "搀扶；搀和"},
    "搁": {"pinyin": "gē", "meaning": "搁置；放置"},
    
    # 更多放置类汉字
    "搂": {"pinyin": "lǒu", "meaning": "搂抱；拥抱"},
    "搃": {"pinyin": "zǒng", "meaning": "搃括；总括"},
    "搄": {"pinyin": "gēng", "meaning": "搄取；更取"},
    "搅": {"pinyin": "jiǎo", "meaning": "搅拌；搅动"},
    "搆": {"pinyin": "gòu", "meaning": "搆成；构成"},
    "搇": {"pinyin": "qín", "meaning": "搇取；勤取"},
    "搈": {"pinyin": "róng", "meaning": "搈取；容取"},
    "搉": {"pinyin": "què", "meaning": "搉取；确取"},
    "搊": {"pinyin": "chōu", "meaning": "搊取；抽取"},
    "搋": {"pinyin": "chuāi", "meaning": "搋取；揣取"},
    
    # 更多抽取类汉字
    "搌": {"pinyin": "zhǎn", "meaning": "搌布；抹布"},
    "損": {"pinyin": "sǔn", "meaning": "損失；损害"},
    "搎": {"pinyin": "sǔn", "meaning": "搎取；损取"},
    "搏": {"pinyin": "bó", "meaning": "搏斗；拼搏"},
    "搐": {"pinyin": "chù", "meaning": "搐动；抽搐"},
    "搑": {"pinyin": "róng", "meaning": "搑取；容取"},
    "搒": {"pinyin": "péng", "meaning": "搒击；棒击"},
    "搓": {"pinyin": "cuō", "meaning": "搓揉；搓洗"},
    "搔": {"pinyin": "sāo", "meaning": "搔痒；抓痒"},
    "搕": {"pinyin": "kē", "meaning": "搕取；科取"},
}

def batch_update_characters_34():
    """第三十四批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_34_CHARACTERS.items():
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
    print("开始第三十四批批量更新一级汉字数据...")
    success = batch_update_characters_34()
    if success:
        print("第三十四批批量更新完成！")
    else:
        print("第三十四批批量更新失败！")
