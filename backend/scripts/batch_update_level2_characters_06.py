#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第六批批量补充二级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第六批二级汉字数据（常用汉字）
BATCH_L2_06_CHARACTERS = {
    # 常用二级汉字
    "儒": {"pinyin": "rú", "meaning": "儒家；儒生"},
    "邀": {"pinyin": "yāo", "meaning": "邀请；邀约"},
    "衡": {"pinyin": "héng", "meaning": "衡量；平衡"},
    "雕": {"pinyin": "diāo", "meaning": "雕刻；雕塑"},
    "鲸": {"pinyin": "jīng", "meaning": "鲸鱼；海洋"},
    "磨": {"pinyin": "mó", "meaning": "磨练；磨损"},
    "瘾": {"pinyin": "yǐn", "meaning": "瘾君子；上瘾"},
    "瘸": {"pinyin": "qué", "meaning": "瘸腿；跛脚"},
    "凝": {"pinyin": "níng", "meaning": "凝固；凝聚"},
    "辨": {"pinyin": "biàn", "meaning": "辨别；识别"},
    "辩": {"pinyin": "biàn", "meaning": "辩论；争辩"},
    "燃": {"pinyin": "rán", "meaning": "燃烧；点燃"},
    "濒": {"pinyin": "bīn", "meaning": "濒临；接近"},
    "澡": {"pinyin": "zǎo", "meaning": "洗澡；沐浴"},
    "激": {"pinyin": "jī", "meaning": "激动；激励"},
    "懒": {"pinyin": "lǎn", "meaning": "懒惰；偷懒"},
    "憾": {"pinyin": "hàn", "meaning": "遗憾；憾事"},
    "懈": {"pinyin": "xiè", "meaning": "懈怠；松懈"},
    "窿": {"pinyin": "lóng", "meaning": "窟窿；洞穴"},
    "壁": {"pinyin": "bì", "meaning": "墙壁；峭壁"},
    "避": {"pinyin": "bì", "meaning": "避免；躲避"},
    "缰": {"pinyin": "jiāng", "meaning": "缰绳；马缰"},
    "缴": {"pinyin": "jiǎo", "meaning": "缴费；上缴"},
    "戴": {"pinyin": "dài", "meaning": "戴帽；佩戴"},
    "藉": {"pinyin": "jiè", "meaning": "藉口；借助"},
    "鞠": {"pinyin": "jū", "meaning": "鞠躬；弯腰"},
    "藏": {"pinyin": "cáng", "meaning": "藏匿；收藏"},
    "藐": {"pinyin": "miǎo", "meaning": "藐视；轻视"},
    "檬": {"pinyin": "méng", "meaning": "柠檬；果实"},
    "檐": {"pinyin": "yán", "meaning": "屋檐；房檐"},
    "檀": {"pinyin": "tán", "meaning": "檀香；檀木"},
    "礁": {"pinyin": "jiāo", "meaning": "礁石；暗礁"},
    "磷": {"pinyin": "lín", "meaning": "磷火；化学元素"},
    "霜": {"pinyin": "shuāng", "meaning": "霜冻；白霜"},
    "霞": {"pinyin": "xiá", "meaning": "晚霞；彩霞"},
    "瞭": {"pinyin": "liào", "meaning": "瞭望；了望"},
    "瞧": {"pinyin": "qiáo", "meaning": "瞧见；看"},
    "瞬": {"pinyin": "shùn", "meaning": "瞬间；刹那"},
    "瞳": {"pinyin": "tóng", "meaning": "瞳孔；眼珠"},
    "瞩": {"pinyin": "zhǔ", "meaning": "瞩目；注视"},
    "瞪": {"pinyin": "dèng", "meaning": "瞪眼；怒视"},
    "曙": {"pinyin": "shǔ", "meaning": "曙光；黎明"},
    "蹋": {"pinyin": "tà", "meaning": "蹋实；踏实"},
    "蹈": {"pinyin": "dǎo", "meaning": "蹈海；舞蹈"},
    "螺": {"pinyin": "luó", "meaning": "螺丝；海螺"},
    "蟋": {"pinyin": "xī", "meaning": "蟋蟀；昆虫"},
    "蟀": {"pinyin": "shuài", "meaning": "蟋蟀；昆虫"},
    "赡": {"pinyin": "shàn", "meaning": "赡养；供养"},
    "穗": {"pinyin": "suì", "meaning": "穗子；麦穗"},
    "簧": {"pinyin": "huáng", "meaning": "簧片；弹簧"},
    "繁": {"pinyin": "fán", "meaning": "繁荣；繁多"},
    "徽": {"pinyin": "huī", "meaning": "徽章；安徽"},
    "爵": {"pinyin": "jué", "meaning": "爵位；爵士"},
    "朦": {"pinyin": "méng", "meaning": "朦胧；模糊"},
    "鳄": {"pinyin": "è", "meaning": "鳄鱼；爬行"},
    "癌": {"pinyin": "ái", "meaning": "癌症；恶性"},
    "辫": {"pinyin": "biàn", "meaning": "辫子；发辫"},
    "赢": {"pinyin": "yíng", "meaning": "赢得；获胜"},
    "燥": {"pinyin": "zào", "meaning": "燥热；干燥"},
    "懦": {"pinyin": "nuò", "meaning": "懦弱；胆小"},
    "豁": {"pinyin": "huò", "meaning": "豁达；开朗"},
    "翼": {"pinyin": "yì", "meaning": "翼翅；机翼"},
    "骤": {"pinyin": "zhòu", "meaning": "骤然；突然"},
    "藕": {"pinyin": "ǒu", "meaning": "莲藕；根茎"},
    "鞭": {"pinyin": "biān", "meaning": "鞭子；鞭打"},
    "藤": {"pinyin": "téng", "meaning": "藤蔓；葡萄藤"},
    "覆": {"pinyin": "fù", "meaning": "覆盖；倾覆"},
    "瞻": {"pinyin": "zhān", "meaning": "瞻仰；仰望"},
    "蹦": {"pinyin": "bèng", "meaning": "蹦跳；跳跃"},
    "镰": {"pinyin": "lián", "meaning": "镰刀；农具"},
    "翻": {"pinyin": "fān", "meaning": "翻转；翻译"},
    "鳍": {"pinyin": "qí", "meaning": "鱼鳍；游泳"},
    "鹰": {"pinyin": "yīng", "meaning": "老鹰；猛禽"},
    "瀑": {"pinyin": "pù", "meaning": "瀑布；飞瀑"},
    "襟": {"pinyin": "jīn", "meaning": "襟怀；胸襟"},
    "璧": {"pinyin": "bì", "meaning": "璧玉；完璧"},
    "戳": {"pinyin": "chuō", "meaning": "戳穿；戳破"},
    "孽": {"pinyin": "niè", "meaning": "孽障；罪孽"},
    "警": {"pinyin": "jǐng", "meaning": "警察；警告"},
    "蘑": {"pinyin": "mó", "meaning": "蘑菇；菌类"},
    "藻": {"pinyin": "zǎo", "meaning": "海藻；水藻"},
    "攀": {"pinyin": "pān", "meaning": "攀登；攀爬"},
    "曝": {"pinyin": "pù", "meaning": "曝光；暴露"},
    "蹲": {"pinyin": "dūn", "meaning": "蹲下；蹲坐"},
    "蹭": {"pinyin": "cèng", "meaning": "蹭破；摩擦"},
    "蹬": {"pinyin": "dēng", "meaning": "蹬车；踩踏"},
    "巅": {"pinyin": "diān", "meaning": "巅峰；山顶"},
    "蟹": {"pinyin": "xiè", "meaning": "螃蟹；甲壳"},
    "颤": {"pinyin": "chàn", "meaning": "颤抖；震颤"},
    "靡": {"pinyin": "mí", "meaning": "靡费；奢靡"},
    "癣": {"pinyin": "xuǎn", "meaning": "癣疾；皮肤病"},
    "瓣": {"pinyin": "bàn", "meaning": "花瓣；豆瓣"},
    "羹": {"pinyin": "gēng", "meaning": "羹汤；肉羹"},
    "鳖": {"pinyin": "biē", "meaning": "甲鱼；鳖类"},
    "爆": {"pinyin": "bào", "meaning": "爆炸；爆发"},
    "疆": {"pinyin": "jiāng", "meaning": "疆域；边疆"},
    "鬓": {"pinyin": "bìn", "meaning": "鬓角；鬓发"},
    "壤": {"pinyin": "rǎng", "meaning": "土壤；沃壤"},
    "馨": {"pinyin": "xīn", "meaning": "馨香；温馨"},
    "耀": {"pinyin": "yào", "meaning": "耀眼；光耀"},
    "躁": {"pinyin": "zào", "meaning": "躁动；急躁"},
    "蠕": {"pinyin": "rú", "meaning": "蠕动；蠕虫"},
    "巍": {"pinyin": "wēi", "meaning": "巍峨；高大"},
    "鳞": {"pinyin": "lín", "meaning": "鱼鳞；鳞片"},
    "灌": {"pinyin": "guàn", "meaning": "灌溉；灌输"},
    "譬": {"pinyin": "pì", "meaning": "譬如；比喻"},
    "蠢": {"pinyin": "chǔn", "meaning": "蠢笨；愚蠢"},
    "霸": {"pinyin": "bà", "meaning": "霸道；称霸"},
    "露": {"pinyin": "lù", "meaning": "露水；露出"},
    "霹": {"pinyin": "pī", "meaning": "霹雳；雷电"},
    "躏": {"pinyin": "lìn", "meaning": "蹂躏；践踏"},
    "黯": {"pinyin": "àn", "meaning": "黯然；暗淡"},
    "髓": {"pinyin": "suǐ", "meaning": "骨髓；精髓"},
    "赣": {"pinyin": "gàn", "meaning": "赣江；江西"},
    "镶": {"pinyin": "xiāng", "meaning": "镶嵌；镶边"},
    "瓤": {"pinyin": "ráng", "meaning": "瓤子；果肉"},
    "罐": {"pinyin": "guàn", "meaning": "罐头；水罐"},
    "矗": {"pinyin": "chù", "meaning": "矗立；高耸"},
}

def batch_update_level2_characters_06():
    """第六批批量更新二级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_L2_06_CHARACTERS.items():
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
    print("开始第六批批量更新二级汉字数据...")
    success = batch_update_level2_characters_06()
    if success:
        print("第六批二级汉字批量更新完成！")
    else:
        print("第六批二级汉字批量更新失败！")
