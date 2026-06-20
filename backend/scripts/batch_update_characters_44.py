#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第四十四批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第四十四批常用汉字数据
BATCH_44_CHARACTERS = {
    # 继续补充常用汉字
    "善": {"pinyin": "shàn", "meaning": "善良；善于"},
    "喇": {"pinyin": "lǎ", "meaning": "喇叭；喇嘛"},
    "喈": {"pinyin": "jiē", "meaning": "喈喈；鸟鸣"},
    "喉": {"pinyin": "hóu", "meaning": "喉咙；咽喉"},
    "喊": {"pinyin": "hǎn", "meaning": "喊叫；呼喊"},
    "喋": {"pinyin": "dié", "meaning": "喋喋；多话"},
    "喌": {"pinyin": "zhōu", "meaning": "喌喌；州声"},
    "喍": {"pinyin": "chái", "meaning": "喍喍；柴声"},
    "喎": {"pinyin": "wāi", "meaning": "喎喎；歪声"},
    "喏": {"pinyin": "nuò", "meaning": "喏喏；诺声"},
    
    # 更多声音类汉字
    "喐": {"pinyin": "hū", "meaning": "喐喐；呼声"},
    "喑": {"pinyin": "yīn", "meaning": "喑哑；失声"},
    "喒": {"pinyin": "zán", "meaning": "喒们；咱们"},
    "喓": {"pinyin": "yāo", "meaning": "喓喓；妖声"},
    "喔": {"pinyin": "wō", "meaning": "喔喔；鸡叫"},
    "喕": {"pinyin": "miàn", "meaning": "喕喕；面声"},
    "喖": {"pinyin": "hū", "meaning": "喖喖；呼声"},
    "喗": {"pinyin": "yún", "meaning": "喗喗；云声"},
    "喘": {"pinyin": "chuǎn", "meaning": "喘气；气喘"},
    "喙": {"pinyin": "huì", "meaning": "喙嘴；鸟嘴"},
    
    # 更多鸟类汉字
    "喚": {"pinyin": "huàn", "meaning": "喚醒；呼唤"},
    "喛": {"pinyin": "huàn", "meaning": "喛喛；唤声"},
    "喜": {"pinyin": "xǐ", "meaning": "喜欢；欢喜"},
    "喝": {"pinyin": "hē", "meaning": "喝水；饮用"},
    "喞": {"pinyin": "jī", "meaning": "喞喞；机声"},
    "喟": {"pinyin": "kuì", "meaning": "喟叹；叹息"},
    "喠": {"pinyin": "zhōng", "meaning": "喠喠；中声"},
    "喡": {"pinyin": "wéi", "meaning": "喡喡；围声"},
    "喢": {"pinyin": "shà", "meaning": "喢喢；杀声"},
    "喣": {"pinyin": "xū", "meaning": "喣喣；嘘声"},
    
    # 更多饮用类汉字
    "喤": {"pinyin": "huáng", "meaning": "喤喤；黄声"},
    "喥": {"pinyin": "duó", "meaning": "喥喥；夺声"},
    "喦": {"pinyin": "yán", "meaning": "喦喦；岩声"},
    "喧": {"pinyin": "xuān", "meaning": "喧哗；喧闹"},
    "喨": {"pinyin": "liàng", "meaning": "喨喨；亮声"},
    "喩": {"pinyin": "yù", "meaning": "喩示；比喻"},
    "喪": {"pinyin": "sāng", "meaning": "喪失；丧事"},
    "喫": {"pinyin": "chī", "meaning": "喫茶；吃茶"},
    "喬": {"pinyin": "qiáo", "meaning": "喬木；乔木"},
    "喭": {"pinyin": "yàn", "meaning": "喭喭；雁声"},
    
    # 更多比喻类汉字
    "單": {"pinyin": "dān", "meaning": "單独；单独"},
    "喯": {"pinyin": "pēn", "meaning": "喯喯；喷声"},
    "喰": {"pinyin": "cān", "meaning": "喰食；餐食"},
    "喱": {"pinyin": "lī", "meaning": "喱喱；哩声"},
    "喲": {"pinyin": "yō", "meaning": "喲呵；感叹"},
    "喳": {"pinyin": "zhā", "meaning": "喳喳；鸟叫"},
    "喴": {"pinyin": "wēi", "meaning": "喴喴；威声"},
    "喵": {"pinyin": "miāo", "meaning": "喵喵；猫叫"},
    "営": {"pinyin": "yíng", "meaning": "営业；营业"},
    "喷": {"pinyin": "pēn", "meaning": "喷射；喷发"},
    
    # 更多营业类汉字
    "喸": {"pinyin": "bù", "meaning": "喸喸；不声"},
    "喹": {"pinyin": "kuí", "meaning": "喹喹；奎声"},
    "喺": {"pinyin": "xì", "meaning": "喺喺；系声"},
    "喻": {"pinyin": "yù", "meaning": "喻示；比喻"},
    "喼": {"pinyin": "jié", "meaning": "喼喼；结声"},
    "喽": {"pinyin": "lóu", "meaning": "喽啰；小兵"},
    "喾": {"pinyin": "kù", "meaning": "喾喾；酷声"},
    "喿": {"pinyin": "zào", "meaning": "喿喿；躁声"},
    "嗀": {"pinyin": "hù", "meaning": "嗀嗀；护声"},
    "嗁": {"pinyin": "tí", "meaning": "嗁嗁；啼声"},
    
    # 更多小兵类汉字
    "嗂": {"pinyin": "yáo", "meaning": "嗂嗂；摇声"},
    "嗃": {"pinyin": "hè", "meaning": "嗃嗃；喝声"},
    "嗄": {"pinyin": "shà", "meaning": "嗄嗄；沙声"},
    "嗅": {"pinyin": "xiù", "meaning": "嗅觉；闻嗅"},
    "嗆": {"pinyin": "qiàng", "meaning": "嗆水；呛水"},
    "嗇": {"pinyin": "sè", "meaning": "嗇吝；吝啬"},
    "嗈": {"pinyin": "yōng", "meaning": "嗈嗈；拥声"},
    "嗉": {"pinyin": "sù", "meaning": "嗉嗉；速声"},
    "嗊": {"pinyin": "gōng", "meaning": "嗊嗊；公声"},
    "嗋": {"pinyin": "xiè", "meaning": "嗋嗋；谢声"},
    
    # 更多嗅觉类汉字
    "嗌": {"pinyin": "ài", "meaning": "嗌嗌；爱声"},
    "嗍": {"pinyin": "suō", "meaning": "嗍嗍；缩声"},
    "嗎": {"pinyin": "ma", "meaning": "嗎？；疑问"},
    "嗏": {"pinyin": "chā", "meaning": "嗏嗏；茶声"},
    "嗐": {"pinyin": "hài", "meaning": "嗐嗐；害声"},
    "嗑": {"pinyin": "kē", "meaning": "嗑瓜子；磕"},
    "嗒": {"pinyin": "dā", "meaning": "嗒嗒；马蹄"},
    "嗓": {"pinyin": "sǎng", "meaning": "嗓子；嗓音"},
    "嗔": {"pinyin": "chēn", "meaning": "嗔怒；愤怒"},
    "嗕": {"pinyin": "rù", "meaning": "嗕嗕；入声"},
    
    # 更多疑问类汉字
    "嗖": {"pinyin": "sōu", "meaning": "嗖嗖；风声"},
    "嗗": {"pinyin": "lù", "meaning": "嗗嗗；录声"},
    "嗘": {"pinyin": "hū", "meaning": "嗘嗘；呼声"},
    "嗙": {"pinyin": "bāng", "meaning": "嗙嗙；帮声"},
    "嗚": {"pinyin": "wū", "meaning": "嗚咽；呜咽"},
    "嗛": {"pinyin": "qiàn", "meaning": "嗛嗛；欠声"},
    "嗜": {"pinyin": "shì", "meaning": "嗜好；爱好"},
    "嗝": {"pinyin": "gé", "meaning": "嗝气；打嗝"},
    "嗞": {"pinyin": "zī", "meaning": "嗞嗞；滋声"},
    "嗟": {"pinyin": "jiē", "meaning": "嗟叹；叹息"},
    
    # 更多爱好类汉字
    "嗠": {"pinyin": "jiē", "meaning": "嗠嗠；接声"},
    "嗡": {"pinyin": "wēng", "meaning": "嗡嗡；蜂鸣"},
    "嗢": {"pinyin": "wà", "meaning": "嗢嗢；挖声"},
    "嗣": {"pinyin": "sì", "meaning": "嗣子；继嗣"},
    "嗤": {"pinyin": "chī", "meaning": "嗤笑；讥笑"},
    "嗥": {"pinyin": "háo", "meaning": "嗥叫；狼嗥"},
    "嗦": {"pinyin": "suō", "meaning": "嗦嗦；啰嗦"},
    "嗧": {"pinyin": "jiā", "meaning": "嗧嗧；家声"},
    "嗨": {"pinyin": "hāi", "meaning": "嗨呀；感叹"},
    "嗩": {"pinyin": "suǒ", "meaning": "嗩呐；唢呐"},
    
    # 更多继嗣类汉字
    "嗪": {"pinyin": "qín", "meaning": "嗪嗪；琴声"},
    "嗫": {"pinyin": "niè", "meaning": "嗫嚅；吞吐"},
    "嗬": {"pinyin": "hē", "meaning": "嗬嗬；喝声"},
    "嗭": {"pinyin": "chì", "meaning": "嗭嗭；赤声"},
    "嗮": {"pinyin": "shài", "meaning": "嗮嗮；晒声"},
    "嗯": {"pinyin": "ēn", "meaning": "嗯嗯；应声"},
    "嗰": {"pinyin": "gè", "meaning": "嗰嗰；个声"},
    "嗱": {"pinyin": "ná", "meaning": "嗱嗱；拿声"},
    "嗲": {"pinyin": "diǎ", "meaning": "嗲嗲；撒娇"},
    "嗳": {"pinyin": "ài", "meaning": "嗳气；叹气"},
    
    # 更多吞吐类汉字
    "嗴": {"pinyin": "qiàn", "meaning": "嗴嗴；欠声"},
    "嗵": {"pinyin": "tōng", "meaning": "嗵嗵；通声"},
    "嗶": {"pinyin": "bì", "meaning": "嗶嗶；哔声"},
    "嗷": {"pinyin": "áo", "meaning": "嗷嗷；嚎叫"},
    "嗸": {"pinyin": "ā", "meaning": "嗸嗸；啊声"},
    "嗹": {"pinyin": "lián", "meaning": "嗹嗹；连声"},
    "嗺": {"pinyin": "lái", "meaning": "嗺嗺；来声"},
    "嗻": {"pinyin": "zhè", "meaning": "嗻嗻；这声"},
    "嗼": {"pinyin": "mò", "meaning": "嗼嗼；默声"},
    "嗽": {"pinyin": "sòu", "meaning": "嗽咳；咳嗽"},
    
    # 更多撒娇类汉字
    "嗾": {"pinyin": "sǒu", "meaning": "嗾使；唆使"},
    "嗿": {"pinyin": "tān", "meaning": "嗿嗿；贪声"},
    "嘀": {"pinyin": "dī", "meaning": "嘀咕；嘀嗒"},
    "嘁": {"pinyin": "qī", "meaning": "嘁嘁；七声"},
    "嘂": {"pinyin": "jiào", "meaning": "嘂嘂；叫声"},
    "嘃": {"pinyin": "tà", "meaning": "嘃嘃；踏声"},
    "嘄": {"pinyin": "jiāo", "meaning": "嘄嘄；交声"},
    "嘅": {"pinyin": "gài", "meaning": "嘅嘅；概声"},
    "嘆": {"pinyin": "tàn", "meaning": "嘆息；叹息"},
    "嘇": {"pinyin": "sāi", "meaning": "嘇嘇；塞声"},
    
    # 更多咳嗽类汉字
    "嘈": {"pinyin": "cáo", "meaning": "嘈杂；吵闹"},
    "嘉": {"pinyin": "jiā", "meaning": "嘉奖；美好"},
    "嘊": {"pinyin": "ài", "meaning": "嘊嘊；爱声"},
    "嘋": {"pinyin": "jiào", "meaning": "嘋嘋；教声"},
    "嘌": {"pinyin": "piào", "meaning": "嘌呤；化学"},
    "嘍": {"pinyin": "lóu", "meaning": "嘍啰；喽啰"},
    "嘎": {"pinyin": "gā", "meaning": "嘎嘎；鸭叫"},
    "嘏": {"pinyin": "gǔ", "meaning": "嘏嘏；古声"},
    "嘐": {"pinyin": "xiāo", "meaning": "嘐嘐；消声"},
    "嘑": {"pinyin": "hū", "meaning": "嘑嘑；呼声"},
}

def batch_update_characters_44():
    """第四十四批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_44_CHARACTERS.items():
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
    print("开始第四十四批批量更新一级汉字数据...")
    success = batch_update_characters_44()
    if success:
        print("第四十四批批量更新完成！")
    else:
        print("第四十四批批量更新失败！")
