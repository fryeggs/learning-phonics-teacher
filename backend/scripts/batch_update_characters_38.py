#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十八批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十八批常用汉字数据
BATCH_38_CHARACTERS = {
    # 继续补充更多汉字
    "弯": {"pinyin": "wān", "meaning": "弯曲；转弯"},
    "疆": {"pinyin": "jiāng", "meaning": "疆域；边疆"},
    "弹": {"pinyin": "dàn", "meaning": "子弹；弹药"},
    "强": {"pinyin": "qiáng", "meaning": "强大；坚强"},
    "疏": {"pinyin": "shū", "meaning": "疏远；疏通"},
    "张": {"pinyin": "zhāng", "meaning": "张开；姓氏"},
    "弛": {"pinyin": "chí", "meaning": "松弛；弛缓"},
    "弥": {"pinyin": "mí", "meaning": "弥补；弥漫"},
    "弱": {"pinyin": "ruò", "meaning": "弱小；虚弱"},
    "发": {"pinyin": "fā", "meaning": "发现；头发"},
    
    # 更多发展类汉字
    "登": {"pinyin": "dēng", "meaning": "登山；登记"},
    "白": {"pinyin": "bái", "meaning": "白色；明白"},
    "百": {"pinyin": "bǎi", "meaning": "百分；一百"},
    "的": {"pinyin": "de", "meaning": "的确；语气"},
    "皆": {"pinyin": "jiē", "meaning": "皆是；都是"},
    "皇": {"pinyin": "huáng", "meaning": "皇帝；皇室"},
    "皮": {"pinyin": "pí", "meaning": "皮肤；皮革"},
    "盈": {"pinyin": "yíng", "meaning": "盈利；充盈"},
    "盒": {"pinyin": "hé", "meaning": "盒子；饭盒"},
    "目": {"pinyin": "mù", "meaning": "目标；眼目"},
    
    # 更多视觉类汉字
    "盲": {"pinyin": "máng", "meaning": "盲人；盲目"},
    "直": {"pinyin": "zhí", "meaning": "直线；正直"},
    "相": {"pinyin": "xiāng", "meaning": "相互；相同"},
    "盾": {"pinyin": "dùn", "meaning": "盾牌；矛盾"},
    "省": {"pinyin": "shěng", "meaning": "省份；节省"},
    "眉": {"pinyin": "méi", "meaning": "眉毛；眉头"},
    "看": {"pinyin": "kàn", "meaning": "看见；观看"},
    "县": {"pinyin": "xiàn", "meaning": "县城；县政"},
    "盼": {"pinyin": "pàn", "meaning": "盼望；期盼"},
    "盾": {"pinyin": "dùn", "meaning": "盾牌；防护"},
    
    # 更多期盼类汉字
    "眨": {"pinyin": "zhǎ", "meaning": "眨眼；闪烁"},
    "眯": {"pinyin": "mī", "meaning": "眯眼；眯缝"},
    "眼": {"pinyin": "yǎn", "meaning": "眼睛；眼光"},
    "眶": {"pinyin": "kuàng", "meaning": "眼眶；眶骨"},
    "眷": {"pinyin": "juàn", "meaning": "眷属；眷恋"},
    "眸": {"pinyin": "móu", "meaning": "眸子；眼眸"},
    "眺": {"pinyin": "tiào", "meaning": "眺望；远眺"},
    "眼": {"pinyin": "yǎn", "meaning": "眼睛；眼神"},
    "着": {"pinyin": "zhe", "meaning": "着急；穿着"},
    "睁": {"pinyin": "zhēng", "meaning": "睁眼；睁开"},
    
    # 更多眼部动作汉字
    "睛": {"pinyin": "jīng", "meaning": "眼睛；瞳睛"},
    "睡": {"pinyin": "shuì", "meaning": "睡觉；睡眠"},
    "督": {"pinyin": "dū", "meaning": "督促；监督"},
    "睦": {"pinyin": "mù", "meaning": "睦邻；和睦"},
    "睹": {"pinyin": "dǔ", "meaning": "目睹；睹物"},
    "睫": {"pinyin": "jié", "meaning": "睫毛；眼睫"},
    "睬": {"pinyin": "cǎi", "meaning": "理睬；睬理"},
    "睡": {"pinyin": "shuì", "meaning": "睡觉；入睡"},
    "睁": {"pinyin": "zhēng", "meaning": "睁眼；睁大"},
    "睛": {"pinyin": "jīng", "meaning": "眼睛；明睛"},
    
    # 更多睡眠类汉字
    "睦": {"pinyin": "mù", "meaning": "和睦；睦邻"},
    "睹": {"pinyin": "dǔ", "meaning": "目睹；见睹"},
    "睫": {"pinyin": "jié", "meaning": "睫毛；眼睫"},
    "睬": {"pinyin": "cǎi", "meaning": "理睬；不睬"},
    "睡": {"pinyin": "shuì", "meaning": "睡眠；睡着"},
    "督": {"pinyin": "dū", "meaning": "督察；督导"},
    "睦": {"pinyin": "mù", "meaning": "睦邻；和睦"},
    "睹": {"pinyin": "dǔ", "meaning": "目睹；亲睹"},
    "睫": {"pinyin": "jié", "meaning": "睫毛；眼睫"},
    "睬": {"pinyin": "cǎi", "meaning": "理睬；睬理"},
    
    # 更多知识类汉字
    "知": {"pinyin": "zhī", "meaning": "知道；知识"},
    "矛": {"pinyin": "máo", "meaning": "矛盾；长矛"},
    "矢": {"pinyin": "shǐ", "meaning": "矢志；箭矢"},
    "石": {"pinyin": "shí", "meaning": "石头；石油"},
    "矶": {"pinyin": "jī", "meaning": "矶石；海矶"},
    "矸": {"pinyin": "gān", "meaning": "矸石；煤矸"},
    "矹": {"pinyin": "wù", "meaning": "矹立；屹立"},
    "矺": {"pinyin": "zé", "meaning": "矺石；择石"},
    "矻": {"pinyin": "kū", "meaning": "矻矻；勤勉"},
    "矼": {"pinyin": "gāng", "meaning": "矼石；刚石"},
    
    # 更多石头类汉字
    "矽": {"pinyin": "xī", "meaning": "矽肺；硅石"},
    "矾": {"pinyin": "fán", "meaning": "明矾；矾石"},
    "矿": {"pinyin": "kuàng", "meaning": "矿物；矿山"},
    "码": {"pinyin": "mǎ", "meaning": "码头；号码"},
    "砂": {"pinyin": "shā", "meaning": "砂石；砂土"},
    "砌": {"pinyin": "qì", "meaning": "砌墙；砌石"},
    "砍": {"pinyin": "kǎn", "meaning": "砍伐；砍柴"},
    "砒": {"pinyin": "pī", "meaning": "砒霜；砒石"},
    "研": {"pinyin": "yán", "meaning": "研究；研磨"},
    "砖": {"pinyin": "zhuān", "meaning": "砖头；砖块"},
    
    # 更多建筑类汉字
    "砗": {"pinyin": "chē", "meaning": "砗磲；贝类"},
    "砘": {"pinyin": "dùn", "meaning": "砘子；石碾"},
    "砙": {"pinyin": "wā", "meaning": "砙石；挖石"},
    "砚": {"pinyin": "yàn", "meaning": "砚台；墨砚"},
    "砜": {"pinyin": "fēng", "meaning": "砜化；化学"},
    "砝": {"pinyin": "fǎ", "meaning": "砝码；法码"},
    "砞": {"pinyin": "mò", "meaning": "砞石；磨石"},
    "砟": {"pinyin": "zhǎ", "meaning": "砟石；碎石"},
    "砠": {"pinyin": "jū", "meaning": "砠石；居石"},
    "砡": {"pinyin": "yù", "meaning": "砡石；玉石"},
    
    # 更多玉石类汉字
    "砢": {"pinyin": "luǒ", "meaning": "砢石；裸石"},
    "砣": {"pinyin": "tuó", "meaning": "砣子；秤砣"},
    "砤": {"pinyin": "jīn", "meaning": "砤石；金石"},
    "砥": {"pinyin": "dǐ", "meaning": "砥砺；磨砺"},
    "砦": {"pinyin": "zhài", "meaning": "砦子；山寨"},
    "砧": {"pinyin": "zhēn", "meaning": "砧板；砧子"},
    "砨": {"pinyin": "duī", "meaning": "砨石；堆石"},
    "砩": {"pinyin": "fú", "meaning": "砩石；浮石"},
    "砪": {"pinyin": "mù", "meaning": "砪石；木石"},
    "砫": {"pinyin": "zhū", "meaning": "砫石；珠石"},
    
    # 更多珠宝类汉字
    "砬": {"pinyin": "lá", "meaning": "砬子；石砬"},
    "砭": {"pinyin": "biān", "meaning": "砭石；针砭"},
    "砮": {"pinyin": "nú", "meaning": "砮石；弩石"},
    "砯": {"pinyin": "pīng", "meaning": "砯石；乒石"},
    "砰": {"pinyin": "pēng", "meaning": "砰然；砰响"},
    "砱": {"pinyin": "luò", "meaning": "砱石；落石"},
    "砲": {"pinyin": "pào", "meaning": "砲弹；大砲"},
    "砳": {"pinyin": "lè", "meaning": "砳石；乐石"},
    "破": {"pinyin": "pò", "meaning": "破坏；破碎"},
    "砵": {"pinyin": "bō", "meaning": "砵子；钵子"},
    
    # 更多破坏类汉字
    "砶": {"pinyin": "shí", "meaning": "砶石；实石"},
    "砷": {"pinyin": "shēn", "meaning": "砷化；砷毒"},
    "砸": {"pinyin": "zá", "meaning": "砸碎；砸坏"},
    "砹": {"pinyin": "ài", "meaning": "砹元素；化学"},
    "砺": {"pinyin": "lì", "meaning": "砺石；磨砺"},
    "砻": {"pinyin": "lóng", "meaning": "砻谷；砻米"},
    "砼": {"pinyin": "tóng", "meaning": "砼结构；混凝土"},
    "砽": {"pinyin": "yòng", "meaning": "砽石；用石"},
    "砾": {"pinyin": "lì", "meaning": "砾石；碎砾"},
    "砿": {"pinyin": "kuàng", "meaning": "砿物；矿物"},
    
    # 更多矿物类汉字
    "础": {"pinyin": "chǔ", "meaning": "基础；础石"},
    "硁": {"pinyin": "kēng", "meaning": "硁硁；固执"},
    "硂": {"pinyin": "hùn", "meaning": "硂土；混土"},
    "硃": {"pinyin": "zhū", "meaning": "硃砂；朱砂"},
    "硄": {"pinyin": "guāng", "meaning": "硄石；光石"},
    "硅": {"pinyin": "guī", "meaning": "硅谷；硅石"},
    "硆": {"pinyin": "qiāo", "meaning": "硆石；敲石"},
    "硇": {"pinyin": "náo", "meaning": "硇砂；硇石"},
    "硈": {"pinyin": "qiāo", "meaning": "硈石；敲石"},
    "硉": {"pinyin": "lù", "meaning": "硉石；录石"},
    
    # 更多硅石类汉字
    "硊": {"pinyin": "wéi", "meaning": "硊石；围石"},
    "硋": {"pinyin": "ài", "meaning": "硋石；碍石"},
    "硌": {"pinyin": "gè", "meaning": "硌脚；硌手"},
    "硍": {"pinyin": "kēn", "meaning": "硍石；垦石"},
    "硎": {"pinyin": "xíng", "meaning": "硎石；刑石"},
    "硏": {"pinyin": "yán", "meaning": "硏究；研究"},
    "硐": {"pinyin": "dòng", "meaning": "硐洞；矿硐"},
    "硑": {"pinyin": "péng", "meaning": "硑石；朋石"},
    "硒": {"pinyin": "xī", "meaning": "硒元素；硒化"},
    "硓": {"pinyin": "lún", "meaning": "硓石；轮石"},
}

def batch_update_characters_38():
    """第三十八批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_38_CHARACTERS.items():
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
    print("开始第三十八批批量更新一级汉字数据...")
    success = batch_update_characters_38()
    if success:
        print("第三十八批批量更新完成！")
    else:
        print("第三十八批批量更新失败！")
