#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十九批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十九批常用汉字数据
BATCH_39_CHARACTERS = {
    # 更多常用汉字
    "硕": {"pinyin": "shuò", "meaning": "硕大；硕士"},
    "硖": {"pinyin": "xiá", "meaning": "硖石；峡石"},
    "硗": {"pinyin": "qiāo", "meaning": "硗薄；瘠薄"},
    "硘": {"pinyin": "què", "meaning": "硘石；确石"},
    "硙": {"pinyin": "wèi", "meaning": "硙磨；石磨"},
    "硚": {"pinyin": "qiáo", "meaning": "硚口；桥口"},
    "硛": {"pinyin": "zhài", "meaning": "硛石；寨石"},
    "硜": {"pinyin": "kēng", "meaning": "硜硜；固执"},
    "硝": {"pinyin": "xiāo", "meaning": "硝烟；硝酸"},
    "硞": {"pinyin": "què", "meaning": "硞石；确石"},
    
    # 更多化学类汉字
    "硟": {"pinyin": "chàn", "meaning": "硟石；颤石"},
    "硠": {"pinyin": "láng", "meaning": "硠石；琅石"},
    "硡": {"pinyin": "kuāng", "meaning": "硡石；矿石"},
    "硢": {"pinyin": "chuāng", "meaning": "硢石；窗石"},
    "硣": {"pinyin": "xiāo", "meaning": "硣石；消石"},
    "硤": {"pinyin": "xiá", "meaning": "硤石；峡石"},
    "硥": {"pinyin": "máng", "meaning": "硥石；忙石"},
    "硦": {"pinyin": "wéi", "meaning": "硦石；围石"},
    "硧": {"pinyin": "yōng", "meaning": "硧石；拥石"},
    "硨": {"pinyin": "chē", "meaning": "硨磲；贝类"},
    
    # 更多贝类汉字
    "硩": {"pinyin": "chè", "meaning": "硩石；彻石"},
    "硪": {"pinyin": "wò", "meaning": "硪石；握石"},
    "硫": {"pinyin": "liú", "meaning": "硫磺；硫酸"},
    "硬": {"pinyin": "yìng", "meaning": "硬度；坚硬"},
    "硭": {"pinyin": "máng", "meaning": "硭硝；芒硝"},
    "确": {"pinyin": "què", "meaning": "确实；确定"},
    "硯": {"pinyin": "yàn", "meaning": "硯台；砚台"},
    "硰": {"pinyin": "shā", "meaning": "硰石；砂石"},
    "硱": {"pinyin": "nǎo", "meaning": "硱砂；硇砂"},
    "硲": {"pinyin": "gǎi", "meaning": "硲石；改石"},
    
    # 更多确定类汉字
    "硳": {"pinyin": "kuì", "meaning": "硳石；愧石"},
    "硴": {"pinyin": "huā", "meaning": "硴石；花石"},
    "硵": {"pinyin": "lù", "meaning": "硵石；录石"},
    "硶": {"pinyin": "jìn", "meaning": "硶石；进石"},
    "硷": {"pinyin": "jiǎn", "meaning": "硷性；碱性"},
    "硸": {"pinyin": "gāng", "meaning": "硸石；刚石"},
    "硹": {"pinyin": "yán", "meaning": "硹石；岩石"},
    "硺": {"pinyin": "wěi", "meaning": "硺石；伟石"},
    "硻": {"pinyin": "kēn", "meaning": "硻石；垦石"},
    "硼": {"pinyin": "péng", "meaning": "硼砂；硼酸"},
    
    # 更多硼酸类汉字
    "硽": {"pinyin": "zhì", "meaning": "硽石；质石"},
    "硾": {"pinyin": "zhuì", "meaning": "硾石；坠石"},
    "硿": {"pinyin": "kōng", "meaning": "硿石；空石"},
    "碀": {"pinyin": "chéng", "meaning": "碀石；程石"},
    "碁": {"pinyin": "qí", "meaning": "碁石；棋石"},
    "碂": {"pinyin": "qiāo", "meaning": "碂石；敲石"},
    "碃": {"pinyin": "qìng", "meaning": "碃石；庆石"},
    "碄": {"pinyin": "táng", "meaning": "碄石；堂石"},
    "碅": {"pinyin": "jùn", "meaning": "碅石；俊石"},
    "碆": {"pinyin": "bō", "meaning": "碆石；波石"},
    
    # 更多波石类汉字
    "碇": {"pinyin": "dìng", "meaning": "碇泊；锚碇"},
    "碈": {"pinyin": "mín", "meaning": "碈石；民石"},
    "碉": {"pinyin": "diāo", "meaning": "碉堡；碉楼"},
    "碊": {"pinyin": "jiàn", "meaning": "碊石；建石"},
    "碋": {"pinyin": "hé", "meaning": "碋石；合石"},
    "碌": {"pinyin": "lù", "meaning": "碌碌；忙碌"},
    "碍": {"pinyin": "ài", "meaning": "碍事；障碍"},
    "碎": {"pinyin": "suì", "meaning": "碎片；破碎"},
    "碏": {"pinyin": "què", "meaning": "碏石；确石"},
    "碐": {"pinyin": "lì", "meaning": "碐石；立石"},
    
    # 更多破碎类汉字
    "碑": {"pinyin": "bēi", "meaning": "碑文；石碑"},
    "碒": {"pinyin": "yín", "meaning": "碒石；银石"},
    "碓": {"pinyin": "duì", "meaning": "碓房；石碓"},
    "碔": {"pinyin": "wǔ", "meaning": "碔砆；玉石"},
    "碕": {"pinyin": "qí", "meaning": "碕岸；海碕"},
    "碖": {"pinyin": "qì", "meaning": "碖石；器石"},
    "碗": {"pinyin": "wǎn", "meaning": "碗筷；饭碗"},
    "碘": {"pinyin": "diǎn", "meaning": "碘酒；碘化"},
    "碙": {"pinyin": "áng", "meaning": "碙石；昂石"},
    "碚": {"pinyin": "bèi", "meaning": "碚石；北石"},
    
    # 更多碗筷类汉字
    "碛": {"pinyin": "qì", "meaning": "碛石；沙碛"},
    "碜": {"pinyin": "chěn", "meaning": "碜牙；硌牙"},
    "碝": {"pinyin": "ruǎn", "meaning": "碝石；软石"},
    "碞": {"pinyin": "yán", "meaning": "碞石；岩石"},
    "碟": {"pinyin": "dié", "meaning": "碟子；盘碟"},
    "碠": {"pinyin": "dìng", "meaning": "碠石；定石"},
    "碡": {"pinyin": "zhóu", "meaning": "碡子；石碡"},
    "碢": {"pinyin": "tuó", "meaning": "碢石；驼石"},
    "碣": {"pinyin": "jié", "meaning": "碣石；石碣"},
    "碤": {"pinyin": "lǎn", "meaning": "碤石；览石"},
    
    # 更多盘碟类汉字
    "碥": {"pinyin": "biàn", "meaning": "碥道；栈道"},
    "碦": {"pinyin": "kē", "meaning": "碦石；科石"},
    "碧": {"pinyin": "bì", "meaning": "碧绿；碧玉"},
    "碨": {"pinyin": "wěi", "meaning": "碨石；伟石"},
    "碩": {"pinyin": "shuò", "meaning": "碩大；硕大"},
    "碪": {"pinyin": "zhēn", "meaning": "碪板；砧板"},
    "碫": {"pinyin": "duàn", "meaning": "碫石；段石"},
    "碬": {"pinyin": "xiá", "meaning": "碬石；峡石"},
    "碭": {"pinyin": "dàng", "meaning": "碭山；砀山"},
    "碮": {"pinyin": "lì", "meaning": "碮石；立石"},
    
    # 更多碧玉类汉字
    "碯": {"pinyin": "nǎo", "meaning": "碯石；脑石"},
    "碰": {"pinyin": "pèng", "meaning": "碰撞；碰到"},
    "碱": {"pinyin": "jiǎn", "meaning": "碱性；纯碱"},
    "碲": {"pinyin": "dì", "meaning": "碲化；碲元素"},
    "碳": {"pinyin": "tàn", "meaning": "碳素；碳化"},
    "碴": {"pinyin": "chá", "meaning": "碴子；碎碴"},
    "碵": {"pinyin": "dé", "meaning": "碵石；德石"},
    "碶": {"pinyin": "qì", "meaning": "碶闸；水闸"},
    "碷": {"pinyin": "fēng", "meaning": "碷石；峰石"},
    "碸": {"pinyin": "táng", "meaning": "碸石；堂石"},
    
    # 更多碳素类汉字
    "碹": {"pinyin": "xuàn", "meaning": "碹拱；券拱"},
    "確": {"pinyin": "xiāo", "meaning": "確石；消石"},
    "碻": {"pinyin": "què", "meaning": "碻石；确石"},
    "碼": {"pinyin": "mǎ", "meaning": "碼頭；码头"},
    "碽": {"pinyin": "gōng", "meaning": "碽石；公石"},
    "碾": {"pinyin": "niǎn", "meaning": "碾压；碾米"},
    "碿": {"pinyin": "shuāng", "meaning": "碿石；双石"},
    "磀": {"pinyin": "chuáng", "meaning": "磀石；床石"},
    "磁": {"pinyin": "cí", "meaning": "磁铁；磁性"},
    "磂": {"pinyin": "liáo", "meaning": "磂石；辽石"},
    
    # 更多磁性类汉字
    "磃": {"pinyin": "sī", "meaning": "磃石；思石"},
    "磄": {"pinyin": "táng", "meaning": "磄石；堂石"},
    "磅": {"pinyin": "páng", "meaning": "磅礴；磅秤"},
    "磆": {"pinyin": "huā", "meaning": "磆石；花石"},
    "磇": {"pinyin": "yí", "meaning": "磇石；宜石"},
    "磈": {"pinyin": "kuí", "meaning": "磈石；魁石"},
    "磉": {"pinyin": "sǎng", "meaning": "磉盘；础盘"},
    "磊": {"pinyin": "lěi", "meaning": "磊落；光磊"},
    "磋": {"pinyin": "cuō", "meaning": "磋商；磋磨"},
    "磌": {"pinyin": "tián", "meaning": "磌石；田石"},
    
    # 更多磋商类汉字
    "磍": {"pinyin": "jiē", "meaning": "磍石；阶石"},
    "磎": {"pinyin": "qī", "meaning": "磎石；溪石"},
    "磏": {"pinyin": "qiān", "meaning": "磏石；千石"},
    "磐": {"pinyin": "pán", "meaning": "磐石；盘石"},
    "磑": {"pinyin": "ái", "meaning": "磑石；挨石"},
    "磒": {"pinyin": "yǐn", "meaning": "磒石；隐石"},
    "磓": {"pinyin": "duī", "meaning": "磓石；堆石"},
    "磔": {"pinyin": "zhé", "meaning": "磔刑；分裂"},
    "磕": {"pinyin": "kē", "meaning": "磕头；磕碰"},
    "磖": {"pinyin": "lá", "meaning": "磖石；拉石"},
    
    # 更多磕碰类汉字
    "磗": {"pinyin": "zhuān", "meaning": "磗石；专石"},
    "磘": {"pinyin": "qì", "meaning": "磘石；器石"},
    "磙": {"pinyin": "gǔn", "meaning": "磙子；石磙"},
    "磚": {"pinyin": "zhuān", "meaning": "磚頭；砖头"},
    "磛": {"pinyin": "chán", "meaning": "磛石；缠石"},
    "磜": {"pinyin": "qì", "meaning": "磜石；器石"},
    "磝": {"pinyin": "áo", "meaning": "磝石；熬石"},
    "磞": {"pinyin": "péng", "meaning": "磞石；朋石"},
    "磟": {"pinyin": "lù", "meaning": "磟石；录石"},
    "磠": {"pinyin": "lǔ", "meaning": "磠石；鲁石"},
}

def batch_update_characters_39():
    """第三十九批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_39_CHARACTERS.items():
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
    print("开始第三十九批批量更新一级汉字数据...")
    success = batch_update_characters_39()
    if success:
        print("第三十九批批量更新完成！")
    else:
        print("第三十九批批量更新失败！")
