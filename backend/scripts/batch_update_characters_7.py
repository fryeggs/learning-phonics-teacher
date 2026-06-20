#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第七批批量补充一级汉字的拼音和含义数据
"""

import sqlite3
import sys
import os

# 添加项目根目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 第七批常用汉字数据
BATCH_7_CHARACTERS = {
    # 更多基础汉字
    "开": {"pinyin": "kāi", "meaning": "打开；开始"},
    "关": {"pinyin": "guān", "meaning": "关闭；关门"},
    "始": {"pinyin": "shǐ", "meaning": "开始；起始"},
    "终": {"pinyin": "zhōng", "meaning": "终止；最终"},
    "完": {"pinyin": "wán", "meaning": "完成；结束"},
    "结": {"pinyin": "jié", "meaning": "结束；结果"},
    "束": {"pinyin": "shù", "meaning": "结束；束缚"},
    "继": {"pinyin": "jì", "meaning": "继续；继承"},
    "续": {"pinyin": "xù", "meaning": "继续；连续"},
    "连": {"pinyin": "lián", "meaning": "连接；连续"},
    
    # 更多动词
    "接": {"pinyin": "jiē", "meaning": "接受；连接"},
    "受": {"pinyin": "shòu", "meaning": "接受；感受"},
    "给": {"pinyin": "gěi", "meaning": "给予；给"},
    "予": {"pinyin": "yǔ", "meaning": "给予；赐予"},
    "赐": {"pinyin": "cì", "meaning": "赐予；恩赐"},
    "赠": {"pinyin": "zèng", "meaning": "赠送；赠与"},
    "献": {"pinyin": "xiàn", "meaning": "奉献；献给"},
    "奉": {"pinyin": "fèng", "meaning": "奉献；奉命"},
    "供": {"pinyin": "gōng", "meaning": "供给；提供"},
    "提": {"pinyin": "tí", "meaning": "提供；提起"},
    
    # 更多形容词
    "强": {"pinyin": "qiáng", "meaning": "强壮；强大"},
    "弱": {"pinyin": "ruò", "meaning": "弱小；虚弱"},
    "壮": {"pinyin": "zhuàng", "meaning": "强壮；壮大"},
    "健": {"pinyin": "jiàn", "meaning": "健康；健壮"},
    "康": {"pinyin": "kāng", "meaning": "健康；安康"},
    "病": {"pinyin": "bìng", "meaning": "生病；疾病"},
    "痛": {"pinyin": "tòng", "meaning": "疼痛；痛苦"},
    "苦": {"pinyin": "kǔ", "meaning": "痛苦；苦味"},
    "甜": {"pinyin": "tián", "meaning": "甜的；甜美"},
    "酸": {"pinyin": "suān", "meaning": "酸的；酸味"},
    
    # 更多味觉词汇
    "辣": {"pinyin": "là", "meaning": "辣的；辛辣"},
    "咸": {"pinyin": "xián", "meaning": "咸的；盐味"},
    "淡": {"pinyin": "dàn", "meaning": "淡的；清淡"},
    "浓": {"pinyin": "nóng", "meaning": "浓的；浓厚"},
    "香": {"pinyin": "xiāng", "meaning": "香的；香味"},
    "臭": {"pinyin": "chòu", "meaning": "臭的；难闻"},
    "鲜": {"pinyin": "xiān", "meaning": "新鲜；鲜美"},
    "嫩": {"pinyin": "nèn", "meaning": "嫩的；柔嫩"},
    "老": {"pinyin": "lǎo", "meaning": "老的；年老"},
    "脆": {"pinyin": "cuì", "meaning": "脆的；酥脆"},
    
    # 更多触觉词汇
    "软": {"pinyin": "ruǎn", "meaning": "软的；柔软"},
    "硬": {"pinyin": "yìng", "meaning": "硬的；坚硬"},
    "滑": {"pinyin": "huá", "meaning": "滑的；光滑"},
    "粗": {"pinyin": "cū", "meaning": "粗的；粗糙"},
    "细": {"pinyin": "xì", "meaning": "细的；细致"},
    "厚": {"pinyin": "hòu", "meaning": "厚的；厚度"},
    "薄": {"pinyin": "báo", "meaning": "薄的；单薄"},
    "尖": {"pinyin": "jiān", "meaning": "尖的；尖锐"},
    "钝": {"pinyin": "dùn", "meaning": "钝的；迟钝"},
    "锐": {"pinyin": "ruì", "meaning": "锐利；敏锐"},
    
    # 更多视觉词汇
    "明": {"pinyin": "míng", "meaning": "明亮；明白"},
    "暗": {"pinyin": "àn", "meaning": "黑暗；暗淡"},
    "亮": {"pinyin": "liàng", "meaning": "明亮；发亮"},
    "闪": {"pinyin": "shǎn", "meaning": "闪亮；闪烁"},
    "耀": {"pinyin": "yào", "meaning": "闪耀；光耀"},
    "辉": {"pinyin": "huī", "meaning": "光辉；辉煌"},
    "煌": {"pinyin": "huáng", "meaning": "辉煌；灿烂"},
    "灿": {"pinyin": "càn", "meaning": "灿烂；光彩"},
    "烂": {"pinyin": "làn", "meaning": "灿烂；腐烂"},
    "朦": {"pinyin": "méng", "meaning": "朦胧；模糊"},
    
    # 更多听觉词汇
    "响": {"pinyin": "xiǎng", "meaning": "响声；响亮"},
    "静": {"pinyin": "jìng", "meaning": "安静；宁静"},
    "吵": {"pinyin": "chǎo", "meaning": "吵闹；争吵"},
    "闹": {"pinyin": "nào", "meaning": "热闹；吵闹"},
    "嘈": {"pinyin": "cáo", "meaning": "嘈杂；喧嚣"},
    "杂": {"pinyin": "zá", "meaning": "杂乱；复杂"},
    "乱": {"pinyin": "luàn", "meaning": "混乱；乱七八糟"},
    "整": {"pinyin": "zhěng", "meaning": "整齐；整理"},
    "齐": {"pinyin": "qí", "meaning": "整齐；一齐"},
    "序": {"pinyin": "xù", "meaning": "顺序；秩序"},
    
    # 更多空间词汇
    "宽": {"pinyin": "kuān", "meaning": "宽阔；宽度"},
    "窄": {"pinyin": "zhǎi", "meaning": "狭窄；窄小"},
    "阔": {"pinyin": "kuò", "meaning": "宽阔；广阔"},
    "广": {"pinyin": "guǎng", "meaning": "广阔；广泛"},
    "狭": {"pinyin": "xiá", "meaning": "狭窄；狭小"},
    "深": {"pinyin": "shēn", "meaning": "深的；深度"},
    "浅": {"pinyin": "qiǎn", "meaning": "浅的；肤浅"},
    "远": {"pinyin": "yuǎn", "meaning": "远的；遥远"},
    "近": {"pinyin": "jìn", "meaning": "近的；接近"},
    "遥": {"pinyin": "yáo", "meaning": "遥远；遥望"},
    
    # 更多方向词汇
    "东": {"pinyin": "dōng", "meaning": "东方；东边"},
    "西": {"pinyin": "xī", "meaning": "西方；西边"},
    "南": {"pinyin": "nán", "meaning": "南方；南边"},
    "北": {"pinyin": "běi", "meaning": "北方；北边"},
    "左": {"pinyin": "zuǒ", "meaning": "左边；左侧"},
    "右": {"pinyin": "yòu", "meaning": "右边；右侧"},
    "前": {"pinyin": "qián", "meaning": "前面；以前"},
    "后": {"pinyin": "hòu", "meaning": "后面；以后"},
    "侧": {"pinyin": "cè", "meaning": "侧面；旁边"},
    "旁": {"pinyin": "páng", "meaning": "旁边；一旁"},
    
    # 更多季节词汇
    "春": {"pinyin": "chūn", "meaning": "春天；春季"},
    "夏": {"pinyin": "xià", "meaning": "夏天；夏季"},
    "秋": {"pinyin": "qiū", "meaning": "秋天；秋季"},
    "冬": {"pinyin": "dōng", "meaning": "冬天；冬季"},
    "季": {"pinyin": "jì", "meaning": "季节；四季"},
    "节": {"pinyin": "jié", "meaning": "节日；季节"},
    "暖": {"pinyin": "nuǎn", "meaning": "温暖；暖和"},
    "凉": {"pinyin": "liáng", "meaning": "凉爽；凉快"},
    "热": {"pinyin": "rè", "meaning": "炎热；热情"},
    "冷": {"pinyin": "lěng", "meaning": "寒冷；冷淡"},
    
    # 更多天气词汇
    "晴": {"pinyin": "qíng", "meaning": "晴天；晴朗"},
    "阴": {"pinyin": "yīn", "meaning": "阴天；阴暗"},
    "雨": {"pinyin": "yǔ", "meaning": "下雨；雨水"},
    "雪": {"pinyin": "xuě", "meaning": "下雪；雪花"},
    "风": {"pinyin": "fēng", "meaning": "风；刮风"},
    "云": {"pinyin": "yún", "meaning": "云朵；云彩"},
    "雾": {"pinyin": "wù", "meaning": "雾气；迷雾"},
    "霜": {"pinyin": "shuāng", "meaning": "霜冻；白霜"},
    "露": {"pinyin": "lù", "meaning": "露水；露珠"},
    "冰": {"pinyin": "bīng", "meaning": "冰块；结冰"},
    
    # 更多植物词汇
    "花": {"pinyin": "huā", "meaning": "花朵；开花"},
    "草": {"pinyin": "cǎo", "meaning": "草地；小草"},
    "树": {"pinyin": "shù", "meaning": "树木；大树"},
    "叶": {"pinyin": "yè", "meaning": "叶子；树叶"},
    "根": {"pinyin": "gēn", "meaning": "树根；根部"},
    "枝": {"pinyin": "zhī", "meaning": "树枝；枝条"},
    "干": {"pinyin": "gàn", "meaning": "树干；干燥"},
    "果": {"pinyin": "guǒ", "meaning": "果实；水果"},
    "种": {"pinyin": "zhǒng", "meaning": "种子；种类"},
    "苗": {"pinyin": "miáo", "meaning": "幼苗；苗条"},
    
    # 更多动物词汇
    "鸟": {"pinyin": "niǎo", "meaning": "鸟类；小鸟"},
    "鱼": {"pinyin": "yú", "meaning": "鱼类；游鱼"},
    "虫": {"pinyin": "chóng", "meaning": "昆虫；虫子"},
    "兽": {"pinyin": "shòu", "meaning": "野兽；动物"},
    "禽": {"pinyin": "qín", "meaning": "家禽；鸟类"},
    "畜": {"pinyin": "chù", "meaning": "牲畜；家畜"},
    "猫": {"pinyin": "māo", "meaning": "猫咪；小猫"},
    "狗": {"pinyin": "gǒu", "meaning": "狗；小狗"},
    "马": {"pinyin": "mǎ", "meaning": "马；骏马"},
    "牛": {"pinyin": "niú", "meaning": "牛；水牛"},
    
    # 更多身体词汇
    "头": {"pinyin": "tóu", "meaning": "头部；头脑"},
    "脸": {"pinyin": "liǎn", "meaning": "脸部；面孔"},
    "眼": {"pinyin": "yǎn", "meaning": "眼睛；眼部"},
    "鼻": {"pinyin": "bí", "meaning": "鼻子；鼻部"},
    "嘴": {"pinyin": "zuǐ", "meaning": "嘴巴；口"},
    "耳": {"pinyin": "ěr", "meaning": "耳朵；听"},
    "手": {"pinyin": "shǒu", "meaning": "手；双手"},
    "脚": {"pinyin": "jiǎo", "meaning": "脚；双脚"},
    "腿": {"pinyin": "tuǐ", "meaning": "腿部；双腿"},
    "臂": {"pinyin": "bì", "meaning": "手臂；臂膀"},
}

def batch_update_characters_7():
    """第七批批量更新一级汉字的拼音和含义"""
    try:
        # 连接数据库
        db_path = os.path.join(os.path.dirname(__file__), '..', 'app', 'database', 'hanzi_learning.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        updated_count = 0
        
        for character, data in BATCH_7_CHARACTERS.items():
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
    print("开始第七批批量更新一级汉字数据...")
    success = batch_update_characters_7()
    if success:
        print("第七批批量更新完成！")
    else:
        print("第七批批量更新失败！")
