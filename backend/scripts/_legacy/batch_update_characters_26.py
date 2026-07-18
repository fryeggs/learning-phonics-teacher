#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第二十六批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第二十六批常用汉字数据
BATCH_26_CHARACTERS = {
    # 更多基础汉字
    "众": {"pinyin": "zhòng", "meaning": "民众；群众"},
    "群": {"pinyin": "qún", "meaning": "群众；群体"},
    "体": {"pinyin": "tǐ", "meaning": "群体；身体"},
    "个": {"pinyin": "gè", "meaning": "个体；一个"},
    "位": {"pinyin": "wèi", "meaning": "一位；位置"},
    "名": {"pinyin": "míng", "meaning": "一名；姓名"},
    "姓": {"pinyin": "xìng", "meaning": "姓名；姓氏"},
    "氏": {"pinyin": "shì", "meaning": "姓氏；氏族"},
    "家": {"pinyin": "jiā", "meaning": "家族；家庭"},
    "庭": {"pinyin": "tíng", "meaning": "家庭；庭院"},
    
    # 更多新汉字
    "拖": {"pinyin": "tuō", "meaning": "拖拉；拖延"},
    "拉": {"pinyin": "lā", "meaning": "拖拉；拉扯"},
    "扯": {"pinyin": "chě", "meaning": "拉扯；扯谎"},
    "谎": {"pinyin": "huǎng", "meaning": "扯谎；谎言"},
    "言": {"pinyin": "yán", "meaning": "谎言；语言"},
    "语": {"pinyin": "yǔ", "meaning": "语言；说话"},
    "讲": {"pinyin": "jiǎng", "meaning": "讲话；讲课"},
    "课": {"pinyin": "kè", "meaning": "讲课；上课"},
    "堂": {"pinyin": "táng", "meaning": "课堂；礼堂"},
    "室": {"pinyin": "shì", "meaning": "教室；房室"},
    
    # 更多学校词汇
    "桌": {"pinyin": "zhuō", "meaning": "桌子；课桌"},
    "椅": {"pinyin": "yǐ", "meaning": "椅子；座椅"},
    "座": {"pinyin": "zuò", "meaning": "座椅；座位"},
    "板": {"pinyin": "bǎn", "meaning": "黑板；木板"},
    "粉": {"pinyin": "fěn", "meaning": "粉笔；面粉"},
    "笔": {"pinyin": "bǐ", "meaning": "粉笔；铅笔"},
    "铅": {"pinyin": "qiān", "meaning": "铅笔；铅丝"},
    "钢": {"pinyin": "gāng", "meaning": "钢笔；钢铁"},
    "毛": {"pinyin": "máo", "meaning": "毛笔；毛发"},
    "墨": {"pinyin": "mò", "meaning": "墨水；墨汁"},
    
    # 更多文具词汇
    "纸": {"pinyin": "zhǐ", "meaning": "纸张；白纸"},
    "本": {"pinyin": "běn", "meaning": "本子；课本"},
    "册": {"pinyin": "cè", "meaning": "册子；手册"},
    "夹": {"pinyin": "jiā", "meaning": "文件夹；夹子"},
    "袋": {"pinyin": "dài", "meaning": "书袋；口袋"},
    "包": {"pinyin": "bāo", "meaning": "书包；包裹"},
    "裹": {"pinyin": "guǒ", "meaning": "包裹；裹住"},
    "装": {"pinyin": "zhuāng", "meaning": "包装；服装"},
    "箱": {"pinyin": "xiāng", "meaning": "箱子；冰箱"},
    "盒": {"pinyin": "hé", "meaning": "盒子；饭盒"},
    
    # 更多容器词汇
    "瓶": {"pinyin": "píng", "meaning": "瓶子；水瓶"},
    "罐": {"pinyin": "guàn", "meaning": "罐子；罐头"},
    "桶": {"pinyin": "tǒng", "meaning": "水桶；垃圾桶"},
    "缸": {"pinyin": "gāng", "meaning": "水缸；鱼缸"},
    "盆": {"pinyin": "pén", "meaning": "盆子；脸盆"},
    "碗": {"pinyin": "wǎn", "meaning": "碗筷；饭碗"},
    "筷": {"pinyin": "kuài", "meaning": "筷子；一双筷子"},
    "勺": {"pinyin": "sháo", "meaning": "勺子；汤勺"},
    "叉": {"pinyin": "chā", "meaning": "叉子；餐叉"},
    "刀": {"pinyin": "dāo", "meaning": "刀子；菜刀"},
    
    # 更多厨具词汇
    "锅": {"pinyin": "guō", "meaning": "锅子；炒锅"},
    "铲": {"pinyin": "chǎn", "meaning": "锅铲；铲子"},
    "锅": {"pinyin": "guō", "meaning": "锅盖；锅子"},
    "盖": {"pinyin": "gài", "meaning": "锅盖；盖子"},
    "炉": {"pinyin": "lú", "meaning": "炉子；火炉"},
    "火": {"pinyin": "huǒ", "meaning": "火炉；火焰"},
    "焰": {"pinyin": "yàn", "meaning": "火焰；焰火"},
    "烟": {"pinyin": "yān", "meaning": "烟火；香烟"},
    "香": {"pinyin": "xiāng", "meaning": "香烟；香味"},
    "味": {"pinyin": "wèi", "meaning": "香味；味道"},
    
    # 更多味道词汇
    "酸": {"pinyin": "suān", "meaning": "酸甜；酸味"},
    "甜": {"pinyin": "tián", "meaning": "酸甜；甜味"},
    "苦": {"pinyin": "kǔ", "meaning": "苦甜；苦味"},
    "辣": {"pinyin": "là", "meaning": "辣椒；辛辣"},
    "咸": {"pinyin": "xián", "meaning": "咸淡；咸味"},
    "淡": {"pinyin": "dàn", "meaning": "咸淡；淡水"},
    "浓": {"pinyin": "nóng", "meaning": "浓淡；浓厚"},
    "厚": {"pinyin": "hòu", "meaning": "浓厚；厚度"},
    "薄": {"pinyin": "báo", "meaning": "厚薄；薄片"},
    "片": {"pinyin": "piàn", "meaning": "薄片；一片"},
    
    # 更多片状词汇
    "块": {"pinyin": "kuài", "meaning": "块状；一块"},
    "条": {"pinyin": "tiáo", "meaning": "条状；一条"},
    "根": {"pinyin": "gēn", "meaning": "根状；一根"},
    "支": {"pinyin": "zhī", "meaning": "支状；一支"},
    "枝": {"pinyin": "zhī", "meaning": "树枝；枝条"},
    "干": {"pinyin": "gàn", "meaning": "树干；干燥"},
    "叶": {"pinyin": "yè", "meaning": "树叶；叶子"},
    "花": {"pinyin": "huā", "meaning": "花朵；花草"},
    "草": {"pinyin": "cǎo", "meaning": "花草；小草"},
    "木": {"pinyin": "mù", "meaning": "树木；木材"},
    
    # 更多植物词汇
    "竹": {"pinyin": "zhú", "meaning": "竹子；竹林"},
    "林": {"pinyin": "lín", "meaning": "竹林；森林"},
    "森": {"pinyin": "sēn", "meaning": "森林；森严"},
    "松": {"pinyin": "sōng", "meaning": "松树；轻松"},
    "柏": {"pinyin": "bǎi", "meaning": "柏树；松柏"},
    "杨": {"pinyin": "yáng", "meaning": "杨树；白杨"},
    "柳": {"pinyin": "liǔ", "meaning": "柳树；柳条"},
    "桃": {"pinyin": "táo", "meaning": "桃树；桃花"},
    "李": {"pinyin": "lǐ", "meaning": "李树；桃李"},
    "梨": {"pinyin": "lí", "meaning": "梨树；梨子"},
    
    # 更多果树词汇
    "苹": {"pinyin": "píng", "meaning": "苹果；苹果树"},
    "果": {"pinyin": "guǒ", "meaning": "苹果；水果"},
    "橘": {"pinyin": "jú", "meaning": "橘子；橘色"},
    "橙": {"pinyin": "chéng", "meaning": "橙子；橙色"},
    "柚": {"pinyin": "yòu", "meaning": "柚子；文旦"},
    "葡": {"pinyin": "pú", "meaning": "葡萄；葡萄"},
    "萄": {"pinyin": "táo", "meaning": "葡萄；萄子"},
    "莓": {"pinyin": "méi", "meaning": "草莓；莓果"},
    "瓜": {"pinyin": "guā", "meaning": "瓜果；西瓜"},
    "茄": {"pinyin": "qié", "meaning": "茄子；番茄"},
    
    # 更多蔬菜词汇
    "菜": {"pinyin": "cài", "meaning": "蔬菜；菜肴"},
    "萝": {"pinyin": "luó", "meaning": "萝卜；胡萝卜"},
    "卜": {"pinyin": "bo", "meaning": "萝卜；占卜"},
    "白": {"pinyin": "bái", "meaning": "白菜；白色"},
    "青": {"pinyin": "qīng", "meaning": "青菜；青色"},
    "韭": {"pinyin": "jiǔ", "meaning": "韭菜；韭黄"},
    "葱": {"pinyin": "cōng", "meaning": "大葱；葱花"},
    "蒜": {"pinyin": "suàn", "meaning": "大蒜；蒜苗"},
    "姜": {"pinyin": "jiāng", "meaning": "生姜；姜汤"},
    "椒": {"pinyin": "jiāo", "meaning": "辣椒；花椒"},
    
    # 更多调料词汇
    "盐": {"pinyin": "yán", "meaning": "食盐；盐巴"},
    "糖": {"pinyin": "táng", "meaning": "白糖；糖果"},
    "醋": {"pinyin": "cù", "meaning": "食醋；醋酸"},
    "酱": {"pinyin": "jiàng", "meaning": "酱油；豆酱"},
    "油": {"pinyin": "yóu", "meaning": "食用油；汽油"},
    "精": {"pinyin": "jīng", "meaning": "味精；精神"},
    "料": {"pinyin": "liào", "meaning": "调料；材料"},
    "材": {"pinyin": "cái", "meaning": "材料；木材"},
    "质": {"pinyin": "zhì", "meaning": "材质；物质"},
    "物": {"pinyin": "wù", "meaning": "物质；事物"},
    
    # 更多物品词汇
    "品": {"pinyin": "pǐn", "meaning": "物品；品质"},
    "件": {"pinyin": "jiàn", "meaning": "物件；一件"},
    "样": {"pinyin": "yàng", "meaning": "样品；样子"},
    "式": {"pinyin": "shì", "meaning": "样式；方式"},
    "型": {"pinyin": "xíng", "meaning": "样型；类型"},
    "类": {"pinyin": "lèi", "meaning": "类型；种类"},
    "种": {"pinyin": "zhǒng", "meaning": "种类；种子"},
    "牌": {"pinyin": "pái", "meaning": "品牌；牌子"},
    "号": {"pinyin": "hào", "meaning": "牌号；号码"},
    "码": {"pinyin": "mǎ", "meaning": "号码；密码"},
    
    # 更多编码词汇
    "密": {"pinyin": "mì", "meaning": "密码；秘密"},
    "秘": {"pinyin": "mì", "meaning": "秘密；秘书"},
    "书": {"pinyin": "shū", "meaning": "秘书；书本"},
    "记": {"pinyin": "jì", "meaning": "记录；记忆"},
    "录": {"pinyin": "lù", "meaning": "记录；录音"},
    "音": {"pinyin": "yīn", "meaning": "录音；声音"},
    "响": {"pinyin": "xiǎng", "meaning": "响声；响亮"},
    "亮": {"pinyin": "liàng", "meaning": "响亮；明亮"},
    "暗": {"pinyin": "àn", "meaning": "明暗；黑暗"},
    "黑": {"pinyin": "hēi", "meaning": "黑暗；黑色"},
}

def batch_update_characters_26():
    """第二十六批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_26_CHARACTERS.items():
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
    print("开始第二十六批批量更新一级汉字数据...")
    success = batch_update_characters_26()
    if success:
        print("第二十六批批量更新完成！")
    else:
        print("第二十六批批量更新失败！")
