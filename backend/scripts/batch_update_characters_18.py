#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十八批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十八批常用汉字数据
BATCH_18_CHARACTERS = {
    # 更多基础汉字
    "乐": {"pinyin": "lè", "meaning": "快乐；音乐"},
    "悲": {"pinyin": "bēi", "meaning": "悲伤；悲哀"},
    "伤": {"pinyin": "shāng", "meaning": "悲伤；受伤"},
    "哀": {"pinyin": "āi", "meaning": "悲哀；哀愁"},
    "愁": {"pinyin": "chóu", "meaning": "哀愁；发愁"},
    "忧": {"pinyin": "yōu", "meaning": "忧愁；担忧"},
    "虑": {"pinyin": "lǜ", "meaning": "忧虑；考虑"},
    "恼": {"pinyin": "nǎo", "meaning": "烦恼；恼怒"},
    "怒": {"pinyin": "nù", "meaning": "恼怒；愤怒"},
    "愤": {"pinyin": "fèn", "meaning": "愤怒；愤慨"},
    
    # 更多情感词汇
    "慨": {"pinyin": "kǎi", "meaning": "愤慨；感慨"},
    "感": {"pinyin": "gǎn", "meaning": "感慨；感情"},
    "激": {"pinyin": "jī", "meaning": "激动；激励"},
    "动": {"pinyin": "dòng", "meaning": "激动；运动"},
    "静": {"pinyin": "jìng", "meaning": "安静；平静"},
    "宁": {"pinyin": "níng", "meaning": "安宁；宁静"},
    "和": {"pinyin": "hé", "meaning": "和谐；和平"},
    "谐": {"pinyin": "xié", "meaning": "和谐；谐音"},
    "音": {"pinyin": "yīn", "meaning": "谐音；声音"},
    "声": {"pinyin": "shēng", "meaning": "声音；声响"},
    
    # 更多声音词汇
    "响": {"pinyin": "xiǎng", "meaning": "声响；响亮"},
    "亮": {"pinyin": "liàng", "meaning": "响亮；明亮"},
    "暗": {"pinyin": "àn", "meaning": "明暗；黑暗"},
    "黑": {"pinyin": "hēi", "meaning": "黑暗；黑色"},
    "白": {"pinyin": "bái", "meaning": "黑白；白色"},
    "灰": {"pinyin": "huī", "meaning": "灰色；灰尘"},
    "尘": {"pinyin": "chén", "meaning": "灰尘；尘土"},
    "土": {"pinyin": "tǔ", "meaning": "尘土；土地"},
    "泥": {"pinyin": "ní", "meaning": "泥土；泥巴"},
    "巴": {"pinyin": "bā", "meaning": "泥巴；巴掌"},
    
    # 更多物质词汇
    "掌": {"pinyin": "zhǎng", "meaning": "巴掌；手掌"},
    "拳": {"pinyin": "quán", "meaning": "拳头；太极拳"},
    "头": {"pinyin": "tóu", "meaning": "拳头；头部"},
    "脑": {"pinyin": "nǎo", "meaning": "头脑；大脑"},
    "袋": {"pinyin": "dài", "meaning": "脑袋；口袋"},
    "口": {"pinyin": "kǒu", "meaning": "口袋；嘴巴"},
    "嘴": {"pinyin": "zuǐ", "meaning": "嘴巴；嘴唇"},
    "唇": {"pinyin": "chún", "meaning": "嘴唇；唇膏"},
    "膏": {"pinyin": "gāo", "meaning": "唇膏；药膏"},
    "药": {"pinyin": "yào", "meaning": "药膏；药物"},
    
    # 更多医疗词汇
    "物": {"pinyin": "wù", "meaning": "药物；事物"},
    "病": {"pinyin": "bìng", "meaning": "生病；疾病"},
    "疾": {"pinyin": "jí", "meaning": "疾病；急速"},
    "症": {"pinyin": "zhèng", "meaning": "症状；病症"},
    "状": {"pinyin": "zhuàng", "meaning": "症状；状态"},
    "康": {"pinyin": "kāng", "meaning": "健康；安康"},
    "复": {"pinyin": "fù", "meaning": "康复；重复"},
    "愈": {"pinyin": "yù", "meaning": "愈合；痊愈"},
    "痊": {"pinyin": "quán", "meaning": "痊愈；完全"},
    "全": {"pinyin": "quán", "meaning": "完全；全部"},
    
    # 更多完整词汇
    "整": {"pinyin": "zhěng", "meaning": "完整；整理"},
    "理": {"pinyin": "lǐ", "meaning": "整理；道理"},
    "齐": {"pinyin": "qí", "meaning": "整齐；齐全"},
    "乱": {"pinyin": "luàn", "meaning": "杂乱；混乱"},
    "序": {"pinyin": "xù", "meaning": "秩序；顺序"},
    "列": {"pinyin": "liè", "meaning": "排列；列车"},
    "队": {"pinyin": "duì", "meaning": "排队；队伍"},
    "伍": {"pinyin": "wǔ", "meaning": "队伍；五"},
    "群": {"pinyin": "qún", "meaning": "群体；一群"},
    "体": {"pinyin": "tǐ", "meaning": "群体；身体"},
    
    # 更多身体词汇
    "身": {"pinyin": "shēn", "meaning": "身体；身高"},
    "高": {"pinyin": "gāo", "meaning": "身高；高大"},
    "矮": {"pinyin": "ǎi", "meaning": "高矮；矮小"},
    "胖": {"pinyin": "pàng", "meaning": "胖瘦；肥胖"},
    "瘦": {"pinyin": "shòu", "meaning": "胖瘦；瘦弱"},
    "肥": {"pinyin": "féi", "meaning": "肥胖；肥料"},
    "料": {"pinyin": "liào", "meaning": "肥料；材料"},
    "材": {"pinyin": "cái", "meaning": "材料；木材"},
    "木": {"pinyin": "mù", "meaning": "木材；树木"},
    "竹": {"pinyin": "zhú", "meaning": "竹子；竹林"},
    
    # 更多植物词汇
    "林": {"pinyin": "lín", "meaning": "竹林；森林"},
    "森": {"pinyin": "sēn", "meaning": "森林；森严"},
    "严": {"pinyin": "yán", "meaning": "森严；严格"},
    "格": {"pinyin": "gé", "meaning": "严格；格子"},
    "松": {"pinyin": "sōng", "meaning": "松树；轻松"},
    "柏": {"pinyin": "bǎi", "meaning": "柏树；松柏"},
    "杨": {"pinyin": "yáng", "meaning": "杨树；白杨"},
    "柳": {"pinyin": "liǔ", "meaning": "柳树；柳条"},
    "条": {"pinyin": "tiáo", "meaning": "柳条；条件"},
    "件": {"pinyin": "jiàn", "meaning": "条件；物件"},
    
    # 更多条件词汇
    "环": {"pinyin": "huán", "meaning": "环境；环绕"},
    "境": {"pinyin": "jìng", "meaning": "环境；境界"},
    "界": {"pinyin": "jiè", "meaning": "境界；世界"},
    "世": {"pinyin": "shì", "meaning": "世界；世纪"},
    "纪": {"pinyin": "jì", "meaning": "世纪；纪律"},
    "元": {"pinyin": "yuán", "meaning": "公元；元素"},
    "素": {"pinyin": "sù", "meaning": "元素；素质"},
    "质": {"pinyin": "zhì", "meaning": "素质；物质"},
    "量": {"pinyin": "liàng", "meaning": "质量；数量"},
    "级": {"pinyin": "jí", "meaning": "等级；年级"},
    
    # 更多等级词汇
    "等": {"pinyin": "děng", "meaning": "等级；等待"},
    "次": {"pinyin": "cì", "meaning": "等次；次数"},
    "数": {"pinyin": "shù", "meaning": "次数；数学"},
    "回": {"pinyin": "huí", "meaning": "回数；回来"},
    "遍": {"pinyin": "biàn", "meaning": "一遍；遍地"},
    "趟": {"pinyin": "tàng", "meaning": "一趟；趟水"},
    "番": {"pinyin": "fān", "meaning": "一番；番茄"},
    "茄": {"pinyin": "qié", "meaning": "番茄；茄子"},
    "瓜": {"pinyin": "guā", "meaning": "瓜果；西瓜"},
    "果": {"pinyin": "guǒ", "meaning": "瓜果；水果"},
    
    # 更多水果词汇
    "桔": {"pinyin": "jú", "meaning": "桔子；橘子"},
    "橘": {"pinyin": "jú", "meaning": "橘子；橘色"},
    "柚": {"pinyin": "yòu", "meaning": "柚子；文旦"},
    "檬": {"pinyin": "méng", "meaning": "柠檬；檬果"},
    "柠": {"pinyin": "níng", "meaning": "柠檬；柠檬"},
    "葡": {"pinyin": "pú", "meaning": "葡萄；葡萄"},
    "萄": {"pinyin": "táo", "meaning": "葡萄；萄子"},
    "莓": {"pinyin": "méi", "meaning": "草莓；莓果"},
    "草": {"pinyin": "cǎo", "meaning": "草莓；小草"},
    "花": {"pinyin": "huā", "meaning": "花草；花朵"},
    
    # 更多花卉词汇
    "朵": {"pinyin": "duǒ", "meaning": "花朵；一朵"},
    "瓣": {"pinyin": "bàn", "meaning": "花瓣；瓣膜"},
    "膜": {"pinyin": "mó", "meaning": "瓣膜；薄膜"},
    "蕊": {"pinyin": "ruǐ", "meaning": "花蕊；蕊心"},
    "心": {"pinyin": "xīn", "meaning": "蕊心；心脏"},
    "脏": {"pinyin": "zàng", "meaning": "心脏；脏器"},
    "器": {"pinyin": "qì", "meaning": "脏器；器官"},
    "官": {"pinyin": "guān", "meaning": "器官；官员"},
    "员": {"pinyin": "yuán", "meaning": "官员；成员"},
    "成": {"pinyin": "chéng", "meaning": "成员；成功"},
    
    # 更多成就词汇
    "就": {"pinyin": "jiù", "meaning": "成就；就是"},
    "绩": {"pinyin": "jì", "meaning": "成绩；业绩"},
    "业": {"pinyin": "yè", "meaning": "业绩；事业"},
    "果": {"pinyin": "guǒ", "meaning": "成果；果实"},
    "效": {"pinyin": "xiào", "meaning": "成效；效果"},
    "益": {"pinyin": "yì", "meaning": "效益；利益"},
    "利": {"pinyin": "lì", "meaning": "利益；有利"},
    "害": {"pinyin": "hài", "meaning": "利害；害怕"},
    "怕": {"pinyin": "pà", "meaning": "害怕；可怕"},
    "恐": {"pinyin": "kǒng", "meaning": "恐怕；恐惧"},
    
    # 更多恐惧词汇
    "惧": {"pinyin": "jù", "meaning": "恐惧；畏惧"},
    "畏": {"pinyin": "wèi", "meaning": "畏惧；敬畏"},
    "敬": {"pinyin": "jìng", "meaning": "敬畏；尊敬"},
    "崇": {"pinyin": "chóng", "meaning": "崇敬；崇拜"},
    "拜": {"pinyin": "bài", "meaning": "崇拜；拜访"},
    "访": {"pinyin": "fǎng", "meaning": "拜访；访问"},
    "问": {"pinyin": "wèn", "meaning": "访问；问题"},
    "答": {"pinyin": "dá", "meaning": "回答；答案"},
    "案": {"pinyin": "àn", "meaning": "答案；方案"},
    "方": {"pinyin": "fāng", "meaning": "方案；方向"},
}

def batch_update_characters_18():
    """第十八批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_18_CHARACTERS.items():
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
    print("开始第十八批批量更新一级汉字数据...")
    success = batch_update_characters_18()
    if success:
        print("第十八批批量更新完成！")
    else:
        print("第十八批批量更新失败！")
