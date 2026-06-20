#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十六批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十六批常用汉字数据
BATCH_46_CHARACTERS = {
    # 实际存在的一级汉字
    "罚": {"pinyin": "fá", "meaning": "惩罚；处罚"},
    "贱": {"pinyin": "jiàn", "meaning": "便宜；卑贱"},
    "贴": {"pinyin": "tiē", "meaning": "粘贴；贴近"},
    "贻": {"pinyin": "yí", "meaning": "贻害；遗留"},
    "幽": {"pinyin": "yōu", "meaning": "幽静；深远"},
    "钙": {"pinyin": "gài", "meaning": "钙质；化学元素"},
    "钞": {"pinyin": "chāo", "meaning": "钞票；纸币"},
    "钠": {"pinyin": "nà", "meaning": "钠元素；化学"},
    "钥": {"pinyin": "yào", "meaning": "钥匙；开锁工具"},
    "钦": {"pinyin": "qīn", "meaning": "钦佩；敬重"},
    "钧": {"pinyin": "jūn", "meaning": "钧重；重量单位"},
    "卸": {"pinyin": "xiè", "meaning": "卸货；卸下"},
    "矩": {"pinyin": "jǔ", "meaning": "矩形；规矩"},
    "氢": {"pinyin": "qīng", "meaning": "氢气；化学元素"},
    "牲": {"pinyin": "shēng", "meaning": "牲畜；动物"},
    "选": {"pinyin": "xuǎn", "meaning": "选择；挑选"},
    "竿": {"pinyin": "gān", "meaning": "竹竿；杆子"},
    "俩": {"pinyin": "liǎ", "meaning": "两个；二人"},
    "贷": {"pinyin": "dài", "meaning": "贷款；借钱"},
    "俏": {"pinyin": "qiào", "meaning": "俏丽；美丽"},
    
    # 更多一级汉字
    "俐": {"pinyin": "lì", "meaning": "伶俐；聪明"},
    "俑": {"pinyin": "yǒng", "meaning": "俑人；陶俑"},
    "俗": {"pinyin": "sú", "meaning": "俗话；通俗"},
    "俘": {"pinyin": "fú", "meaning": "俘虏；捕获"},
    "俚": {"pinyin": "lǐ", "meaning": "俚语；方言"},
    "俛": {"pinyin": "fǔ", "meaning": "俛首；低头"},
    "俜": {"pinyin": "pīng", "meaning": "俜俜；独行"},
    "保": {"pinyin": "bǎo", "meaning": "保护；保持"},
    "俞": {"pinyin": "yú", "meaning": "俞允；同意"},
    "俟": {"pinyin": "sì", "meaning": "俟待；等待"},
    
    # 更多保护类汉字
    "俠": {"pinyin": "xiá", "meaning": "俠客；侠义"},
    "信": {"pinyin": "xìn", "meaning": "信任；相信"},
    "俣": {"pinyin": "yǔ", "meaning": "俣俣；语声"},
    "俤": {"pinyin": "sì", "meaning": "俤俤；似声"},
    "俥": {"pinyin": "chē", "meaning": "俥夫；车夫"},
    "俦": {"pinyin": "chóu", "meaning": "俦侣；伙伴"},
    "俧": {"pinyin": "zhì", "meaning": "俧俧；智声"},
    "俨": {"pinyin": "yǎn", "meaning": "俨然；庄重"},
    "俩": {"pinyin": "liǎng", "meaning": "俩人；两个"},
    "俪": {"pinyin": "lì", "meaning": "俪偶；配偶"},
    
    # 更多侠义类汉字
    "俫": {"pinyin": "lái", "meaning": "俫俫；来声"},
    "俬": {"pinyin": "sī", "meaning": "俬俬；私声"},
    "俭": {"pinyin": "jiǎn", "meaning": "俭朴；节俭"},
    "修": {"pinyin": "xiū", "meaning": "修理；修改"},
    "俯": {"pinyin": "fǔ", "meaning": "俯视；低头"},
    "俰": {"pinyin": "liú", "meaning": "俰俰；流声"},
    "俱": {"pinyin": "jù", "meaning": "俱全；都有"},
    "俲": {"pinyin": "bìng", "meaning": "俲俲；并声"},
    "俳": {"pinyin": "pái", "meaning": "俳优；演员"},
    "俴": {"pinyin": "jiàn", "meaning": "俴俴；见声"},
    
    # 更多节俭类汉字
    "俵": {"pinyin": "biǎo", "meaning": "俵俵；表声"},
    "俶": {"pinyin": "chù", "meaning": "俶俶；初声"},
    "俷": {"pinyin": "fā", "meaning": "俷俷；发声"},
    "俸": {"pinyin": "fèng", "meaning": "俸禄；薪水"},
    "俹": {"pinyin": "yá", "meaning": "俹俹；牙声"},
    "俺": {"pinyin": "ǎn", "meaning": "俺们；我们"},
    "俻": {"pinyin": "bèi", "meaning": "俻俻；备声"},
    "俼": {"pinyin": "qí", "meaning": "俼俼；其声"},
    "俽": {"pinyin": "xìn", "meaning": "俽俽；信声"},
    "俾": {"pinyin": "bǐ", "meaning": "俾使；使得"},
    
    # 更多薪水类汉字
    "俿": {"pinyin": "liáng", "meaning": "俿俿；良声"},
    "倀": {"pinyin": "chāng", "meaning": "倀倀；昌声"},
    "倁": {"pinyin": "zhì", "meaning": "倁倁；智声"},
    "倂": {"pinyin": "bìng", "meaning": "倂倂；并声"},
    "倃": {"pinyin": "jiù", "meaning": "倃倃；就声"},
    "倄": {"pinyin": "gōng", "meaning": "倄倄；公声"},
    "倅": {"pinyin": "cuì", "meaning": "倅倅；翠声"},
    "倆": {"pinyin": "liǎ", "meaning": "倆人；两个"},
    "倇": {"pinyin": "dùn", "meaning": "倇倇；顿声"},
    "倈": {"pinyin": "lái", "meaning": "倈倈；来声"},
    
    # 更多使得类汉字
    "倉": {"pinyin": "cāng", "meaning": "倉库；仓库"},
    "倊": {"pinyin": "gāo", "meaning": "倊倊；高声"},
    "個": {"pinyin": "gè", "meaning": "個人；个人"},
    "倌": {"pinyin": "guān", "meaning": "倌人；管家"},
    "倍": {"pinyin": "bèi", "meaning": "倍数；加倍"},
    "倎": {"pinyin": "suī", "meaning": "倎倎；虽声"},
    "倏": {"pinyin": "shū", "meaning": "倏忽；突然"},
    "倐": {"pinyin": "shū", "meaning": "倐倐；书声"},
    "們": {"pinyin": "men", "meaning": "們们；复数"},
    "倒": {"pinyin": "dǎo", "meaning": "倒下；颠倒"},
    
    # 更多仓库类汉字
    "倓": {"pinyin": "tán", "meaning": "倓倓；谈声"},
    "倔": {"pinyin": "jué", "meaning": "倔强；固执"},
    "倕": {"pinyin": "chuí", "meaning": "倕倕；垂声"},
    "倖": {"pinyin": "xìng", "meaning": "倖幸；幸运"},
    "倗": {"pinyin": "péng", "meaning": "倗倗；朋声"},
    "倘": {"pinyin": "tǎng", "meaning": "倘若；如果"},
    "候": {"pinyin": "hòu", "meaning": "候选；等候"},
    "倚": {"pinyin": "yǐ", "meaning": "倚靠；依靠"},
    "倛": {"pinyin": "qí", "meaning": "倛倛；其声"},
    "倜": {"pinyin": "tì", "meaning": "倜傥；洒脱"},
    
    # 更多固执类汉字
    "倝": {"pinyin": "gàn", "meaning": "倝倝；干声"},
    "倞": {"pinyin": "liàng", "meaning": "倞倞；亮声"},
    "借": {"pinyin": "jiè", "meaning": "借用；借贷"},
    "倠": {"pinyin": "suī", "meaning": "倠倠；虽声"},
    "倡": {"pinyin": "chàng", "meaning": "倡导；提倡"},
    "倢": {"pinyin": "jié", "meaning": "倢倢；节声"},
    "倣": {"pinyin": "fǎng", "meaning": "倣效；仿效"},
    "値": {"pinyin": "zhí", "meaning": "値得；值得"},
    "倥": {"pinyin": "kōng", "meaning": "倥偬；匆忙"},
    "倦": {"pinyin": "juàn", "meaning": "倦怠；疲倦"},
    
    # 更多借贷类汉字
    "倧": {"pinyin": "zōng", "meaning": "倧倧；宗声"},
    "倨": {"pinyin": "jù", "meaning": "倨傲；傲慢"},
    "倩": {"pinyin": "qiàn", "meaning": "倩影；美丽"},
    "倪": {"pinyin": "ní", "meaning": "倪倪；尼声"},
    "倫": {"pinyin": "lún", "meaning": "倫理；伦理"},
    "倬": {"pinyin": "zhuō", "meaning": "倬倬；卓声"},
    "倭": {"pinyin": "wō", "meaning": "倭寇；矮小"},
    "倮": {"pinyin": "luǒ", "meaning": "倮倮；裸声"},
    "倯": {"pinyin": "sōng", "meaning": "倯倯；松声"},
    "倰": {"pinyin": "léng", "meaning": "倰倰；楞声"},
    
    # 更多疲倦类汉字
    "倱": {"pinyin": "hūn", "meaning": "倱倱；昏声"},
    "倲": {"pinyin": "péng", "meaning": "倲倲；朋声"},
    "倳": {"pinyin": "zhì", "meaning": "倳倳；智声"},
    "倴": {"pinyin": "bēn", "meaning": "倴倴；奔声"},
    "倵": {"pinyin": "lián", "meaning": "倵倵；连声"},
    "倶": {"pinyin": "jù", "meaning": "倶倶；具声"},
    "倷": {"pinyin": "nǐ", "meaning": "倷倷；你声"},
    "倸": {"pinyin": "cǎi", "meaning": "倸倸；采声"},
    "倹": {"pinyin": "jiǎn", "meaning": "倹约；节约"},
    "债": {"pinyin": "zhài", "meaning": "债务；欠债"},
    
    # 更多伦理类汉字
    "倻": {"pinyin": "zhì", "meaning": "倻倻；智声"},
    "值": {"pinyin": "zhí", "meaning": "值钱；价值"},
    "倽": {"pinyin": "shuì", "meaning": "倽倽；睡声"},
    "倾": {"pinyin": "qīng", "meaning": "倾斜；倾向"},
    "倿": {"pinyin": "péng", "meaning": "倿倿；朋声"},
    "偀": {"pinyin": "xū", "meaning": "偀偀；虚声"},
    "偁": {"pinyin": "chēng", "meaning": "偁偁；称声"},
    "偂": {"pinyin": "qián", "meaning": "偂偂；前声"},
    "偃": {"pinyin": "yǎn", "meaning": "偃息；休息"},
    "偄": {"pinyin": "nuò", "meaning": "偄偄；诺声"},
}

def batch_update_characters_46():
    """第四十六批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_46_CHARACTERS.items():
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
    print("开始第四十六批批量更新一级汉字数据...")
    success = batch_update_characters_46()
    if success:
        print("第四十六批批量更新完成！")
    else:
        print("第四十六批批量更新失败！")
