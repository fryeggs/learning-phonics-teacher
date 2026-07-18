#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第十批常用汉字数据
BATCH_10_CHARACTERS = {
    # 更多基础汉字
    "找": {"pinyin": "zhǎo", "meaning": "寻找；找到"},
    "寻": {"pinyin": "xún", "meaning": "寻找；寻求"},
    "求": {"pinyin": "qiú", "meaning": "寻求；要求"},
    "搜": {"pinyin": "sōu", "meaning": "搜索；搜查"},
    "索": {"pinyin": "suǒ", "meaning": "搜索；索取"},
    "查": {"pinyin": "chá", "meaning": "查找；检查"},
    "探": {"pinyin": "tàn", "meaning": "探索；探望"},
    "望": {"pinyin": "wàng", "meaning": "希望；望见"},
    "希": {"pinyin": "xī", "meaning": "希望；稀少"},
    "盼": {"pinyin": "pàn", "meaning": "盼望；期盼"},
    
    # 更多动词
    "推": {"pinyin": "tuī", "meaning": "推动；推荐"},
    "拉": {"pinyin": "lā", "meaning": "拉动；拉扯"},
    "扯": {"pinyin": "chě", "meaning": "拉扯；扯谎"},
    "拖": {"pinyin": "tuō", "meaning": "拖拉；拖延"},
    "拽": {"pinyin": "zhuài", "meaning": "拽住；拖拽"},
    "抓": {"pinyin": "zhuā", "meaning": "抓住；抓取"},
    "握": {"pinyin": "wò", "meaning": "握住；掌握"},
    "捏": {"pinyin": "niē", "meaning": "捏住；捏造"},
    "按": {"pinyin": "àn", "meaning": "按压；按照"},
    "压": {"pinyin": "yā", "meaning": "压力；压制"},
    
    # 更多形容词
    "紧": {"pinyin": "jǐn", "meaning": "紧张；紧密"},
    "松": {"pinyin": "sōng", "meaning": "松散；放松"},
    "密": {"pinyin": "mì", "meaning": "密切；秘密"},
    "疏": {"pinyin": "shū", "meaning": "疏远；稀疏"},
    "稀": {"pinyin": "xī", "meaning": "稀少；稀薄"},
    "浓": {"pinyin": "nóng", "meaning": "浓厚；浓密"},
    "厚": {"pinyin": "hòu", "meaning": "厚度；厚实"},
    "薄": {"pinyin": "báo", "meaning": "薄弱；单薄"},
    "实": {"pinyin": "shí", "meaning": "真实；实际"},
    "虚": {"pinyin": "xū", "meaning": "虚假；空虚"},
    
    # 更多情感词汇
    "怕": {"pinyin": "pà", "meaning": "害怕；恐怕"},
    "惧": {"pinyin": "jù", "meaning": "恐惧；畏惧"},
    "恐": {"pinyin": "kǒng", "meaning": "恐怖；恐惧"},
    "怖": {"pinyin": "bù", "meaning": "恐怖；可怖"},
    "勇": {"pinyin": "yǒng", "meaning": "勇敢；勇气"},
    "敢": {"pinyin": "gǎn", "meaning": "勇敢；敢于"},
    "胆": {"pinyin": "dǎn", "meaning": "胆量；胆子"},
    "怯": {"pinyin": "qiè", "meaning": "胆怯；怯懦"},
    "懦": {"pinyin": "nuò", "meaning": "懦弱；怯懦"},
    "弱": {"pinyin": "ruò", "meaning": "弱小；虚弱"},
    
    # 更多性格词汇
    "善": {"pinyin": "shàn", "meaning": "善良；善于"},
    "良": {"pinyin": "liáng", "meaning": "善良；良好"},
    "恶": {"pinyin": "è", "meaning": "恶劣；邪恶"},
    "坏": {"pinyin": "huài", "meaning": "坏人；损坏"},
    "好": {"pinyin": "hǎo", "meaning": "好人；美好"},
    "美": {"pinyin": "měi", "meaning": "美丽；美好"},
    "丑": {"pinyin": "chǒu", "meaning": "丑陋；难看"},
    "俊": {"pinyin": "jùn", "meaning": "俊美；英俊"},
    "帅": {"pinyin": "shuài", "meaning": "帅气；英俊"},
    "漂": {"pinyin": "piào", "meaning": "漂亮；漂流"},
    
    # 更多职业词汇
    "师": {"pinyin": "shī", "meaning": "老师；师傅"},
    "傅": {"pinyin": "fù", "meaning": "师傅；太傅"},
    "生": {"pinyin": "shēng", "meaning": "学生；生活"},
    "员": {"pinyin": "yuán", "meaning": "员工；成员"},
    "工": {"pinyin": "gōng", "meaning": "工人；工作"},
    "农": {"pinyin": "nóng", "meaning": "农民；农业"},
    "商": {"pinyin": "shāng", "meaning": "商人；商业"},
    "兵": {"pinyin": "bīng", "meaning": "士兵；军人"},
    "警": {"pinyin": "jǐng", "meaning": "警察；警告"},
    "医": {"pinyin": "yī", "meaning": "医生；医疗"},
    
    # 更多工具词汇
    "笔": {"pinyin": "bǐ", "meaning": "笔；写字"},
    "纸": {"pinyin": "zhǐ", "meaning": "纸张；白纸"},
    "墨": {"pinyin": "mò", "meaning": "墨水；墨汁"},
    "砚": {"pinyin": "yàn", "meaning": "砚台；墨砚"},
    "尺": {"pinyin": "chǐ", "meaning": "尺子；尺度"},
    "剪": {"pinyin": "jiǎn", "meaning": "剪刀；剪切"},
    "胶": {"pinyin": "jiāo", "meaning": "胶水；橡胶"},
    "钉": {"pinyin": "dīng", "meaning": "钉子；钉住"},
    "锤": {"pinyin": "chuí", "meaning": "锤子；敲锤"},
    "锯": {"pinyin": "jù", "meaning": "锯子；锯木"},
    
    # 更多服装词汇
    "帽": {"pinyin": "mào", "meaning": "帽子；戴帽"},
    "巾": {"pinyin": "jīn", "meaning": "毛巾；手巾"},
    "围": {"pinyin": "wéi", "meaning": "围巾；围绕"},
    "带": {"pinyin": "dài", "meaning": "腰带；携带"},
    "扣": {"pinyin": "kòu", "meaning": "纽扣；扣住"},
    "链": {"pinyin": "liàn", "meaning": "项链；链条"},
    "环": {"pinyin": "huán", "meaning": "手环；环绕"},
    "镯": {"pinyin": "zhuó", "meaning": "手镯；镯子"},
    "戒": {"pinyin": "jiè", "meaning": "戒指；戒除"},
    "指": {"pinyin": "zhǐ", "meaning": "手指；指向"},
    
    # 更多食品词汇
    "粮": {"pinyin": "liáng", "meaning": "粮食；口粮"},
    "谷": {"pinyin": "gǔ", "meaning": "谷物；山谷"},
    "豆": {"pinyin": "dòu", "meaning": "豆子；大豆"},
    "麦": {"pinyin": "mài", "meaning": "小麦；麦子"},
    "稻": {"pinyin": "dào", "meaning": "水稻；稻谷"},
    "米": {"pinyin": "mǐ", "meaning": "大米；米饭"},
    "面": {"pinyin": "miàn", "meaning": "面粉；面条"},
    "粉": {"pinyin": "fěn", "meaning": "面粉；粉末"},
    "糖": {"pinyin": "táng", "meaning": "糖果；白糖"},
    "蜜": {"pinyin": "mì", "meaning": "蜂蜜；甜蜜"},
    
    # 更多饮品词汇
    "茶": {"pinyin": "chá", "meaning": "茶叶；喝茶"},
    "咖": {"pinyin": "kā", "meaning": "咖啡；咖喱"},
    "啡": {"pinyin": "fēi", "meaning": "咖啡；啡色"},
    "酒": {"pinyin": "jiǔ", "meaning": "酒类；喝酒"},
    "醉": {"pinyin": "zuì", "meaning": "喝醉；陶醉"},
    "醒": {"pinyin": "xǐng", "meaning": "醒酒；清醒"},
    "汁": {"pinyin": "zhī", "meaning": "果汁；汁液"},
    "浆": {"pinyin": "jiāng", "meaning": "豆浆；浆果"},
    "露": {"pinyin": "lù", "meaning": "露水；露珠"},
    "泉": {"pinyin": "quán", "meaning": "泉水；温泉"},
    
    # 更多植物词汇
    "竹": {"pinyin": "zhú", "meaning": "竹子；竹林"},
    "松": {"pinyin": "sōng", "meaning": "松树；松果"},
    "柏": {"pinyin": "bǎi", "meaning": "柏树；松柏"},
    "梅": {"pinyin": "méi", "meaning": "梅花；梅子"},
    "兰": {"pinyin": "lán", "meaning": "兰花；兰草"},
    "菊": {"pinyin": "jú", "meaning": "菊花；野菊"},
    "荷": {"pinyin": "hé", "meaning": "荷花；荷叶"},
    "莲": {"pinyin": "lián", "meaning": "莲花；莲子"},
    "桃": {"pinyin": "táo", "meaning": "桃花；桃子"},
    "李": {"pinyin": "lǐ", "meaning": "李子；桃李"},
    
    # 更多动物词汇
    "虎": {"pinyin": "hǔ", "meaning": "老虎；虎威"},
    "狮": {"pinyin": "shī", "meaning": "狮子；雄狮"},
    "象": {"pinyin": "xiàng", "meaning": "大象；象征"},
    "熊": {"pinyin": "xióng", "meaning": "熊猫；狗熊"},
    "鹿": {"pinyin": "lù", "meaning": "梅花鹿；鹿角"},
    "兔": {"pinyin": "tù", "meaning": "兔子；小兔"},
    "鼠": {"pinyin": "shǔ", "meaning": "老鼠；鼠标"},
    "蛇": {"pinyin": "shé", "meaning": "蛇；毒蛇"},
    "龙": {"pinyin": "lóng", "meaning": "龙；恐龙"},
    "凤": {"pinyin": "fèng", "meaning": "凤凰；凤鸟"},
    
    # 更多昆虫词汇
    "蜂": {"pinyin": "fēng", "meaning": "蜜蜂；蜂蜜"},
    "蝶": {"pinyin": "dié", "meaning": "蝴蝶；蝶泳"},
    "蛾": {"pinyin": "é", "meaning": "飞蛾；蛾子"},
    "蚊": {"pinyin": "wén", "meaning": "蚊子；蚊虫"},
    "蝇": {"pinyin": "yíng", "meaning": "苍蝇；蝇虫"},
    "蚂": {"pinyin": "mǎ", "meaning": "蚂蚁；蚂蟥"},
    "蚁": {"pinyin": "yǐ", "meaning": "蚂蚁；白蚁"},
    "蜘": {"pinyin": "zhī", "meaning": "蜘蛛；蛛网"},
    "蛛": {"pinyin": "zhū", "meaning": "蜘蛛；蛛丝"},
    "蟋": {"pinyin": "xī", "meaning": "蟋蟀；蛐蛐"},
    
    # 更多器官词汇
    "心": {"pinyin": "xīn", "meaning": "心脏；心情"},
    "肝": {"pinyin": "gān", "meaning": "肝脏；肝胆"},
    "肺": {"pinyin": "fèi", "meaning": "肺部；肺炎"},
    "肾": {"pinyin": "shèn", "meaning": "肾脏；肾虚"},
    "胃": {"pinyin": "wèi", "meaning": "胃部；胃口"},
    "肠": {"pinyin": "cháng", "meaning": "肠子；肠胃"},
    "骨": {"pinyin": "gǔ", "meaning": "骨头；骨骼"},
    "肉": {"pinyin": "ròu", "meaning": "肌肉；肉类"},
    "血": {"pinyin": "xuè", "meaning": "血液；流血"},
    "皮": {"pinyin": "pí", "meaning": "皮肤；皮革"},
}

def batch_update_characters_10():
    """第十批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_10_CHARACTERS.items():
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
    print("开始第十批批量更新一级汉字数据...")
    success = batch_update_characters_10()
    if success:
        print("第十批批量更新完成！")
    else:
        print("第十批批量更新失败！")
