#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二批二级汉字数据
BATCH_L2_02_CHARACTERS = {
    # 二级汉字数据
    "嚱": {"pinyin": "xiāo", "meaning": "嚱嚱；消散"},
    "嚲": {"pinyin": "duǒ", "meaning": "嚲嚲；垂下"},
    "嚳": {"pinyin": "kù", "meaning": "嚳嚳；古帝名"},
    "嚴": {"pinyin": "yán", "meaning": "嚴格；严厉"},
    "嚵": {"pinyin": "chán", "meaning": "嚵嚵；谗言"},
    "嚶": {"pinyin": "yīng", "meaning": "嚶嚶；鸟鸣"},
    "嚷": {"pinyin": "rǎng", "meaning": "嚷嚷；喧嚷"},
    "嚸": {"pinyin": "diān", "meaning": "嚸嚸；颠倒"},
    "嚹": {"pinyin": "là", "meaning": "嚹嚹；辣味"},
    "嚺": {"pinyin": "tà", "meaning": "嚺嚺；踏步"},
    "嚻": {"pinyin": "xiāo", "meaning": "嚻嚻；喧哗"},
    "嚼": {"pinyin": "jiáo", "meaning": "嚼食；咀嚼"},
    "嚽": {"pinyin": "chuò", "meaning": "嚽嚽；啜泣"},
    "嚾": {"pinyin": "huàn", "meaning": "嚾嚾；唤醒"},
    "嚿": {"pinyin": "huò", "meaning": "嚿嚿；或者"},
    "囀": {"pinyin": "zhuàn", "meaning": "囀鸣；鸟啭"},
    "囁": {"pinyin": "niè", "meaning": "囁嚅；低语"},
    "囂": {"pinyin": "xiāo", "meaning": "囂张；嚣张"},
    "囃": {"pinyin": "cà", "meaning": "囃囃；杂音"},
    "囄": {"pinyin": "lǐ", "meaning": "囄囄；理由"},
    "囅": {"pinyin": "chǎn", "meaning": "囅囅；谄媚"},
    "囆": {"pinyin": "chái", "meaning": "囆囆；柴火"},
    "囇": {"pinyin": "lì", "meaning": "囇囇；厉害"},
    "囈": {"pinyin": "yì", "meaning": "囈语；梦话"},
    "囉": {"pinyin": "luō", "meaning": "囉嗦；啰嗦"},
    "囊": {"pinyin": "náng", "meaning": "囊袋；口袋"},
    "囋": {"pinyin": "zàn", "meaning": "囋囋；赞美"},
    "囌": {"pinyin": "sū", "meaning": "囌囌；苏醒"},
    "囍": {"pinyin": "xǐ", "meaning": "囍字；双喜"},
    "囎": {"pinyin": "sǒu", "meaning": "囎囎；搜索"},
    "囏": {"pinyin": "jiān", "meaning": "囏难；艰难"},
    "囐": {"pinyin": "zá", "meaning": "囐囐；杂乱"},
    "囑": {"pinyin": "zhǔ", "meaning": "囑咐；嘱托"},
    "囒": {"pinyin": "lán", "meaning": "囒囒；拦阻"},
    "囓": {"pinyin": "niè", "meaning": "囓咬；啃咬"},
    "囔": {"pinyin": "nāng", "meaning": "囔囔；嘟囔"},
    "囕": {"pinyin": "mǐn", "meaning": "囕囕；敏捷"},
    "囖": {"pinyin": "luō", "meaning": "囖囖；啰嗦"},
    "囗": {"pinyin": "wéi", "meaning": "囗字；围字"},
    "囘": {"pinyin": "huí", "meaning": "囘转；回转"},
    "囙": {"pinyin": "yīn", "meaning": "囙为；因为"},
    "囚": {"pinyin": "qiú", "meaning": "囚犯；囚禁"},
    "四": {"pinyin": "sì", "meaning": "四个；数字"},
    "囜": {"pinyin": "nín", "meaning": "囜囜；您好"},
    "囝": {"pinyin": "jiǎn", "meaning": "囝仔；孩子"},
    "回": {"pinyin": "huí", "meaning": "回来；返回"},
    "囟": {"pinyin": "xìn", "meaning": "囟门；头顶"},
    "因": {"pinyin": "yīn", "meaning": "因为；原因"},
    "囡": {"pinyin": "nān", "meaning": "囡囡；女儿"},
    "团": {"pinyin": "tuán", "meaning": "团体；团结"},
    "囤": {"pinyin": "tún", "meaning": "囤积；储存"},
    "囥": {"pinyin": "kàng", "meaning": "囥藏；隐藏"},
    "囦": {"pinyin": "yuān", "meaning": "囦囦；冤枉"},
    "囧": {"pinyin": "jiǒng", "meaning": "囧囧；窘迫"},
    "囨": {"pinyin": "piāo", "meaning": "囨囨；飘浮"},
    "囩": {"pinyin": "yún", "meaning": "囩囩；云朵"},
    "囪": {"pinyin": "cōng", "meaning": "囪囪；聪明"},
    "囫": {"pinyin": "hú", "meaning": "囫囵；完整"},
    "囬": {"pinyin": "huí", "meaning": "囬转；回转"},
    "园": {"pinyin": "yuán", "meaning": "园子；花园"},
    "囮": {"pinyin": "é", "meaning": "囮鸟；诱鸟"},
    "囯": {"pinyin": "guó", "meaning": "囯家；国家"},
    "困": {"pinyin": "kùn", "meaning": "困难；困倦"},
    "囱": {"pinyin": "cōng", "meaning": "囱囱；烟囱"},
    "囲": {"pinyin": "wéi", "meaning": "囲绕；围绕"},
    "图": {"pinyin": "tú", "meaning": "图画；地图"},
    "囵": {"pinyin": "lún", "meaning": "囵囵；完整"},
    "囶": {"pinyin": "guó", "meaning": "囶囶；国土"},
    "囷": {"pinyin": "qūn", "meaning": "囷仓；粮仓"},
    "囸": {"pinyin": "rì", "meaning": "囸囸；日子"},
    "囹": {"pinyin": "líng", "meaning": "囹圄；监狱"},
    "固": {"pinyin": "gù", "meaning": "固定；坚固"},
    "囻": {"pinyin": "guó", "meaning": "囻民；国民"},
    "囼": {"pinyin": "tái", "meaning": "囼囼；台阶"},
    "国": {"pinyin": "guó", "meaning": "国家；祖国"},
    "囿": {"pinyin": "yòu", "meaning": "囿于；局限"},
    "圀": {"pinyin": "guó", "meaning": "圀家；国家"},
    "圁": {"pinyin": "yín", "meaning": "圁圁；银色"},
    "圂": {"pinyin": "hùn", "meaning": "圂圂；混乱"},
    "圃": {"pinyin": "pǔ", "meaning": "圃园；菜园"},
    "圄": {"pinyin": "yǔ", "meaning": "圄禁；囚禁"},
    "圅": {"pinyin": "hán", "meaning": "圅圅；含有"},
    "圆": {"pinyin": "yuán", "meaning": "圆形；圆满"},
    "圇": {"pinyin": "lún", "meaning": "圇圇；轮回"},
    "圈": {"pinyin": "quān", "meaning": "圈子；圆圈"},
    "圉": {"pinyin": "yǔ", "meaning": "圉人；养马"},
    "圊": {"pinyin": "qīng", "meaning": "圊厕；厕所"},
    "國": {"pinyin": "yà", "meaning": "國國；压制"},
    "圌": {"pinyin": "chuí", "meaning": "圌山；山名"},
    "圍": {"pinyin": "wéi", "meaning": "圍绕；包围"},
    "圎": {"pinyin": "yuán", "meaning": "圎圆；圆形"},
    "圏": {"pinyin": "quān", "meaning": "圏子；圈子"},
    "圐": {"pinyin": "kū", "meaning": "圐圙；蒙古"},
    "圑": {"pinyin": "tuán", "meaning": "圑体；团体"},
    "園": {"pinyin": "yuán", "meaning": "園林；花园"},
    "圓": {"pinyin": "yuán", "meaning": "圓满；圆满"},
    "圔": {"pinyin": "yà", "meaning": "圔圔；压迫"},
    "圕": {"pinyin": "tuān", "meaning": "圕圕；图书"},
    "圖": {"pinyin": "tú", "meaning": "圖画；图画"},
    "圗": {"pinyin": "tú", "meaning": "圗圗；图案"},
    "團": {"pinyin": "tuán", "meaning": "團结；团结"},
    "圙": {"pinyin": "lüè", "meaning": "圙圙；掠夺"},
    "圚": {"pinyin": "huí", "meaning": "圚圚；回转"},
    "圛": {"pinyin": "yì", "meaning": "圛圛；意思"},
    "圜": {"pinyin": "yuán", "meaning": "圜形；圆形"},
    "圝": {"pinyin": "luán", "meaning": "圝圝；卵形"},
    "圞": {"pinyin": "luán", "meaning": "圞圞；峦山"},
    "土": {"pinyin": "tǔ", "meaning": "土地；泥土"},
    "圠": {"pinyin": "yà", "meaning": "圠圠；压土"},
    "圡": {"pinyin": "tǔ", "meaning": "圡地；土地"},
    "圢": {"pinyin": "tǐng", "meaning": "圢圢；挺立"},
}

def batch_update_level2_characters_02():
    """第二批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_02_CHARACTERS.items():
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
    print("开始第二批批量更新二级汉字数据...")
    success = batch_update_level2_characters_02()
    if success:
        print("第二批二级汉字批量更新完成！")
    else:
        print("第二批二级汉字批量更新失败！")
