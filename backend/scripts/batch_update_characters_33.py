#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第三十三批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第三十三批常用汉字数据
BATCH_33_CHARACTERS = {
    # 继续缺失列表的汉字
    "拢": {"pinyin": "lǒng", "meaning": "拢聚；靠拢"},
    "拣": {"pinyin": "jiǎn", "meaning": "拣选；挑拣"},
    "拥": {"pinyin": "yōng", "meaning": "拥抱；拥有"},
    "拦": {"pinyin": "lán", "meaning": "拦截；阻拦"},
    "拧": {"pinyin": "níng", "meaning": "拧紧；扭拧"},
    "拨": {"pinyin": "bō", "meaning": "拨动；拨号"},
    "择": {"pinyin": "zé", "meaning": "选择；择优"},
    "括": {"pinyin": "kuò", "meaning": "包括；括号"},
    "拭": {"pinyin": "shì", "meaning": "拭擦；擦拭"},
    "拯": {"pinyin": "zhěng", "meaning": "拯救；救助"},
    
    # 更多手部动作
    "拰": {"pinyin": "nín", "meaning": "拰取；捏取"},
    "拱": {"pinyin": "gǒng", "meaning": "拱手；拱桥"},
    "拳": {"pinyin": "quán", "meaning": "拳头；太极拳"},
    "拴": {"pinyin": "shuān", "meaning": "拴住；系住"},
    "拶": {"pinyin": "zǎn", "meaning": "拶指；夹指"},
    "拷": {"pinyin": "kǎo", "meaning": "拷问；审问"},
    "拸": {"pinyin": "chě", "meaning": "拸扯；拉扯"},
    "拹": {"pinyin": "xié", "meaning": "拹助；协助"},
    "拺": {"pinyin": "chè", "meaning": "拺动；撤动"},
    "拻": {"pinyin": "hún", "meaning": "拻乱；混乱"},
    
    # 提取类汉字
    "挂": {"pinyin": "guà", "meaning": "挂起；悬挂"},
    "挈": {"pinyin": "qiè", "meaning": "挈带；携带"},
    "按": {"pinyin": "tū", "meaning": "按出；突出"},
    "挊": {"pinyin": "nòng", "meaning": "挊弄；摆弄"},
    "挋": {"pinyin": "zhèn", "meaning": "挋动；振动"},
    "挌": {"pinyin": "gé", "meaning": "挌斗；格斗"},
    "挍": {"pinyin": "jiào", "meaning": "挍正；校正"},
    "挎": {"pinyin": "kuà", "meaning": "挎包；背包"},
    "挏": {"pinyin": "dòng", "meaning": "挏动；撞动"},
    "挐": {"pinyin": "rú", "meaning": "挐扯；拉扯"},
    
    # 挑选类汉字
    "挑": {"pinyin": "tiāo", "meaning": "挑选；挑担"},
    "挒": {"pinyin": "liè", "meaning": "挒取；撷取"},
    "挓": {"pinyin": "zhā", "meaning": "挓开；张开"},
    "挔": {"pinyin": "lù", "meaning": "挔露；显露"},
    "挕": {"pinyin": "dié", "meaning": "挕叠；重叠"},
    "挖": {"pinyin": "wā", "meaning": "挖掘；挖土"},
    "挗": {"pinyin": "jué", "meaning": "挗取；掘取"},
    "挘": {"pinyin": "mǐn", "meaning": "挘灭；泯灭"},
    "挙": {"pinyin": "jǔ", "meaning": "挙起；举起"},
    "挚": {"pinyin": "zhì", "meaning": "挚友；真挚"},
    
    # 挚友类汉字
    "挛": {"pinyin": "luán", "meaning": "挛缩；痉挛"},
    "挜": {"pinyin": "yà", "meaning": "挜压；压制"},
    "挝": {"pinyin": "wō", "meaning": "挝打；敲打"},
    "挞": {"pinyin": "tà", "meaning": "挞伐；鞭打"},
    "挟": {"pinyin": "xié", "meaning": "挟持；夹带"},
    "挠": {"pinyin": "náo", "meaning": "挠痒；抓挠"},
    "挡": {"pinyin": "dǎng", "meaning": "挡住；阻挡"},
    "挢": {"pinyin": "jiǎo", "meaning": "挢正；矫正"},
    "挣": {"pinyin": "zhèng", "meaning": "挣扎；挣钱"},
    "挤": {"pinyin": "jǐ", "meaning": "挤压；拥挤"},
    
    # 挤压类汉字
    "挥": {"pinyin": "huī", "meaning": "挥手；挥舞"},
    "挦": {"pinyin": "xián", "meaning": "挦扯；撕扯"},
    "挧": {"pinyin": "yú", "meaning": "挧取；愉取"},
    "挨": {"pinyin": "āi", "meaning": "挨近；挨打"},
    "挩": {"pinyin": "tuō", "meaning": "挩脱；脱落"},
    "挪": {"pinyin": "nuó", "meaning": "挪动；移动"},
    "挫": {"pinyin": "cuò", "meaning": "挫折；挫败"},
    "挬": {"pinyin": "bó", "meaning": "挬取；搏取"},
    "挭": {"pinyin": "gěng", "meaning": "挭直；梗直"},
    "振": {"pinyin": "zhèn", "meaning": "振动；振奋"},
    
    # 振奋类汉字
    "振": {"pinyin": "gěng", "meaning": "振直；耿直"},
    "挰": {"pinyin": "chéng", "meaning": "挰取；撑取"},
    "挱": {"pinyin": "suō", "meaning": "挱缩；缩小"},
    "挲": {"pinyin": "suō", "meaning": "挲摩；摩挲"},
    "挳": {"pinyin": "kēng", "meaning": "挳坑；坑洞"},
    "挴": {"pinyin": "méi", "meaning": "挴取；没取"},
    "挵": {"pinyin": "nòng", "meaning": "挵弄；摆弄"},
    "挶": {"pinyin": "jū", "meaning": "挶取；拘取"},
    "挷": {"pinyin": "bāng", "meaning": "挷绑；捆绑"},
    "挸": {"pinyin": "jiān", "meaning": "挸取；坚取"},
    
    # 捆绑类汉字
    "挹": {"pinyin": "yì", "meaning": "挹取；舀取"},
    "挺": {"pinyin": "tǐng", "meaning": "挺立；挺直"},
    "挻": {"pinyin": "shān", "meaning": "挻延；延伸"},
    "挼": {"pinyin": "ruó", "meaning": "挼搓；搓揉"},
    "挽": {"pinyin": "wǎn", "meaning": "挽回；挽救"},
    "挾": {"pinyin": "xié", "meaning": "挾持；夹持"},
    "挿": {"pinyin": "chā", "meaning": "挿入；插入"},
    "捀": {"pinyin": "fēng", "meaning": "捀取；逢取"},
    "捁": {"pinyin": "bèn", "meaning": "捁笨；笨拙"},
    "捂": {"pinyin": "wǔ", "meaning": "捂住；遮住"},
    
    # 遮住类汉字
    "捃": {"pinyin": "jùn", "meaning": "捃拾；拾取"},
    "捄": {"pinyin": "jiù", "meaning": "捄救；救助"},
    "捅": {"pinyin": "tǒng", "meaning": "捅破；戳破"},
    "捆": {"pinyin": "kǔn", "meaning": "捆绑；捆扎"},
    "捇": {"pinyin": "huò", "meaning": "捇取；获取"},
    "捈": {"pinyin": "tú", "meaning": "捈取；涂取"},
    "捉": {"pinyin": "zhuō", "meaning": "捉住；捕捉"},
    "捊": {"pinyin": "póu", "meaning": "捊取；剖取"},
    "捋": {"pinyin": "lǔ", "meaning": "捋顺；理顺"},
    "捌": {"pinyin": "bā", "meaning": "捌开；分开"},
    
    # 分开类汉字
    "捍": {"pinyin": "hàn", "meaning": "捍卫；保卫"},
    "捎": {"pinyin": "shāo", "meaning": "捎带；顺便"},
    "捏": {"pinyin": "niē", "meaning": "捏住；捏造"},
    "捐": {"pinyin": "juān", "meaning": "捐献；捐赠"},
    "捑": {"pinyin": "zé", "meaning": "捑取；择取"},
    "捒": {"pinyin": "sù", "meaning": "捒取；速取"},
    "捓": {"pinyin": "yé", "meaning": "捓取；掖取"},
    "捔": {"pinyin": "jué", "meaning": "捔角；角力"},
    "捕": {"pinyin": "bǔ", "meaning": "捕捉；捕鱼"},
    "捖": {"pinyin": "wán", "meaning": "捖取；完取"},
    
    # 捕鱼类汉字
    "捗": {"pinyin": "bù", "meaning": "捗进；步进"},
    "捘": {"pinyin": "zùn", "meaning": "捘取；遵取"},
    "捙": {"pinyin": "yè", "meaning": "捙取；业取"},
    "捚": {"pinyin": "dài", "meaning": "捚取；带取"},
    "捛": {"pinyin": "lù", "meaning": "捛取；录取"},
    "捜": {"pinyin": "sōu", "meaning": "捜索；搜寻"},
    "捝": {"pinyin": "tuō", "meaning": "捝脱；脱离"},
    "捞": {"pinyin": "lāo", "meaning": "捞取；打捞"},
    "损": {"pinyin": "sǔn", "meaning": "损失；损害"},
    "捠": {"pinyin": "bāng", "meaning": "捠助；帮助"},
    
    # 帮助类汉字
    "捡": {"pinyin": "jiǎn", "meaning": "捡起；拾捡"},
    "换": {"pinyin": "huàn", "meaning": "换取；交换"},
    "捣": {"pinyin": "dǎo", "meaning": "捣乱；捣碎"},
    "捤": {"pinyin": "hé", "meaning": "捤取；合取"},
    "捥": {"pinyin": "wàn", "meaning": "捥腕；手腕"},
    "捦": {"pinyin": "qín", "meaning": "捦取；擒取"},
    "捧": {"pinyin": "pěng", "meaning": "捧起；捧场"},
    "捨": {"pinyin": "shě", "meaning": "捨弃；舍弃"},
    "捩": {"pinyin": "liè", "meaning": "捩转；扭转"},
    "捪": {"pinyin": "méng", "meaning": "捪取；蒙取"},
    
    # 蒙取类汉字
    "捫": {"pinyin": "mén", "meaning": "捫心；摸心"},
    "捬": {"pinyin": "fǔ", "meaning": "捬取；抚取"},
    "捭": {"pinyin": "bǎi", "meaning": "捭阖；开合"},
    "据": {"pinyin": "jù", "meaning": "据说；根据"},
    "捯": {"pinyin": "dáo", "meaning": "捯气；倒气"},
    "捰": {"pinyin": "wò", "meaning": "捰取；握取"},
    "捱": {"pinyin": "ái", "meaning": "捱过；熬过"},
    "捲": {"pinyin": "juǎn", "meaning": "捲起；卷起"},
    "捳": {"pinyin": "yuè", "meaning": "捳取；越取"},
    "捴": {"pinyin": "zǒng", "meaning": "捴括；总括"},
}

def batch_update_characters_33():
    """第三十三批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_33_CHARACTERS.items():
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
    print("开始第三十三批批量更新一级汉字数据...")
    success = batch_update_characters_33()
    if success:
        print("第三十三批批量更新完成！")
    else:
        print("第三十三批批量更新失败！")
