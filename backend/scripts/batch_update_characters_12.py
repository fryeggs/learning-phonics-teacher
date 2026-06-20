#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十二批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十二批常用汉字数据
BATCH_12_CHARACTERS = {
    # 更多基础汉字
    "想": {"pinyin": "xiǎng", "meaning": "想念；思考"},
    "思": {"pinyin": "sī", "meaning": "思考；思想"},
    "考": {"pinyin": "kǎo", "meaning": "考试；思考"},
    "虑": {"pinyin": "lǜ", "meaning": "考虑；思虑"},
    "忆": {"pinyin": "yì", "meaning": "回忆；记忆"},
    "记": {"pinyin": "jì", "meaning": "记住；记录"},
    "忘": {"pinyin": "wàng", "meaning": "忘记；遗忘"},
    "念": {"pinyin": "niàn", "meaning": "想念；念书"},
    "怀": {"pinyin": "huái", "meaning": "怀念；怀抱"},
    "恋": {"pinyin": "liàn", "meaning": "恋爱；留恋"},
    
    # 更多动词
    "睡": {"pinyin": "shuì", "meaning": "睡觉；睡眠"},
    "醒": {"pinyin": "xǐng", "meaning": "醒来；清醒"},
    "梦": {"pinyin": "mèng", "meaning": "做梦；梦想"},
    "休": {"pinyin": "xiū", "meaning": "休息；休假"},
    "息": {"pinyin": "xī", "meaning": "休息；消息"},
    "眠": {"pinyin": "mián", "meaning": "睡眠；冬眠"},
    "困": {"pinyin": "kùn", "meaning": "困倦；困难"},
    "倦": {"pinyin": "juàn", "meaning": "疲倦；厌倦"},
    "累": {"pinyin": "lèi", "meaning": "疲累；劳累"},
    "乏": {"pinyin": "fá", "meaning": "疲乏；缺乏"},
    
    # 更多形容词
    "聪": {"pinyin": "cōng", "meaning": "聪明；聪慧"},
    "明": {"pinyin": "míng", "meaning": "聪明；明亮"},
    "慧": {"pinyin": "huì", "meaning": "智慧；聪慧"},
    "智": {"pinyin": "zhì", "meaning": "智慧；智力"},
    "愚": {"pinyin": "yú", "meaning": "愚蠢；愚笨"},
    "蠢": {"pinyin": "chǔn", "meaning": "愚蠢；笨拙"},
    "傻": {"pinyin": "shǎ", "meaning": "傻瓜；愚蠢"},
    "呆": {"pinyin": "dāi", "meaning": "呆板；发呆"},
    "笨": {"pinyin": "bèn", "meaning": "笨拙；愚笨"},
    "巧": {"pinyin": "qiǎo", "meaning": "巧妙；技巧"},
    
    # 更多情感词汇
    "哭": {"pinyin": "kū", "meaning": "哭泣；哭声"},
    "泣": {"pinyin": "qì", "meaning": "哭泣；抽泣"},
    "泪": {"pinyin": "lèi", "meaning": "眼泪；泪水"},
    "笑": {"pinyin": "xiào", "meaning": "笑容；微笑"},
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    "喜": {"pinyin": "xǐ", "meaning": "喜悦；喜欢"},
    "悦": {"pinyin": "yuè", "meaning": "愉悦；高兴"},
    "愉": {"pinyin": "yú", "meaning": "愉快；快乐"},
    "欢": {"pinyin": "huān", "meaning": "欢乐；欢迎"},
    "兴": {"pinyin": "xìng", "meaning": "高兴；兴趣"},
    
    # 更多家庭词汇
    "爸": {"pinyin": "bà", "meaning": "爸爸；父亲"},
    "妈": {"pinyin": "mā", "meaning": "妈妈；母亲"},
    "爷": {"pinyin": "yé", "meaning": "爷爷；祖父"},
    "奶": {"pinyin": "nǎi", "meaning": "奶奶；牛奶"},
    "姥": {"pinyin": "lǎo", "meaning": "姥姥；外祖母"},
    "舅": {"pinyin": "jiù", "meaning": "舅舅；舅父"},
    "姨": {"pinyin": "yí", "meaning": "阿姨；姨妈"},
    "叔": {"pinyin": "shū", "meaning": "叔叔；叔父"},
    "伯": {"pinyin": "bó", "meaning": "伯伯；伯父"},
    "姑": {"pinyin": "gū", "meaning": "姑姑；姑妈"},
    
    # 更多称呼词汇
    "哥": {"pinyin": "gē", "meaning": "哥哥；大哥"},
    "弟": {"pinyin": "dì", "meaning": "弟弟；小弟"},
    "姐": {"pinyin": "jiě", "meaning": "姐姐；大姐"},
    "妹": {"pinyin": "mèi", "meaning": "妹妹；小妹"},
    "兄": {"pinyin": "xiōng", "meaning": "兄弟；哥哥"},
    "弟": {"pinyin": "dì", "meaning": "兄弟；弟弟"},
    "姊": {"pinyin": "zǐ", "meaning": "姊妹；姐姐"},
    "妹": {"pinyin": "mèi", "meaning": "姊妹；妹妹"},
    "夫": {"pinyin": "fū", "meaning": "丈夫；夫妻"},
    "妻": {"pinyin": "qī", "meaning": "妻子；夫妻"},
    
    # 更多学校词汇
    "校": {"pinyin": "xiào", "meaning": "学校；校园"},
    "园": {"pinyin": "yuán", "meaning": "校园；花园"},
    "班": {"pinyin": "bān", "meaning": "班级；上班"},
    "级": {"pinyin": "jí", "meaning": "年级；等级"},
    "组": {"pinyin": "zǔ", "meaning": "小组；组织"},
    "队": {"pinyin": "duì", "meaning": "队伍；排队"},
    "员": {"pinyin": "yuán", "meaning": "队员；成员"},
    "长": {"pinyin": "zhǎng", "meaning": "队长；班长"},
    "委": {"pinyin": "wěi", "meaning": "委员；委托"},
    "干": {"pinyin": "gàn", "meaning": "干部；干活"},
    
    # 更多学习用品
    "本": {"pinyin": "běn", "meaning": "本子；课本"},
    "册": {"pinyin": "cè", "meaning": "册子；手册"},
    "页": {"pinyin": "yè", "meaning": "页面；书页"},
    "章": {"pinyin": "zhāng", "meaning": "章节；文章"},
    "节": {"pinyin": "jié", "meaning": "章节；节日"},
    "段": {"pinyin": "duàn", "meaning": "段落；一段"},
    "句": {"pinyin": "jù", "meaning": "句子；语句"},
    "词": {"pinyin": "cí", "meaning": "词语；单词"},
    "字": {"pinyin": "zì", "meaning": "汉字；文字"},
    "文": {"pinyin": "wén", "meaning": "文字；文章"},
    
    # 更多运动词汇
    "踢": {"pinyin": "tī", "meaning": "踢球；踢腿"},
    "投": {"pinyin": "tóu", "meaning": "投球；投掷"},
    "掷": {"pinyin": "zhì", "meaning": "投掷；掷球"},
    "抛": {"pinyin": "pāo", "meaning": "抛球；抛弃"},
    "接": {"pinyin": "jiē", "meaning": "接球；接受"},
    "传": {"pinyin": "chuán", "meaning": "传球；传递"},
    "递": {"pinyin": "dì", "meaning": "传递；递给"},
    "送": {"pinyin": "sòng", "meaning": "传送；赠送"},
    "运": {"pinyin": "yùn", "meaning": "运动；运输"},
    "动": {"pinyin": "dòng", "meaning": "运动；活动"},
    
    # 更多游戏词汇
    "玩": {"pinyin": "wán", "meaning": "玩耍；游戏"},
    "耍": {"pinyin": "shuǎ", "meaning": "玩耍；耍弄"},
    "戏": {"pinyin": "xì", "meaning": "游戏；戏剧"},
    "乐": {"pinyin": "lè", "meaning": "娱乐；快乐"},
    "娱": {"pinyin": "yú", "meaning": "娱乐；娱乐"},
    "趣": {"pinyin": "qù", "meaning": "有趣；兴趣"},
    "味": {"pinyin": "wèi", "meaning": "趣味；味道"},
    "兴": {"pinyin": "xìng", "meaning": "兴趣；高兴"},
    "致": {"pinyin": "zhì", "meaning": "兴致；致意"},
    "劲": {"pinyin": "jìn", "meaning": "干劲；力劲"},
    
    # 更多购物词汇
    "店": {"pinyin": "diàn", "meaning": "商店；店铺"},
    "铺": {"pinyin": "pù", "meaning": "店铺；铺子"},
    "摊": {"pinyin": "tān", "meaning": "摊位；地摊"},
    "柜": {"pinyin": "guì", "meaning": "柜台；柜子"},
    "台": {"pinyin": "tái", "meaning": "柜台；舞台"},
    "货": {"pinyin": "huò", "meaning": "货物；商品"},
    "品": {"pinyin": "pǐn", "meaning": "商品；品质"},
    "物": {"pinyin": "wù", "meaning": "物品；事物"},
    "件": {"pinyin": "jiàn", "meaning": "物件；一件"},
    "样": {"pinyin": "yàng", "meaning": "样品；样子"},
    
    # 更多交通工具
    "汽": {"pinyin": "qì", "meaning": "汽车；汽油"},
    "油": {"pinyin": "yóu", "meaning": "汽油；食用油"},
    "摩": {"pinyin": "mó", "meaning": "摩托；摩擦"},
    "托": {"pinyin": "tuō", "meaning": "摩托；托付"},
    "单": {"pinyin": "dān", "meaning": "单车；单独"},
    "双": {"pinyin": "shuāng", "meaning": "双人；一双"},
    "轮": {"pinyin": "lún", "meaning": "车轮；轮船"},
    "胎": {"pinyin": "tāi", "meaning": "轮胎；胎儿"},
    "座": {"pinyin": "zuò", "meaning": "座位；座椅"},
    "位": {"pinyin": "wèi", "meaning": "座位；位置"},
    
    # 更多建筑词汇
    "房": {"pinyin": "fáng", "meaning": "房子；房间"},
    "屋": {"pinyin": "wū", "meaning": "房屋；屋子"},
    "室": {"pinyin": "shì", "meaning": "房室；教室"},
    "厅": {"pinyin": "tīng", "meaning": "客厅；大厅"},
    "堂": {"pinyin": "táng", "meaning": "礼堂；课堂"},
    "廊": {"pinyin": "láng", "meaning": "走廊；长廊"},
    "道": {"pinyin": "dào", "meaning": "走道；道路"},
    "径": {"pinyin": "jìng", "meaning": "小径；路径"},
    "巷": {"pinyin": "xiàng", "meaning": "小巷；巷子"},
    "弄": {"pinyin": "lòng", "meaning": "弄堂；小巷"},
    
    # 更多自然现象
    "雷": {"pinyin": "léi", "meaning": "雷声；打雷"},
    "电": {"pinyin": "diàn", "meaning": "闪电；电力"},
    "闪": {"pinyin": "shǎn", "meaning": "闪电；闪亮"},
    "雹": {"pinyin": "báo", "meaning": "冰雹；雹子"},
    "霞": {"pinyin": "xiá", "meaning": "晚霞；朝霞"},
    "虹": {"pinyin": "hóng", "meaning": "彩虹；虹桥"},
    "雾": {"pinyin": "wù", "meaning": "雾气；迷雾"},
    "霜": {"pinyin": "shuāng", "meaning": "霜冻；白霜"},
    "露": {"pinyin": "lù", "meaning": "露水；露珠"},
    "珠": {"pinyin": "zhū", "meaning": "珠子；露珠"},
    
    # 更多水果词汇
    "果": {"pinyin": "guǒ", "meaning": "水果；果实"},
    "苹": {"pinyin": "píng", "meaning": "苹果；苹果"},
    "梨": {"pinyin": "lí", "meaning": "梨子；梨树"},
    "桃": {"pinyin": "táo", "meaning": "桃子；桃花"},
    "杏": {"pinyin": "xìng", "meaning": "杏子；杏花"},
    "李": {"pinyin": "lǐ", "meaning": "李子；桃李"},
    "枣": {"pinyin": "zǎo", "meaning": "枣子；红枣"},
    "柿": {"pinyin": "shì", "meaning": "柿子；柿树"},
    "橘": {"pinyin": "jú", "meaning": "橘子；橘色"},
    "橙": {"pinyin": "chéng", "meaning": "橙子；橙色"},
}

def batch_update_characters_12():
    """第十二批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_12_CHARACTERS.items():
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
        
        conn.close()
        
    except Exception as e:
        print(f"更新失败: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("开始第十二批批量更新一级汉字数据...")
    success = batch_update_characters_12()
    if success:
        print("第十二批批量更新完成！")
    else:
        print("第十二批批量更新失败！")
