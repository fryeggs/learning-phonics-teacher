#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十五批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十五批常用汉字数据
BATCH_45_CHARACTERS = {
    # 继续补充常用汉字
    "嘒": {"pinyin": "huì", "meaning": "嘒嘒；慧声"},
    "嘓": {"pinyin": "guō", "meaning": "嘓嘓；国声"},
    "嘔": {"pinyin": "ǒu", "meaning": "嘔吐；呕吐"},
    "嘕": {"pinyin": "xiān", "meaning": "嘕嘕；先声"},
    "嘖": {"pinyin": "zé", "meaning": "嘖嘖；责声"},
    "嘗": {"pinyin": "cháng", "meaning": "嘗试；尝试"},
    "嘘": {"pinyin": "xū", "meaning": "嘘声；安静"},
    "嘙": {"pinyin": "bò", "meaning": "嘙嘙；博声"},
    "嘚": {"pinyin": "de", "meaning": "嘚嘚；得声"},
    "嘛": {"pinyin": "ma", "meaning": "嘛嘛；语气"},

    # 更多语气类汉字
    "嘜": {"pinyin": "mài", "meaning": "嘜嘜；卖声"},
    "嘝": {"pinyin": "hù", "meaning": "嘝嘝；护声"},
    "嘞": {"pinyin": "lei", "meaning": "嘞嘞；了声"},
    "嘟": {"pinyin": "dū", "meaning": "嘟嘟；嘴形"},
    "嘠": {"pinyin": "gá", "meaning": "嘠嘠；嘎声"},
    "嘡": {"pinyin": "tāng", "meaning": "嘡嘡；汤声"},
    "嘢": {"pinyin": "yě", "meaning": "嘢嘢；也声"},
    "嘣": {"pinyin": "bēng", "meaning": "嘣嘣；崩声"},
    "嘤": {"pinyin": "yīng", "meaning": "嘤嘤；鸟鸣"},
    "嘥": {"pinyin": "sāi", "meaning": "嘥嘥；塞声"},

    # 更多鸟鸣类汉字
    "嘦": {"pinyin": "jiào", "meaning": "嘦嘦；叫声"},
    "嘧": {"pinyin": "mì", "meaning": "嘧嘧；密声"},
    "嘨": {"pinyin": "xiāo", "meaning": "嘨嘨；消声"},
    "嘩": {"pinyin": "huá", "meaning": "嘩然；哗然"},
    "嘪": {"pinyin": "mái", "meaning": "嘪嘪；埋声"},
    "嘫": {"pinyin": "rán", "meaning": "嘫嘫；然声"},
    "嘬": {"pinyin": "chuài", "meaning": "嘬嘬；啜声"},
    "嘭": {"pinyin": "pēng", "meaning": "嘭嘭；砰声"},
    "嘮": {"pinyin": "láo", "meaning": "嘮叨；唠叨"},
    "嘯": {"pinyin": "xiào", "meaning": "嘯叫；啸叫"},

    # 更多唠叨类汉字
    "嘰": {"pinyin": "jī", "meaning": "嘰嘰；鸡声"},
    "嘱": {"pinyin": "zhǔ", "meaning": "嘱咐；叮嘱"},
    "嘲": {"pinyin": "cháo", "meaning": "嘲笑；讥笑"},
    "嘳": {"pinyin": "kuì", "meaning": "嘳嘳；愧声"},
    "嘴": {"pinyin": "zuǐ", "meaning": "嘴巴；口"},
    "嘵": {"pinyin": "xiāo", "meaning": "嘵嘵；消声"},
    "嘶": {"pinyin": "sī", "meaning": "嘶叫；马鸣"},
    "嘷": {"pinyin": "háo", "meaning": "嘷嘷；嚎声"},
    "嘸": {"pinyin": "fǔ", "meaning": "嘸嘸；抚声"},
    "嘹": {"pinyin": "liáo", "meaning": "嘹亮；响亮"},

    # 更多响亮类汉字
    "嘺": {"pinyin": "lái", "meaning": "嘺嘺；来声"},
    "嘻": {"pinyin": "xī", "meaning": "嘻嘻；笑声"},
    "嘼": {"pinyin": "chù", "meaning": "嘼嘼；畜声"},
    "嘽": {"pinyin": "tān", "meaning": "嘽嘽；贪声"},
    "嘾": {"pinyin": "tàn", "meaning": "嘾嘾；叹声"},
    "嘿": {"pinyin": "hēi", "meaning": "嘿嘿；黑声"},
    "噀": {"pinyin": "xùn", "meaning": "噀噀；训声"},
    "噁": {"pinyin": "ě", "meaning": "噁心；恶心"},
    "噂": {"pinyin": "zǔn", "meaning": "噂噂；尊声"},
    "噃": {"pinyin": "nā", "meaning": "噃噃；拿声"},

    # 更多笑声类汉字
    "噄": {"pinyin": "chuò", "meaning": "噄噄；绰声"},
    "噅": {"pinyin": "huì", "meaning": "噅噅；慧声"},
    "噆": {"pinyin": "zǎn", "meaning": "噆噆；赞声"},
    "噇": {"pinyin": "chuáng", "meaning": "噇噇；床声"},
    "噈": {"pinyin": "cù", "meaning": "噈噈；促声"},
    "噉": {"pinyin": "dàn", "meaning": "噉噉；但声"},
    "噊": {"pinyin": "yù", "meaning": "噊噊；欲声"},
    "噋": {"pinyin": "tūn", "meaning": "噋噋；吞声"},
    "噌": {"pinyin": "cēng", "meaning": "噌噌；蹭声"},
    "噍": {"pinyin": "jiào", "meaning": "噍噍；嚼声"},

    # 更多嚼声类汉字
    "噎": {"pinyin": "yē", "meaning": "噎住；哽住"},
    "噏": {"pinyin": "xī", "meaning": "噏噏；吸声"},
    "噐": {"pinyin": "qì", "meaning": "噐噐；器声"},
    "噑": {"pinyin": "yín", "meaning": "噑噑；吟声"},
    "噒": {"pinyin": "lián", "meaning": "噒噒；连声"},
    "噓": {"pinyin": "xū", "meaning": "噓声；嘘声"},
    "噔": {"pinyin": "dēng", "meaning": "噔噔；登声"},
    "噕": {"pinyin": "huì", "meaning": "噕噕；慧声"},
    "噖": {"pinyin": "yīn", "meaning": "噖噖；音声"},
    "噗": {"pinyin": "pū", "meaning": "噗噗；扑声"},

    # 更多哽住类汉字
    "噘": {"pinyin": "juē", "meaning": "噘嘴；撅嘴"},
    "噙": {"pinyin": "qín", "meaning": "噙着；含着"},
    "噚": {"pinyin": "xún", "meaning": "噚噚；寻声"},
    "噛": {"pinyin": "niè", "meaning": "噛噛；啮声"},
    "噜": {"pinyin": "lū", "meaning": "噜噜；撸声"},
    "噝": {"pinyin": "sī", "meaning": "噝噝；丝声"},
    "噞": {"pinyin": "yǎn", "meaning": "噞噞；眼声"},
    "噟": {"pinyin": "yìng", "meaning": "噟噟；应声"},
    "噠": {"pinyin": "dā", "meaning": "噠噠；哒声"},
    "噡": {"pinyin": "sēn", "meaning": "噡噡；森声"},

    # 更多撅嘴类汉字
    "噢": {"pinyin": "ō", "meaning": "噢噢；哦声"},
    "噣": {"pinyin": "zhòu", "meaning": "噣噣；昼声"},
    "噤": {"pinyin": "jìn", "meaning": "噤声；禁声"},
    "噥": {"pinyin": "nóng", "meaning": "噥噥；农声"},
    "噦": {"pinyin": "yuě", "meaning": "噦噦；约声"},
    "噧": {"pinyin": "jiè", "meaning": "噧噧；介声"},
    "器": {"pinyin": "qì", "meaning": "器具；工具"},
    "噩": {"pinyin": "è", "meaning": "噩梦；恶梦"},
    "噪": {"pinyin": "zào", "meaning": "噪音；吵闹"},
    "噫": {"pinyin": "yī", "meaning": "噫嘻；感叹"},

    # 更多工具类汉字
    "噬": {"pinyin": "shì", "meaning": "噬咬；咬"},
    "噭": {"pinyin": "jiào", "meaning": "噭噭；叫声"},
    "噮": {"pinyin": "yuán", "meaning": "噮噮；元声"},
    "噯": {"pinyin": "ài", "meaning": "噯气；嗳气"},
    "噰": {"pinyin": "yōng", "meaning": "噰噰；拥声"},
    "噱": {"pinyin": "jué", "meaning": "噱头；笑料"},
    "噲": {"pinyin": "kuài", "meaning": "噲噲；快声"},
    "噳": {"pinyin": "yù", "meaning": "噳噳；欲声"},
    "噴": {"pinyin": "pēn", "meaning": "噴射；喷射"},
    "噵": {"pinyin": "dào", "meaning": "噵噵；道声"},

    # 更多咬类汉字
    "噶": {"pinyin": "gá", "meaning": "噶噶；嘎声"},
    "噷": {"pinyin": "hēn", "meaning": "噷噷；恨声"},
    "噸": {"pinyin": "dūn", "meaning": "噸位；吨位"},
    "噹": {"pinyin": "dāng", "meaning": "噹噹；当声"},
    "噺": {"pinyin": "xīn", "meaning": "噺噺；新声"},
    "噻": {"pinyin": "sāi", "meaning": "噻噻；塞声"},
    "噼": {"pinyin": "pī", "meaning": "噼啪；劈啪"},
    "噽": {"pinyin": "liù", "meaning": "噽噽；六声"},
    "噾": {"pinyin": "yīn", "meaning": "噾噾；音声"},
    "噿": {"pinyin": "zhuì", "meaning": "噿噿；坠声"},

    # 更多吨位类汉字
    "嚀": {"pinyin": "níng", "meaning": "嚀嚀；宁声"},
    "嚁": {"pinyin": "dí", "meaning": "嚁嚁；敌声"},
    "嚂": {"pinyin": "lán", "meaning": "嚂嚂；兰声"},
    "嚃": {"pinyin": "tà", "meaning": "嚃嚃；踏声"},
    "嚄": {"pinyin": "huò", "meaning": "嚄嚄；或声"},
    "嚅": {"pinyin": "rú", "meaning": "嚅嚅；如声"},
    "嚆": {"pinyin": "hāo", "meaning": "嚆嚆；嚎声"},
    "嚇": {"pinyin": "xià", "meaning": "嚇人；吓人"},
    "嚈": {"pinyin": "yè", "meaning": "嚈嚈；夜声"},
    "嚉": {"pinyin": "duò", "meaning": "嚉嚉；堕声"},

    # 更多劈啪类汉字
    "嚊": {"pinyin": "pì", "meaning": "嚊嚊；辟声"},
    "嚋": {"pinyin": "chuò", "meaning": "嚋嚋；绰声"},
    "嚌": {"pinyin": "jì", "meaning": "嚌嚌；济声"},
    "嚍": {"pinyin": "jìn", "meaning": "嚍嚍；进声"},
    "嚎": {"pinyin": "háo", "meaning": "嚎叫；大叫"},
    "嚏": {"pinyin": "tì", "meaning": "嚏喷；打喷嚏"},
    "嚐": {"pinyin": "cháng", "meaning": "嚐试；尝试"},
    "嚑": {"pinyin": "dùn", "meaning": "嚑嚑；顿声"},
    "嚒": {"pinyin": "me", "meaning": "嚒嚒；么声"},
    "嚓": {"pinyin": "cā", "meaning": "嚓嚓；擦声"},

    # 更多吓人类汉字
    "嚔": {"pinyin": "tì", "meaning": "嚔嚔；啼声"},
    "嚕": {"pinyin": "lū", "meaning": "嚕嚕；撸声"},
    "嚖": {"pinyin": "lóng", "meaning": "嚖嚖；龙声"},
    "嚗": {"pinyin": "bào", "meaning": "嚗嚗；爆声"},
    "嚘": {"pinyin": "yōu", "meaning": "嚘嚘；忧声"},
    "嚙": {"pinyin": "niè", "meaning": "嚙咬；啮咬"},
    "嚚": {"pinyin": "yín", "meaning": "嚚嚚；银声"},
    "嚛": {"pinyin": "huò", "meaning": "嚛嚛；或声"},
    "嚜": {"pinyin": "mò", "meaning": "嚜嚜；默声"},
    "嚝": {"pinyin": "hōng", "meaning": "嚝嚝；轰声"},
}

def batch_update_characters_45():
    """第四十五批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        updated_count = 0

        for character, data in BATCH_45_CHARACTERS.items():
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
    print("开始第四十五批批量更新一级汉字数据...")
    success = batch_update_characters_45()
    if success:
        print("第四十五批批量更新完成！")
    else:
        print("第四十五批批量更新失败！")