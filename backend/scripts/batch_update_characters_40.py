#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十批常用汉字数据（专注于更常用的汉字）
BATCH_40_CHARACTERS = {
    # 更多常用汉字
    "磡": {"pinyin": "kàn", "meaning": "磡石；坎石"},
    "磢": {"pinyin": "chuāng", "meaning": "磢石；窗石"},
    "磣": {"pinyin": "chěn", "meaning": "磣牙；硌牙"},
    "磤": {"pinyin": "yǐn", "meaning": "磤石；隐石"},
    "磥": {"pinyin": "lěi", "meaning": "磥石；垒石"},
    "磦": {"pinyin": "bá", "meaning": "磦石；拔石"},
    "磧": {"pinyin": "qì", "meaning": "磧石；沙漠"},
    "磨": {"pinyin": "mó", "meaning": "磨练；磨坊"},
    "磩": {"pinyin": "qì", "meaning": "磩石；器石"},
    "磪": {"pinyin": "cuī", "meaning": "磪石；催石"},
    
    # 更多磨练类汉字
    "磫": {"pinyin": "cuī", "meaning": "磫石；摧石"},
    "磬": {"pinyin": "qìng", "meaning": "磬石；乐器"},
    "磭": {"pinyin": "zhuó", "meaning": "磭石；琢石"},
    "磮": {"pinyin": "lù", "meaning": "磮石；录石"},
    "磯": {"pinyin": "jī", "meaning": "磯石；矶石"},
    "磰": {"pinyin": "sǎn", "meaning": "磰石；散石"},
    "磱": {"pinyin": "lěi", "meaning": "磱石；垒石"},
    "磲": {"pinyin": "qú", "meaning": "磲石；渠石"},
    "磳": {"pinyin": "zēng", "meaning": "磳石；增石"},
    "磴": {"pinyin": "dèng", "meaning": "磴道；石阶"},
    
    # 更多石阶类汉字
    "磵": {"pinyin": "jiàn", "meaning": "磵石；涧石"},
    "磶": {"pinyin": "bá", "meaning": "磶石；拔石"},
    "磷": {"pinyin": "lín", "meaning": "磷火；磷酸"},
    "磸": {"pinyin": "dìng", "meaning": "磸石；定石"},
    "磹": {"pinyin": "tán", "meaning": "磹石；谈石"},
    "磺": {"pinyin": "huáng", "meaning": "磺酸；硫磺"},
    "磻": {"pinyin": "pán", "meaning": "磻石；盘石"},
    "磼": {"pinyin": "yì", "meaning": "磼石；易石"},
    "磽": {"pinyin": "qiāo", "meaning": "磽薄；瘠薄"},
    "磾": {"pinyin": "dī", "meaning": "磾石；低石"},
    
    # 更多磷酸类汉字
    "磿": {"pinyin": "lì", "meaning": "磿石；立石"},
    "礀": {"pinyin": "jiàn", "meaning": "礀石；建石"},
    "礁": {"pinyin": "jiāo", "meaning": "礁石；暗礁"},
    "礂": {"pinyin": "kē", "meaning": "礂石；科石"},
    "礃": {"pinyin": "zhì", "meaning": "礃石；质石"},
    "礄": {"pinyin": "qiāo", "meaning": "礄石；敲石"},
    "礅": {"pinyin": "dūn", "meaning": "礅子；墩子"},
    "礆": {"pinyin": "jiǎn", "meaning": "礆性；碱性"},
    "礇": {"pinyin": "yù", "meaning": "礇石；玉石"},
    "礈": {"pinyin": "pí", "meaning": "礈石；皮石"},
    
    # 更多礁石类汉字
    "礉": {"pinyin": "hé", "meaning": "礉石；合石"},
    "礊": {"pinyin": "kē", "meaning": "礊石；科石"},
    "礋": {"pinyin": "zá", "meaning": "礋石；杂石"},
    "礌": {"pinyin": "léi", "meaning": "礌石；雷石"},
    "礍": {"pinyin": "ài", "meaning": "礍石；碍石"},
    "礎": {"pinyin": "chǔ", "meaning": "礎石；基础"},
    "礏": {"pinyin": "yè", "meaning": "礏石；业石"},
    "礐": {"pinyin": "què", "meaning": "礐石；确石"},
    "礑": {"pinyin": "dàng", "meaning": "礑石；荡石"},
    "礒": {"pinyin": "yù", "meaning": "礒石；玉石"},
    
    # 更多基础类汉字
    "礓": {"pinyin": "lì", "meaning": "礓石；砾石"},
    "礔": {"pinyin": "pì", "meaning": "礔石；劈石"},
    "礕": {"pinyin": "pào", "meaning": "礕石；炮石"},
    "礖": {"pinyin": "yù", "meaning": "礖石；玉石"},
    "礗": {"pinyin": "pīn", "meaning": "礗石；拼石"},
    "礘": {"pinyin": "yù", "meaning": "礘石；玉石"},
    "礙": {"pinyin": "ài", "meaning": "礙事；障碍"},
    "礚": {"pinyin": "kē", "meaning": "礚石；科石"},
    "礛": {"pinyin": "jiàn", "meaning": "礛石；建石"},
    "礜": {"pinyin": "yù", "meaning": "礜石；玉石"},
    
    # 更多障碍类汉字
    "礝": {"pinyin": "yù", "meaning": "礝石；玉石"},
    "礞": {"pinyin": "méng", "meaning": "礞石；蒙石"},
    "礟": {"pinyin": "pào", "meaning": "礟石；炮石"},
    "礠": {"pinyin": "cí", "meaning": "礠石；磁石"},
    "礡": {"pinyin": "bó", "meaning": "礡石；博石"},
    "礢": {"pinyin": "léi", "meaning": "礢石；雷石"},
    "礣": {"pinyin": "zhì", "meaning": "礣石；质石"},
    "礤": {"pinyin": "cā", "meaning": "礤子；擦子"},
    "礥": {"pinyin": "lì", "meaning": "礥石；立石"},
    "礦": {"pinyin": "kuàng", "meaning": "礦物；矿物"},
    
    # 更多矿物类汉字
    "礧": {"pinyin": "léi", "meaning": "礧石；雷石"},
    "礨": {"pinyin": "wěi", "meaning": "礨石；伟石"},
    "礩": {"pinyin": "zhì", "meaning": "礩石；质石"},
    "礪": {"pinyin": "lì", "meaning": "礪石；砺石"},
    "礫": {"pinyin": "lì", "meaning": "礫石；砾石"},
    "礬": {"pinyin": "fán", "meaning": "礬石；矾石"},
    "礭": {"pinyin": "què", "meaning": "礭石；确石"},
    "礮": {"pinyin": "pào", "meaning": "礮石；炮石"},
    "礯": {"pinyin": "léi", "meaning": "礯石；雷石"},
    "礰": {"pinyin": "lì", "meaning": "礰石；立石"},
    
    # 更多砺石类汉字
    "礱": {"pinyin": "lóng", "meaning": "礱谷；砻谷"},
    "礲": {"pinyin": "lì", "meaning": "礲石；立石"},
    "礳": {"pinyin": "zōng", "meaning": "礳石；宗石"},
    "礴": {"pinyin": "bó", "meaning": "礴石；博石"},
    "礵": {"pinyin": "shuāng", "meaning": "礵石；双石"},
    "礶": {"pinyin": "yù", "meaning": "礶石；玉石"},
    "礷": {"pinyin": "yù", "meaning": "礷石；玉石"},
    "礸": {"pinyin": "yù", "meaning": "礸石；玉石"},
    "礹": {"pinyin": "yù", "meaning": "礹石；玉石"},
    "示": {"pinyin": "shì", "meaning": "示范；显示"},
    
    # 更多显示类汉字
    "礻": {"pinyin": "shì", "meaning": "礻部；示部"},
    "礼": {"pinyin": "lǐ", "meaning": "礼貌；礼物"},
    "礽": {"pinyin": "réng", "meaning": "礽孙；曾孙"},
    "社": {"pinyin": "shè", "meaning": "社祭；社祭"},
    "礿": {"pinyin": "yuè", "meaning": "礿祭；春祭"},
    "祀": {"pinyin": "sì", "meaning": "祀神；祭祀"},
    "祁": {"pinyin": "qí", "meaning": "祁连；祁姓"},
    "祂": {"pinyin": "tā", "meaning": "祂们；神灵"},
    "祃": {"pinyin": "mà", "meaning": "祃祭；军祭"},
    "祄": {"pinyin": "xiè", "meaning": "祄衣；内衣"},
    
    # 更多祭祀类汉字
    "祅": {"pinyin": "yāo", "meaning": "祅教；拜火教"},
    "祆": {"pinyin": "xiān", "meaning": "祆教；拜火教"},
    "祇": {"pinyin": "qí", "meaning": "祇园；只是"},
    "祈": {"pinyin": "qí", "meaning": "祈祷；祈求"},
    "祉": {"pinyin": "zhǐ", "meaning": "祉福；福祉"},
    "祊": {"pinyin": "bēng", "meaning": "祊祭；门祭"},
    "祋": {"pinyin": "duì", "meaning": "祋祭；对祭"},
    "祌": {"pinyin": "zhōng", "meaning": "祌神；中神"},
    "祍": {"pinyin": "rèn", "meaning": "祍祭；任祭"},
    "祎": {"pinyin": "yī", "meaning": "祎服；美服"},
    
    # 更多祈祷类汉字
    "祏": {"pinyin": "shí", "meaning": "祏室；石室"},
    "祐": {"pinyin": "yòu", "meaning": "祐护；保佑"},
    "祑": {"pinyin": "zhù", "meaning": "祑祭；助祭"},
    "祒": {"pinyin": "tiáo", "meaning": "祒祭；条祭"},
    "祓": {"pinyin": "fú", "meaning": "祓除；祓禊"},
    "祔": {"pinyin": "fù", "meaning": "祔庙；附庙"},
    "祕": {"pinyin": "mì", "meaning": "祕密；秘密"},
    "祖": {"pinyin": "zǔ", "meaning": "祖先；祖国"},
    "祗": {"pinyin": "zhī", "meaning": "祗敬；恭敬"},
    "祘": {"pinyin": "suàn", "meaning": "祘数；算数"},
    
    # 更多祖先类汉字
    "祙": {"pinyin": "mèi", "meaning": "祙袜；袜子"},
    "祚": {"pinyin": "zuò", "meaning": "祚位；帝位"},
    "祛": {"pinyin": "qū", "meaning": "祛除；去除"},
    "祜": {"pinyin": "hù", "meaning": "祜福；福祜"},
    "祝": {"pinyin": "zhù", "meaning": "祝福；祝贺"},
    "神": {"pinyin": "shén", "meaning": "神仙；神奇"},
    "祟": {"pinyin": "suì", "meaning": "祟拜；作祟"},
    "祠": {"pinyin": "cí", "meaning": "祠堂；祠庙"},
    "祡": {"pinyin": "chái", "meaning": "祡祭；柴祭"},
    "祢": {"pinyin": "nǐ", "meaning": "祢庙；父庙"},
    
    # 更多神仙类汉字
    "祣": {"pinyin": "lù", "meaning": "祣祭；录祭"},
    "祤": {"pinyin": "yú", "meaning": "祤祭；余祭"},
    "祥": {"pinyin": "xiáng", "meaning": "祥和；吉祥"},
    "祦": {"pinyin": "wú", "meaning": "祦祭；无祭"},
    "票": {"pinyin": "piào", "meaning": "票据；车票"},
    "票": {"pinyin": "xiū", "meaning": "票祭；休祭"},
    "祩": {"pinyin": "zhù", "meaning": "祩祭；助祭"},
    "祪": {"pinyin": "guì", "meaning": "祪祭；贵祭"},
    "祫": {"pinyin": "xiá", "meaning": "祫祭；合祭"},
    "祬": {"pinyin": "zhī", "meaning": "祬祭；知祭"},
}

def batch_update_characters_40():
    """第四十批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_40_CHARACTERS.items():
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
    print("开始第四十批批量更新一级汉字数据...")
    success = batch_update_characters_40()
    if success:
        print("第四十批批量更新完成！")
    else:
        print("第四十批批量更新失败！")
