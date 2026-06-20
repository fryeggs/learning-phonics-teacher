#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第八批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第八批二级汉字数据（常用汉字）
BATCH_L2_08_CHARACTERS = {
    # 常用二级汉字
    "苁": {"pinyin": "cōng", "meaning": "苁蓉；药草"},
    "苂": {"pinyin": "shà", "meaning": "苂草；植物"},
    "苃": {"pinyin": "yòu", "meaning": "苃草；植物"},
    "苄": {"pinyin": "biàn", "meaning": "苄基；化学"},
    "苅": {"pinyin": "yì", "meaning": "苅草；割草"},
    "苆": {"pinyin": "bì", "meaning": "苆草；植物"},
    "苇": {"pinyin": "wěi", "meaning": "苇草；芦苇"},
    "苈": {"pinyin": "lì", "meaning": "苈草；植物"},
    "苉": {"pinyin": "pǐ", "meaning": "苉草；植物"},
    "苊": {"pinyin": "è", "meaning": "苊草；植物"},
    "苋": {"pinyin": "xiàn", "meaning": "苋菜；蔬菜"},
    "苌": {"pinyin": "cháng", "meaning": "苌草；植物"},
    "苍": {"pinyin": "cāng", "meaning": "苍天；苍老"},
    "苎": {"pinyin": "zhù", "meaning": "苎麻；纤维"},
    "苏": {"pinyin": "sū", "meaning": "苏醒；江苏"},
    "苐": {"pinyin": "dì", "meaning": "苐草；植物"},
    "苑": {"pinyin": "yuàn", "meaning": "苑囿；花园"},
    "苒": {"pinyin": "rǎn", "meaning": "苒苒；茂盛"},
    "苓": {"pinyin": "líng", "meaning": "苓草；茯苓"},
    "苔": {"pinyin": "tái", "meaning": "苔藓；青苔"},
    "苕": {"pinyin": "tiáo", "meaning": "苕帚；植物"},
    "苖": {"pinyin": "miáo", "meaning": "苖草；幼苗"},
    "苗": {"pinyin": "miáo", "meaning": "苗木；幼苗"},
    "苘": {"pinyin": "qǐng", "meaning": "苘麻；植物"},
    "苙": {"pinyin": "lì", "meaning": "苙草；植物"},
    "苚": {"pinyin": "yòng", "meaning": "苚草；植物"},
    "苛": {"pinyin": "kē", "meaning": "苛刻；严厉"},
    "苜": {"pinyin": "mù", "meaning": "苜蓿；牧草"},
    "苝": {"pinyin": "bèi", "meaning": "苝草；植物"},
    "苞": {"pinyin": "bāo", "meaning": "苞谷；花苞"},
    "苟": {"pinyin": "gǒu", "meaning": "苟且；姑且"},
    "苠": {"pinyin": "mín", "meaning": "苠草；植物"},
    "苡": {"pinyin": "yǐ", "meaning": "苡仁；薏米"},
    "苢": {"pinyin": "yǐ", "meaning": "苢草；植物"},
    "苣": {"pinyin": "jù", "meaning": "苣菜；莴苣"},
    "苤": {"pinyin": "piě", "meaning": "苤蓝；蔬菜"},
    "若": {"pinyin": "ruò", "meaning": "若是；如果"},
    "苦": {"pinyin": "kǔ", "meaning": "苦味；痛苦"},
    "苧": {"pinyin": "zhù", "meaning": "苧麻；纤维"},
    "苨": {"pinyin": "nǐ", "meaning": "苨草；植物"},
    "苩": {"pinyin": "bái", "meaning": "苩草；植物"},
    "苪": {"pinyin": "bǐng", "meaning": "苪草；植物"},
    "苫": {"pinyin": "shàn", "meaning": "苫布；覆盖"},
    "苬": {"pinyin": "tiān", "meaning": "苬草；植物"},
    "苭": {"pinyin": "ǎo", "meaning": "苭草；植物"},
    "苮": {"pinyin": "yán", "meaning": "苮草；植物"},
    "英": {"pinyin": "yīng", "meaning": "英雄；英国"},
    "苰": {"pinyin": "nǔ", "meaning": "苰草；植物"},
    "英": {"pinyin": "bó", "meaning": "英草；植物"},
    "苲": {"pinyin": "zhǐ", "meaning": "苲草；植物"},
    "苳": {"pinyin": "dōng", "meaning": "苳草；植物"},
    "苴": {"pinyin": "jū", "meaning": "苴草；植物"},
    "苵": {"pinyin": "yǎn", "meaning": "苵草；植物"},
    "苶": {"pinyin": "nié", "meaning": "苶草；植物"},
    "苷": {"pinyin": "gān", "meaning": "苷类；化学"},
    "苸": {"pinyin": "hū", "meaning": "苸草；植物"},
    "苹": {"pinyin": "píng", "meaning": "苹果；水果"},
    "苺": {"pinyin": "méi", "meaning": "苺草；植物"},
    "苻": {"pinyin": "fú", "meaning": "苻草；植物"},
    "苼": {"pinyin": "shēng", "meaning": "苼草；植物"},
    "苽": {"pinyin": "gū", "meaning": "苽瓜；瓜类"},
    "苾": {"pinyin": "bì", "meaning": "苾草；香草"},
    "苿": {"pinyin": "mí", "meaning": "苿草；植物"},
    "茀": {"pinyin": "fú", "meaning": "茀草；植物"},
    "茁": {"pinyin": "zhuó", "meaning": "茁壮；茂盛"},
    "茂": {"pinyin": "mào", "meaning": "茂盛；繁茂"},
    "范": {"pinyin": "fàn", "meaning": "范围；模范"},
    "茄": {"pinyin": "qié", "meaning": "茄子；蔬菜"},
    "茅": {"pinyin": "máo", "meaning": "茅草；茅屋"},
    "茆": {"pinyin": "máo", "meaning": "茆草；植物"},
    "茇": {"pinyin": "bá", "meaning": "茇草；植物"},
    "茈": {"pinyin": "cí", "meaning": "茈草；植物"},
    "茉": {"pinyin": "mò", "meaning": "茉莉；花名"},
    "茊": {"pinyin": "zì", "meaning": "茊草；植物"},
    "茋": {"pinyin": "zhǐ", "meaning": "茋草；植物"},
    "茌": {"pinyin": "chí", "meaning": "茌平；地名"},
    "茍": {"pinyin": "gǒu", "meaning": "茍且；姑且"},
    "茎": {"pinyin": "jīng", "meaning": "茎干；植物茎"},
    "茏": {"pinyin": "lóng", "meaning": "茏葱；茂盛"},
    "茐": {"pinyin": "chūn", "meaning": "茐草；植物"},
    "茑": {"pinyin": "niǎo", "meaning": "茑萝；植物"},
    "茒": {"pinyin": "yuán", "meaning": "茒草；植物"},
    "茓": {"pinyin": "xuè", "meaning": "茓草；植物"},
    "茔": {"pinyin": "yíng", "meaning": "茔地；墓地"},
    "茕": {"pinyin": "qióng", "meaning": "茕茕；孤独"},
    "茖": {"pinyin": "gé", "meaning": "茖草；植物"},
    "茗": {"pinyin": "míng", "meaning": "茗茶；茶叶"},
    "茘": {"pinyin": "lì", "meaning": "茘枝；荔枝"},
    "茙": {"pinyin": "róng", "meaning": "茙草；植物"},
    "茚": {"pinyin": "yìn", "meaning": "茚草；植物"},
    "茛": {"pinyin": "gèn", "meaning": "茛草；植物"},
    "茜": {"pinyin": "qiàn", "meaning": "茜草；植物"},
    "茝": {"pinyin": "chǎi", "meaning": "茝草；香草"},
    "茞": {"pinyin": "chén", "meaning": "茞草；植物"},
    "茟": {"pinyin": "yú", "meaning": "茟草；植物"},
    "茠": {"pinyin": "hāo", "meaning": "茠草；植物"},
    "茡": {"pinyin": "zhǐ", "meaning": "茡草；植物"},
    "茢": {"pinyin": "liè", "meaning": "茢草；植物"},
    "茣": {"pinyin": "gòu", "meaning": "茣草；植物"},
    "茤": {"pinyin": "duō", "meaning": "茤草；植物"},
    "茥": {"pinyin": "yuán", "meaning": "茥草；植物"},
    "茦": {"pinyin": "cì", "meaning": "茦草；植物"},
    "茧": {"pinyin": "jiǎn", "meaning": "茧子；蚕茧"},
    "茨": {"pinyin": "cí", "meaning": "茨菰；植物"},
    "茩": {"pinyin": "gòu", "meaning": "茩草；植物"},
    "茪": {"pinyin": "guāng", "meaning": "茪草；植物"},
    "茫": {"pinyin": "máng", "meaning": "茫然；茫茫"},
    "茬": {"pinyin": "chá", "meaning": "茬口；庄稼茬"},
    "茭": {"pinyin": "jiāo", "meaning": "茭白；蔬菜"},
    "茮": {"pinyin": "yù", "meaning": "茮草；植物"},
    "茯": {"pinyin": "fú", "meaning": "茯苓；药材"},
    "茰": {"pinyin": "yù", "meaning": "茰草；植物"},
    "茱": {"pinyin": "zhū", "meaning": "茱萸；植物"},
    "茲": {"pinyin": "zī", "meaning": "茲事；此事"},
    "茳": {"pinyin": "jiāng", "meaning": "茳草；植物"},
    "茴": {"pinyin": "huí", "meaning": "茴香；调料"},
    "茵": {"pinyin": "yīn", "meaning": "茵茵；绿草"},
    "茶": {"pinyin": "chá", "meaning": "茶叶；喝茶"},
    "茷": {"pinyin": "fā", "meaning": "茷草；植物"},
    "茸": {"pinyin": "róng", "meaning": "茸毛；鹿茸"},
    "茹": {"pinyin": "rú", "meaning": "茹素；吃菜"},
    "茺": {"pinyin": "chōng", "meaning": "茺蔚；植物"},
    "茻": {"pinyin": "mǎng", "meaning": "茻草；植物"},
    "茼": {"pinyin": "tóng", "meaning": "茼蒿；蔬菜"},
    "茽": {"pinyin": "zhòng", "meaning": "茽草；植物"},
    "茾": {"pinyin": "shēng", "meaning": "茾草；植物"},
    "茿": {"pinyin": "zhǐ", "meaning": "茿草；植物"},
    "荀": {"pinyin": "xún", "meaning": "荀子；人名"},
    "荁": {"pinyin": "huán", "meaning": "荁草；植物"},
    "荂": {"pinyin": "fū", "meaning": "荂草；植物"},
    "荃": {"pinyin": "quán", "meaning": "荃草；香草"},
    "荄": {"pinyin": "gāi", "meaning": "荄草；植物"},
    "草": {"pinyin": "cǎo", "meaning": "草地；青草"},
    "荆": {"pinyin": "jīng", "meaning": "荆棘；湖北"},
    "荇": {"pinyin": "xìng", "meaning": "荇菜；水草"},
    "荈": {"pinyin": "chuǎn", "meaning": "荈草；植物"},
    "草": {"pinyin": "xuàn", "meaning": "草草；植物"},
    "荊": {"pinyin": "jīng", "meaning": "荊棘；荆州"},
}

