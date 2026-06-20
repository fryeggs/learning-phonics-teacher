#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第一批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第一批二级汉字数据
BATCH_L2_01_CHARACTERS = {
    # 二级汉字数据
    "数": {"pinyin": "shù", "meaning": "数字；数量"},
    "煎": {"pinyin": "jiān", "meaning": "煎炸；煎熬"},
    "塑": {"pinyin": "sù", "meaning": "塑料；塑造"},
    "慈": {"pinyin": "cí", "meaning": "慈祥；慈爱"},
    "煤": {"pinyin": "méi", "meaning": "煤炭；燃料"},
    "煌": {"pinyin": "huáng", "meaning": "辉煌；明亮"},
    "满": {"pinyin": "mǎn", "meaning": "满足；充满"},
    "漠": {"pinyin": "mò", "meaning": "沙漠；冷漠"},
    "滇": {"pinyin": "diān", "meaning": "云南；滇池"},
    "源": {"pinyin": "yuán", "meaning": "源头；来源"},
    "滤": {"pinyin": "lǜ", "meaning": "过滤；筛选"},
    "滥": {"pinyin": "làn", "meaning": "滥用；泛滥"},
    "滔": {"pinyin": "tāo", "meaning": "滔滔；滔天"},
    "溪": {"pinyin": "xī", "meaning": "小溪；溪流"},
    "溜": {"pinyin": "liū", "meaning": "溜走；光滑"},
    "漓": {"pinyin": "lí", "meaning": "漓江；水名"},
    "滚": {"pinyin": "gǔn", "meaning": "滚动；滚开"},
    "溢": {"pinyin": "yì", "meaning": "溢出；满溢"},
    "溯": {"pinyin": "sù", "meaning": "溯源；追溯"},
    "滨": {"pinyin": "bīn", "meaning": "海滨；河滨"},
    "溶": {"pinyin": "róng", "meaning": "溶解；融化"},
    "溺": {"pinyin": "nì", "meaning": "溺水；沉溺"},
    "寞": {"pinyin": "mò", "meaning": "寂寞；孤独"},
    "窟": {"pinyin": "kū", "meaning": "洞窟；窟窿"},
    "寝": {"pinyin": "qǐn", "meaning": "寝室；就寝"},
    "褂": {"pinyin": "guà", "meaning": "褂子；外衣"},
    "裤": {"pinyin": "kù", "meaning": "裤子；长裤"},
    "谬": {"pinyin": "miù", "meaning": "谬误；错误"},
    "谭": {"pinyin": "tán", "meaning": "谭话；姓氏"},
    "谱": {"pinyin": "pǔ", "meaning": "谱子；乐谱"},
    "屯": {"pinyin": "tún", "meaning": "屯积；村屯"},
    "巷": {"pinyin": "xiàng", "meaning": "巷子；小巷"},
    "涿": {"pinyin": "zhuō", "meaning": "涿州；地名"},
    "媳": {"pinyin": "xí", "meaning": "媳妇；儿媳"},
    "嫁": {"pinyin": "jià", "meaning": "嫁人；出嫁"},
    "缚": {"pinyin": "fù", "meaning": "捆缚；束缚"},
    "缤": {"pinyin": "bīn", "meaning": "缤纷；繁多"},
    "缨": {"pinyin": "yīng", "meaning": "缨子；帽缨"},
    "瑶": {"pinyin": "yáo", "meaning": "瑶族；美玉"},
    "瑜": {"pinyin": "yú", "meaning": "瑜伽；美玉"},
    "瑕": {"pinyin": "xiá", "meaning": "瑕疵；缺点"},
    "瑰": {"pinyin": "guī", "meaning": "瑰宝；珍贵"},
    "瑞": {"pinyin": "ruì", "meaning": "瑞雪；吉祥"},
    "瑟": {"pinyin": "sè", "meaning": "瑟瑟；乐器"},
    "瑙": {"pinyin": "nǎo", "meaning": "玛瑙；宝石"},
    "魄": {"pinyin": "pò", "meaning": "魂魄；气魄"},
    "魅": {"pinyin": "mèi", "meaning": "魅力；妖魅"},
    "魏": {"pinyin": "wèi", "meaning": "魏国；姓氏"},
    "魔": {"pinyin": "mó", "meaning": "魔鬼；魔法"},
    "墅": {"pinyin": "shù", "meaning": "别墅；庄园"},
    "墟": {"pinyin": "xū", "meaning": "废墟；集市"},
    "墩": {"pinyin": "dūn", "meaning": "土墩；桥墩"},
    "嘉": {"pinyin": "jiā", "meaning": "嘉奖；美好"},
    "嘱": {"pinyin": "zhǔ", "meaning": "嘱咐；叮嘱"},
    "嘲": {"pinyin": "cháo", "meaning": "嘲笑；讥讽"},
    "嘴": {"pinyin": "zuǐ", "meaning": "嘴巴；口"},
    "嘶": {"pinyin": "sī", "meaning": "嘶叫；嘶哑"},
    "嘹": {"pinyin": "liáo", "meaning": "嘹亮；响亮"},
    "嘻": {"pinyin": "xī", "meaning": "嘻嘻；笑声"},
    "嘿": {"pinyin": "hēi", "meaning": "嘿嘿；感叹"},
    "噎": {"pinyin": "yē", "meaning": "噎住；哽咽"},
    "噗": {"pinyin": "pū", "meaning": "噗噗；象声词"},
    "噘": {"pinyin": "juē", "meaning": "噘嘴；撅起"},
    "噙": {"pinyin": "qín", "meaning": "噙着；含着"},
    "噜": {"pinyin": "lū", "meaning": "噜噜；象声词"},
    "噢": {"pinyin": "ō", "meaning": "噢噢；感叹"},
    "器": {"pinyin": "qì", "meaning": "器具；器官"},
    "噩": {"pinyin": "è", "meaning": "噩梦；凶恶"},
    "噪": {"pinyin": "zào", "meaning": "噪音；喧闹"},
    "噫": {"pinyin": "yī", "meaning": "噫嘻；感叹"},
    "噬": {"pinyin": "shì", "meaning": "噬咬；吞噬"},
    "噱": {"pinyin": "jué", "meaning": "噱头；笑料"},
    "噴": {"pinyin": "pēn", "meaning": "噴射；喷发"},
    "噶": {"pinyin": "gá", "meaning": "噶嘎；象声词"},
    "噸": {"pinyin": "dūn", "meaning": "噸位；重量单位"},
    "噹": {"pinyin": "dāng", "meaning": "噹噹；象声词"},
    "噻": {"pinyin": "sāi", "meaning": "噻噻；象声词"},
    "噼": {"pinyin": "pī", "meaning": "噼啪；劈裂声"},
    "嚀": {"pinyin": "níng", "meaning": "嚀嚀；叮咛"},
    "嚇": {"pinyin": "xià", "meaning": "嚇人；惊吓"},
    "嚎": {"pinyin": "háo", "meaning": "嚎叫；哭嚎"},
    "嚏": {"pinyin": "tì", "meaning": "嚏喷；打喷嚏"},
    "嚐": {"pinyin": "cháng", "meaning": "嚐试；品尝"},
    "嚓": {"pinyin": "cā", "meaning": "嚓嚓；象声词"},
    "嚕": {"pinyin": "lū", "meaning": "嚕嚕；象声词"},
    "嚗": {"pinyin": "bào", "meaning": "嚗嚗；爆裂声"},
    "嚙": {"pinyin": "niè", "meaning": "嚙咬；啃咬"},
    "嚚": {"pinyin": "yín", "meaning": "嚚嚚；愚顽"},
    "嚜": {"pinyin": "mò", "meaning": "嚜嚜；默然"},
    "嚝": {"pinyin": "hōng", "meaning": "嚝嚝；轰鸣"},
    "嚞": {"pinyin": "zhé", "meaning": "嚞嚞；哲理"},
    "嚟": {"pinyin": "lái", "meaning": "嚟嚟；来到"},
    "嚠": {"pinyin": "liú", "meaning": "嚠嚠；流畅"},
    "嚡": {"pinyin": "lài", "meaning": "嚡嚡；赖皮"},
    "嚢": {"pinyin": "náng", "meaning": "嚢嚢；囊袋"},
    "嚣": {"pinyin": "xiāo", "meaning": "嚣张；喧嚣"},
    "嚤": {"pinyin": "mó", "meaning": "嚤嚤；摩擦"},
    "嚥": {"pinyin": "yàn", "meaning": "嚥下；吞咽"},
    "嚦": {"pinyin": "lì", "meaning": "嚦嚦；清脆"},
    "嚧": {"pinyin": "lú", "meaning": "嚧嚧；炉火"},
    "嚨": {"pinyin": "lóng", "meaning": "嚨嚨；咙喉"},
    "嚩": {"pinyin": "wá", "meaning": "嚩嚩；娃娃"},
    "嚪": {"pinyin": "tān", "meaning": "嚪嚪；贪婪"},
    "嚫": {"pinyin": "chèn", "meaning": "嚫嚫；趁机"},
    "嚬": {"pinyin": "pín", "meaning": "嚬嚬；频繁"},
    "嚭": {"pinyin": "pǐ", "meaning": "嚭嚭；否定"},
    "嚮": {"pinyin": "xiàng", "meaning": "嚮往；向往"},
    "嚯": {"pinyin": "huò", "meaning": "嚯嚯；惊叹"},
    "嚰": {"pinyin": "mò", "meaning": "嚰嚰；默默"},
}

def batch_update_level2_characters_01():
    """第一批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_01_CHARACTERS.items():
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
    print("开始第一批批量更新二级汉字数据...")
    success = batch_update_level2_characters_01()
    if success:
        print("第一批二级汉字批量更新完成！")
    else:
        print("第一批二级汉字批量更新失败！")