def batch_update_level2_characters_08():
    """第八批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_08_CHARACTERS.items():
            # 检查汉字是否存在于二级汉字中
            cursor.execute(
                "SELECT id FROM characters WHERE character = ? AND level = 2",
                (character,)
            )
            result = cursor.fetchone()
            
            if result:
                # 检查是否已有数据
                cursor.execute(
                    "SELECT pinyin, meaning FROM characters WHERE character = ? AND level = 2",
                    (character,)
                )
                existing = cursor.fetchone()
                
                if not existing[0] or not existing[1]:  # 如果拼音或含义为空
                    # 更新拼音和含义
                    cursor.execute(
                        "UPDATE characters SET pinyin = ?, meaning = ? WHERE character = ? AND level = 2",
                        (data["pinyin"], data["meaning"], character)
                    )
                    updated_count += 1
                    print(f"更新: {character} - {data['pinyin']} - {data['meaning']}")
        
        # 提交更改
        conn.commit()
        print(f"\n成功更新了 {updated_count} 个二级汉字的数据")
        
        # 检查更新后的统计
        cursor.execute('''
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN pinyin IS NOT NULL AND pinyin != '' THEN 1 END) as has_pinyin,
            COUNT(CASE WHEN meaning IS NOT NULL AND meaning != '' THEN 1 END) as has_meaning
        FROM characters 
        WHERE level = 2
        ''')
        
        result = cursor.fetchone()
        print(f"\n二级汉字更新后统计:")
        print(f"二级汉字总数: {result[0]}")
        print(f"有拼音的: {result[1]}")
        print(f"有含义的: {result[2]}")
        print(f"完成度: {result[1]/result[0]*100:.1f}%")
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第八批批量更新二级汉字数据...")
    success = batch_update_level2_characters_08()
    if success:
        print("第八批二级汉字批量更新完成！")
    else:
        print("第八批二级汉字批量更新失败！")
